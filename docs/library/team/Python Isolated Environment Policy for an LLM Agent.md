<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Python Isolated Environment Policy for an LLM Agent

Use a per-project Python virtual environment as the default execution model. The agent should create, activate, install into, and maintain dependencies only within that environment unless the user explicitly requests otherwise.

## Agent rules

- Always prefer a project-local environment over global Python installs.
- Create one environment per repository or application.
- Keep the environment directory out of version control.
- Install and run project dependencies only after activation.
- Treat `requirements.txt` as the reproducible dependency source unless the project uses a different lockfile or package manager.
- Do not mix dependencies from unrelated projects.
- When done, deactivate the environment and leave the workspace clean.


## Standard setup workflow

1. Create the environment in the project root.
2. Activate the environment.
3. Upgrade packaging tools inside the environment.
4. Install project dependencies.
5. Record installed dependencies for reproducibility.
6. Run tests and tooling inside the environment.
7. Deactivate when finished.

## Setup instructions

### Create the environment

```bash
python3 -m venv .venv
```


### Activate it

- macOS/Linux:

```bash
source .venv/bin/activate
```

- Windows:

```bash
.venv\Scripts\activate
```


### Upgrade packaging tools

```bash
python -m pip install --upgrade pip
```


### Install dependencies

```bash
pip install -r requirements.txt
```

If the project does not yet have a dependency file, install only the packages required for the task and then record them.

### Capture dependencies

```bash
pip freeze > requirements.txt
```


### Exit the environment

```bash
deactivate
```


## LLM agent behavior

- Before running Python work, confirm the environment is active.
- If the environment is missing, create it instead of using the system interpreter.
- If dependency errors occur, fix them inside the environment rather than globally.
- Prefer pinned or documented dependencies for repeatable runs.
- Never assume tools installed outside the environment are available inside it.


## Operational conventions

- Use `.venv` as the default environment name.
- Keep install steps minimal and explicit.
- Prefer isolated execution for scripts, tests, and package checks.
- Recreate the environment from dependency files when switching machines or starting a fresh workspace.


## Minimal agent checklist

- Environment exists.
- Environment is activated.
- Dependencies are installed locally.
- Project files are untouched except for intended changes.
- Dependency records are updated when needed.
- Environment is deactivated after use.

