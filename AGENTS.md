# Agent Instructions

## Development workflow

- Read relevant project documentation before implementing a task.
- Work incrementally within the assigned scope.
- Explain the implementation approach before making significant changes.
- Check existing functionality before introducing new code.
- Do not refactor unrelated functionality without approval.
- Ask for approval before changing agreed architectural decisions.

## Code quality

- Implement the simplest maintainable solution.
- Avoid unnecessary abstractions, dependencies and duplicate functionality.
- Follow TypeScript and Python best practices.
- Add relevant automated tests for new functionality.
- Run appropriate checks before marking a task complete.
- Review modified code for technical debt before completing each task.
- Preserve security boundaries, meaningful tests and evaluation capabilities.

## Security

- Treat user input, retrieved documents and external responses as untrusted.
- Enforce security boundaries through application code, not prompts alone.
- Never expose secrets.
- Do not transmit sensitive information without authorization.
- Follow least-privilege principles.

## Agent collaboration

- Respect the assigned task and module boundaries.
- Do not overwrite unrelated changes.
- Update `docs/PROGRESS.md` after completing an implementation task.
- Report changes, test results, limitations and unresolved issues.

## Learning

- Explain important technical decisions in simple language.
- Highlight trade-offs and alternatives when relevant.

## Repository standards

- Use descriptive Conventional Commit messages.
- Keep documentation concise, accurate and synchronized with implementation.
- Never commit secrets, private data, unauthorized third-party content or unnecessary generated artifacts.
- Avoid unsupported claims about security, accuracy or production readiness.
