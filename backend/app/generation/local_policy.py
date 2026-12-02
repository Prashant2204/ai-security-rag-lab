"""Process-local admission for the explicitly authorized private interactive scope."""

import math
import re
import threading
import time

from .provider import GenerationError

MIN_INTERVAL_SECONDS = 65
MAX_EVALUATION_ATTEMPTS = 20
MAX_HEADER_DELAY_SECONDS = 86400


def _delay(value: str | None) -> float:
    """Parse only bounded numeric Retry-After or Groq duration headers, never dates."""
    if not value or len(value) > 128:
        raise ValueError()
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
        seconds = float(value)
    else:
        match = re.fullmatch(
            r"(?:(\d+(?:\.\d+)?)d)?(?:(\d+(?:\.\d+)?)h)?"
            r"(?:(\d+(?:\.\d+)?)m)?(?:(\d+(?:\.\d+)?)s)?(?:(\d+(?:\.\d+)?)ms)?", value)
        if not match or not any(match.groups()):
            raise ValueError()
        seconds = sum(float(number or 0) * scale for number, scale in
                      zip(match.groups(), (86400, 3600, 60, 1, .001), strict=True))
    if not math.isfinite(seconds) or not 0 <= seconds <= MAX_HEADER_DELAY_SECONDS:
        raise ValueError()
    return seconds


def _remaining(value: str | None) -> int:
    if value is None or not re.fullmatch(r"[0-9]{1,12}", value):
        raise ValueError()
    return int(value)


class LiveSession:
    """Provider cooldown for interactive use; historical pacing only for evaluation.

    No interactive quota ledger, lifetime cap, question storage or retry queue.
    """

    def __init__(self, *, clock=time.monotonic, interactive: bool = False):
        if type(interactive) is not bool:
            raise GenerationError("invalid_generation_input")
        self._clock = clock
        self._interactive = interactive
        self._lock = threading.Lock()
        self.attempts = 0
        self._not_before = 0.0
        self._stopped = False

    def admit(self):
        # Per-request sizing is checked before admission, not a local TPM ledger.
        with self._lock:
            if not self._interactive and self.attempts >= MAX_EVALUATION_ATTEMPTS:
                raise GenerationError("generation_session_exhausted")
            if self._stopped or self._clock() < self._not_before:
                raise GenerationError("provider_rate_limited" if self._interactive else "generation_rate_limited")
            self.attempts += 1
            if not self._interactive:
                self._not_before = self._clock() + MIN_INTERVAL_SECONDS

    def retry_after(self) -> int | None:
        with self._lock:
            delay = math.ceil(self._not_before - self._clock())
            return delay if not self._stopped and delay > 0 else None

    def observe(self, headers, *, rate_limited: bool):
        """Interactive: only an actual 429 establishes a provider cooldown.

        Missing/malformed headers do not invent a wait or force a process restart.
        Retain only bounded durations; manual retry remains explicit and provider-led.
        """
        if self._interactive:
            if not rate_limited:
                return
            delays = []
            try:
                delays.append(_delay(headers.get("retry-after")))
            except (ValueError, OverflowError):
                pass
            for kind in ("tokens", "requests"):
                try:
                    if kind == "tokens" or _remaining(headers.get(f"x-ratelimit-remaining-{kind}")) == 0:
                        delays.append(_delay(headers.get(f"x-ratelimit-reset-{kind}")))
                except (ValueError, OverflowError):
                    pass
            if delays:
                with self._lock:
                    self._not_before = max(self._not_before, self._clock() + max(delays))
            return

        # Preserve controlled evaluation's historical attempt/pacing/safety policy.
        from .budget import MAX_RESERVED_TOKENS
        with self._lock:
            try:
                delays = []
                retry = headers.get("retry-after")
                if retry is not None:
                    delays.append(_delay(retry))
                for kind, minimum in (("tokens", MAX_RESERVED_TOKENS), ("requests", 1)):
                    remaining = headers.get(f"x-ratelimit-remaining-{kind}")
                    if remaining is not None and _remaining(remaining) < minimum:
                        delays.append(_delay(headers.get(f"x-ratelimit-reset-{kind}")))
                if rate_limited and not delays:
                    raise ValueError()
                if delays:
                    self._not_before = max(self._not_before, self._clock() + max(delays))
            except (ValueError, OverflowError):
                self._stopped = True
