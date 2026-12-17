---
name: offline-rag-verification
description: Verify ai-security-rag-lab retrieval, guardrails, and recorded Judge assessments offline. Use for RAG regression checks or offline evaluation evidence reviews. Skip for unrelated UI work or live inference requests.
---

# Offline RAG verification

Use the existing project commands and open only the runbook section for the requested check.

- **Guardrails and API regressions.** Follow the socket-denied pytest procedure in [Required offline checks](../../../docs/TECHNICAL_REFERENCE.md#required-offline-checks). For a requested asset-backed comparison, use [Local asset and evaluation checks](../../../docs/TECHNICAL_REFERENCE.md#local-asset-and-evaluation-checks) with the pinned local assets and disposable database procedure.
- **Retrieval and packed-evidence parity.** Use the [Phase 9.1 offline baseline](../../../docs/EVALUATION.md#phase-91--offline-advisor-baseline) with the locked dataset digest and a fresh private output path. Compare the same corpus, scope and case split.
- **Recorded assessments or content-free traces.** For the current candidate, use the read-only `evaluation.judge` scorer or the trace command in [Offline evaluation foundations](../../../docs/EVALUATION.md#phase-121--offline-evaluation-foundations). Use the [closed pilot record](../../../docs/EVALUATION.md#phase-122--scoped-live-v2-calibration) for the full v2 verdict. Run `--verify-existing` from the [historical v2 mock preflight](../../../docs/EVALUATION.md#phase-122--revised-v2-review-candidate) only with its original serving revision and matching private inputs and frozen artifacts.
- **An observed failure.** Use the [failure-to-regression workflow](../../../docs/TECHNICAL_REFERENCE.md#failure-to-regression-workflow) to freeze the case and controls, compare one scoped change, and preserve the verdict.

Use installed dependencies and approved local assets. Keep `HF_HUB_OFFLINE=1` and `LOCAL_LIVE_INFERENCE_ENABLED=false`. Run only the offline or mock entry points. Treat archived live runs as evidence. Stop a replay on digest drift and preserve the original files.

Report the commands, scope, counts, skips and failed gates. Distinguish deterministic verification from agreement with provisional Judge labels. Keep private evaluation content under ignored local `data/`.
