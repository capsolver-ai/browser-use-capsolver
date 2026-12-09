# Browser Use with CapSolver MCP

A Browser Use agent reads a printed inventory label through CapSolver's Model Context Protocol (MCP) server, enters the result in a local form, and clicks **Submit**. The demo reports success only when the form server accepts the entry.

| Run mode | What it does | Service usage |
| --- | --- | --- |
| `--balance` | Read the CapSolver account balance. | No browser, model call, or recognition task. |
| Default | Run the browser agent and submit the local form. | Live model and image recognition. |

Model calls and image recognition may incur charges. [View the runnable example](examples/quickstart.py).

## Quick start

The example starts the MCP server as a local process and communicates over standard input and output (stdio). No MCP server URL is required.

Use Python 3.11 or later in the Python 3 series. Run the commands below in a macOS or Linux shell. Cloning this private repository requires a GitHub account with access.

```bash
git clone https://github.com/capsolver-ai/browser-use-capsolver.git
cd browser-use-capsolver
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Browser Use and the MCP server need separate Python environments because their dependencies differ. Install the server and point the client at its interpreter.

```bash
python3 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
export CAPSOLVER_MCP_PYTHON="$PWD/.venv-mcp/bin/python"
```

Set `CAPSOLVER_API_KEY` in the current shell. [`.env.example`](.env.example) lists the variable names. The script reads exported shell variables and does not load this file automatically. Keep real keys out of Git.

### Check the account connection

```bash
.venv/bin/python examples/quickstart.py --balance
```

A successful check prints `CapSolver balance:` and the amount. This command only needs the server interpreter and your CapSolver key.

### Run the browser demo

Also export `OPENAI_API_KEY` and `OPENAI_MODEL`. Choose an OpenAI model that supports tool calls. Install the browser once, then start the agent.

```bash
.venv/bin/browser-use install
.venv/bin/python examples/quickstart.py
```

### What a successful run looks like

Example output for one bundled image:

```text
POST /submit -> 200
Local form accepted. Image: Folder.png Text: folder Mode: provider
```

The image is selected at runtime and can change between runs. The first line confirms that the local form server accepted the submission. The second identifies the image, recognized text, and live provider mode.

## How the integration works

[quickstart.py](examples/quickstart.py) registers a Browser Use action named `read_inventory_label`. The action sends a bundled image through the MCP server and returns the form identifier together with the recognized text. Browser Use types that value into the local form and clicks **Submit**. The server validates both parts before the agent reports success.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `Missing configuration` | Export the named variable in the same shell as the run command. |
| The MCP process cannot start | Verify that `CAPSOLVER_MCP_PYTHON` points to the interpreter where you installed `requirements-mcp.txt`. |
| The form never reports success | Check the local server log. An HTTP 400 means the form rejected the value. If no POST appears, the browser did not complete submission. |
| The model request fails | Check access to the model named in `OPENAI_MODEL` and confirm that it supports tool calls. |
| Waiting for recognition fails after a task ID is returned | Keep the task ID and check the existing task before running again. A new run can submit another billable task. |

## Tests and source

Run the local checks from the repository root. They do not submit paid recognition tasks.

```bash
.venv/bin/python -m unittest discover -s tests -v
```

- [Example files](examples/README.md) and [sample images](examples/samples/)
- [MCP connection and result handling](examples/label_flow.py)
- [Local form and server-side validation](examples/inventory_form.py)
- [CapSolver MCP setup guide](https://docs.capsolver.com/en/guide/mcp/getting-started/)
- [Support](SUPPORT.md) and [contributing](CONTRIBUTING.md)
