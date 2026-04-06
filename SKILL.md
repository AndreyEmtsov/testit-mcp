---
description: Set up Test IT MCP server. Use when user wants to configure Test IT integration, add Test IT MCP, or connect Claude to the test case database.
argument-hint: "[<token> | uninstall] (guided setup if empty)"
---

You are helping the user set up the Test IT MCP server.

## What this does

The Test IT MCP server (testit-mcp) gives Claude **read-only** access to:
- Search and view test cases (work items) with filters (priority, section, tags, etc.)
- Browse project sections (folder tree)
- View test plans and their structure
- Search test runs and view results
- Look up test cases by human-readable ID (e.g. case 231)

This is a custom Python MCP server — not an npm package. It requires `pip3 install` before connecting.

This skill handles initial setup, token renewal, and uninstall. Usage:
- `/mcp-setup:testit` — guided setup
- `/mcp-setup:testit <token>` — quick setup/update with token
- `/mcp-setup:testit uninstall` — remove the MCP server

User arguments: $ARGUMENTS

## Prerequisites

Check that Python 3.10+ and pip3 are available:

```bash
python3 --version
pip3 --version
```

If Python is not available, tell the user to install Python 3.10 or higher first.

Then check if the testit-mcp package is installed:

```bash
python3 -c "import testit_mcp" 2>&1
```

If the import fails, tell the user:

> The testit-mcp package is not installed. Clone the repo and install:
>
> ```bash
> git clone <REPO_URL> ~/testit-mcp
> pip3 install -e ~/testit-mcp
> ```

Use `AskUserQuestion` to ask whether they already have it installed or need help with installation. If they need help, guide them through cloning and installing. Once installed, continue to setup steps.

## Uninstall

If `$ARGUMENTS` is `uninstall`, run:

```bash
claude mcp remove testit --scope user
```

Tell the user Test IT MCP has been removed and they need to restart Claude Code. Then stop — do not continue with setup steps.

## Setup steps

### Step 1: Get the instance URL

Use `AskUserQuestion` to ask the user for their Test IT instance URL (e.g. `https://your-instance.testit.software`).

### Step 2: Get the token

If `$ARGUMENTS` is non-empty (and not `uninstall`), use it as the token and skip to Step 3.

Otherwise, tell the user:

> To connect to Test IT, you need a PrivateToken (API key).
>
> 1. Open your Test IT instance
> 2. Go to **user menu** (top right) → **API keys**
> 3. Click **"Add"**, name it (e.g. "Claude Code MCP")
> 4. **Copy the token** — you won't be able to see it again
>
> For security, we recommend creating a dedicated service account with read-only permissions.

Then use `AskUserQuestion` to ask the user for their Test IT PrivateToken. The question should explain that the token will be stored in `~/.claude.json` as an environment variable for the MCP server.

### Step 3: Add the MCP server

Try adding the MCP server, substituting `<URL>` and `<TOKEN>` with the values collected from the user:

```bash
claude mcp add testit --scope user -t stdio -e TESTIT_URL=<URL> -e TESTIT_PRIVATE_TOKEN=<TOKEN> -- python3 -m testit_mcp
```

If the command fails because the server already exists, use `AskUserQuestion` to ask the user whether they want to update the existing configuration. If yes, remove and re-add:

```bash
claude mcp remove testit --scope user
```

Then run the `claude mcp add` command above again.

### Step 4: Done

Tell the user:

> Test IT MCP server has been configured. **Restart Claude Code** (`/exit` and reopen) for the changes to take effect.
>
> After restart, you'll have access to Test IT tools:
> - `mcp__testit__list_projects` — list projects
> - `mcp__testit__list_sections` — browse section tree
> - `mcp__testit__search_work_items` — search test cases
> - `mcp__testit__get_work_item` — view test case details
> - `mcp__testit__get_work_item_iterations` — view test steps
> - `mcp__testit__list_test_plans` — list test plans
> - `mcp__testit__search_test_runs` — search test runs
> - `mcp__testit__get_test_results` — view run results
>
> The server is **read-only** — it cannot modify or delete any data in Test IT.
