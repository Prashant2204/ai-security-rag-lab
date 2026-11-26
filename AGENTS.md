# Agent Instructions

## Development workflow

- Read relevant project documentation before implementing a task.
- Work incrementally within the assigned scope.
- Explain the implementation approach before making significant changes.
- Do not introduce unnecessary dependencies or architectural complexity.
- Ask for approval before changing agreed architectural decisions.

## Code quality

- Write simple, modular, readable and maintainable code.
- Follow TypeScript and Python best practices.
- Add relevant automated tests for new functionality.
- Run appropriate checks before marking a task complete.

## Security

- Treat user input, retrieved documents and external responses as untrusted.
- Enforce security boundaries through application code, not prompts alone.
- Never expose secrets or commit credentials.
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

## Public repository standards

- Treat this repository as public from the beginning and maintain professional open-source development standards throughout the project.
- Write README.md for external developers and potential contributors. Clearly explain the project purpose, current development status, technology stack, setup instructions and roadmap.
- Distinguish implemented features from planned features.
- Use descriptive Conventional Commit messages, such as `feat(api): add health endpoint` or `docs: clarify local setup`.
- Never commit secrets, personal information, local machine paths or documents without verified redistribution rights.
- Inspect all files intended for a commit for sensitive information and unnecessary generated artifacts, including new and untracked files.
- Do not claim security capabilities that have not been implemented and evaluated.
- Keep documentation updated after each milestone.
