---
name: prepare-pr-review
description: Prepare a local review brief or draft pull request body for a change in ai-security-rag-lab. Use for an explicit review handoff or PR preparation request.
---

# Prepare PR review

1. Read [AGENTS.md](../../../AGENTS.md) and the approved scope. Identify the intended base, candidate revision and whether the worktree has edits. Review the diff for scope, risks and the one to three changes a reviewer should inspect first.
2. Reuse check results that cover the candidate revision and scope. If checks ran on uncommitted changes, say so and identify the tested diff. Choose any missing checks from [Tests and checks](../../../docs/TECHNICAL_REFERENCE.md#tests-and-checks). Use [offline RAG verification](../offline-rag-verification/SKILL.md) when the change needs retrieval or assessment replay.
3. Draft the brief in chat. Include the goal, review priorities, scope or budget deviations, verification commands and outcomes, and remaining limitations. Identify skipped or unavailable checks and the reason. Use aggregate results and reviewed synthetic evidence suitable for sharing. Keep private evaluation inputs, traces, raw scan output and credentials out of the brief.

Preparing the brief is a local task. Follow the separate approvals in [Repository standards](../../../AGENTS.md#repository-standards) for any remote action.
