"""Verify tracked-range detection and redaction in a disposable local repository."""

import os
import secrets
import subprocess
import tempfile
from pathlib import Path


SCAN = Path(__file__).with_name("security_scan.sh").resolve()


def main():
    # Keep the synthetic commit out of the caller's repository and disable its Git hooks.
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Synthetic Check", GIT_COMMITTER_NAME="Synthetic Check",
               GIT_AUTHOR_EMAIL="canary@example.invalid", GIT_COMMITTER_EMAIL="canary@example.invalid")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)

        def git(*args):
            return subprocess.check_output(
                ["git", "-c", f"core.hooksPath={os.devnull}", *args],
                cwd=root, env=env, text=True, stderr=subprocess.PIPE,
            ).strip()

        git("init", "--quiet")
        (root / ".gitignore").write_text("private-test/\n")
        git("add", ".gitignore")
        git("commit", "--quiet", "-m", "Synthetic base")
        base = git("rev-parse", "HEAD")

        canary = "ghp_" + secrets.token_hex(18)
        private_dir = root / "private-test"
        private_dir.mkdir()
        (private_dir / "ignored.txt").write_text(canary + "\n")
        (root / "normal.txt").write_text("ordinary tracked change\n")
        git("add", "normal.txt")
        git("commit", "--quiet", "-m", "Clean tracked change")
        clean_head = git("rev-parse", "HEAD")

        (root / "canary.txt").write_text(canary + "\n")
        git("add", "canary.txt")
        git("commit", "--quiet", "-m", "Add synthetic canary")
        git("rm", "--quiet", "canary.txt")
        git("commit", "--quiet", "-m", "Remove synthetic canary")

        for head, expected_code, status in (
            (clean_head, 0, "No supported secret patterns detected"),
            ("HEAD", 1, "Findings detected"),
            ("nonexistent-commit", 2, "Incomplete"),
        ):
            result = subprocess.run(["sh", str(SCAN), "secrets", base, head],
                                    cwd=root, env=env, text=True, capture_output=True, check=False)
            if canary in result.stdout + result.stderr:
                raise SystemExit("Synthetic canary appeared in scanner output.")
            if result.returncode != expected_code or status not in result.stdout:
                raise SystemExit(f"Scanner did not report the expected status: {status}.")
    print("Secret scanner verified with tracked, ignored, removed, and incomplete-range controls.")


if __name__ == "__main__":
    main()
