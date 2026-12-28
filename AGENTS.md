General development principles

- Reproducibility and configuration: Keep every parameter, filter, dependency, and environment setting in the code and configuration files of the repository. One-off manual edits that bypass scripts are not allowed.
- Automation: Processing and build steps run through automation so a repeat run needs no manual actions.
- Code reuse: Use existing libraries, utilities, and platform capabilities instead of writing custom equivalents from scratch. Add an external dependency when needed.
- Priority and diagnostics: Solve tasks in the priority order set by the user. A bug or anomaly report must point to the exact source of the problem and the exact way to fix it.

Working with the codebase

- Current context: Rely only on the current state of the files on disk. Do not describe past architecture and do not leave notes such as "was before" or "legacy" in code or documentation.
- Verify before mentioning: Before mentioning a function, class, variable, CLI flag, or file path, read its real definition in the code. If the file is missing, say so directly.
- Names from external sources: Keep field and entity names taken directly from source data structures in their original spelling.

Style standards

- Languages for communication and code: Write all text inside the repository (documentation, templates, comments, commit messages) in English. Answer the user in chat in literary Russian without professional slang and anglicisms (use "объединить" instead of "мерж", "отправить" instead of "пуш", "включить" instead of "влить").
- Code comments: Use docstrings instead of inline comments and explain why the code is the way it is, not what it does.
- Active voice and formatting: Write text in the active voice ("the script writes the file", not "the file is written by the script"). Present numerical comparisons as tables, not as running text.
- Vocabulary and typography control: Do not use long dashes in documents and comments (replace them with a colon, comma, semicolon, or hyphen), and do not use stop words from the approved project list.
- Text post-processing: Run documentation and task descriptions for humans through proofreading and cleanup tools that remove template AI wording before delivery.

Environment, checks, and Git

- Version control (.gitignore): Store only source code and configuration in Git. Exclude temporary files, data artifacts, and local notes through .gitignore.
- Environment isolation and runs: Run commands through the project dependency manager (uv run). Build and run the environment strictly inside Docker, without launching local package managers (for example npm) on the host machine.
- Mandatory checks before finishing a task:
  1. Check code with the linter (ruff check <changed files>).
  2. Check changed files for forbidden words and symbols (grep).
  3. Check GitHub Actions logs and annotations for errors and warnings, including deprecated action runtimes. Report every warning with its workflow, job, and step. Do not report a task as complete while any warning remains.
- Git rules:
  - Local operations (fetch, pull, commit) are allowed during work, but warn before operations that change the repository state.
  - Commit format: Conventional Commits (type: short description), atomic by meaning. Types: `feat` (minor version), `fix` (patch version), `feat!:` or `BREAKING CHANGE:` (major version).
  - Separate tasks require separate branches (feat/..., fix/...). The main branch (main) is protected: direct pushes to it are forbidden.
  - Sending changes to a remote server (push) and any actions on the code hosting platform (including creating a PR) happen only on a direct request or explicit permission.
