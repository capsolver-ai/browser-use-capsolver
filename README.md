# Browser Use with CapSolver MCP

Read a printed inventory label with CapSolver MCP, then submit it in a local form with Browser Use. The browser is restricted to the loopback address. The form server checks the label and a fresh form identifier. The program reports success only after the server accepts the submission.

## Quick start

Use Python 3.11. From the repository root, create separate environments for the Browser Use client and the MCP server. Their Python MCP dependencies differ.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/browser-use install

python3.11 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
export CAPSOLVER_MCP_PYTHON="$PWD/.venv-mcp/bin/python"
```

Export the variables below in the same shell you will use to run the example. The browser demo makes live model and image-recognition requests, which may incur charges.

| Variable | Browser demo | Balance check | What to set |
| --- | --- | --- | --- |
| `CAPSOLVER_MCP_PYTHON` | Required | Required | Absolute path to the server environment's Python executable, as set above. |
| `CAPSOLVER_API_KEY` | Required | Required | Your CapSolver API key. The local MCP server uses it to call the provider. |
| `OPENAI_API_KEY` | Required | Unused | Your OpenAI API key. Browser Use uses it to run the agent. |
| `OPENAI_MODEL` | Required | Unused | A model that supports tool calls. The live example was verified with `gpt-4.1-mini`. |

[.env.example](.env.example) lists the variable names. The script reads the shell environment and does not load that file automatically. Keep real keys out of the repository.

```bash
.venv/bin/python examples/quickstart.py
```

## Check the account connection

With the same client and server environments, run the following read-only command to display your CapSolver balance in your own terminal. It requires the server interpreter and CapSolver API key, without a model key or an OCR submission. The browser agent also registers the balance tool.

```bash
.venv/bin/python examples/quickstart.py --balance
```

## How the integration works

1. The client starts the server environment's Python interpreter with `-m capsolver_mcp`. They exchange MCP messages over the subprocess's standard input and output (stdio). No server URL or listening port is needed for MCP.
2. Browser Use registers a tool called `read_inventory_label`. When the agent calls it, the tool submits a bundled PNG for image-to-text recognition. If the provider reports that the task is still processing, the client waits on the same task ID. Repeated tool calls during the same run reuse the completed result.
3. The agent types the form identifier and recognized text into the local page and clicks **Submit**. The form server checks both values. Browser Use reports success only after that check passes.

The following excerpt from [label_flow.py](examples/label_flow.py) opens the MCP session used by the tool.

```python
@asynccontextmanager
async def session_for(python=None):
    async with stdio_client(StdioServerParameters(**server_params(python))) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            yield session
```

Inside that session, [quickstart.py](examples/quickstart.py) registers the action below and passes the tools registry to the agent. The lock prevents simultaneous calls from submitting the same image twice.

```python
@tools.action("Read the office label for this local inventory form.")
async def read_inventory_label() -> str:
    nonlocal record
    async with lock:
        if record is None:
            record = await read_label(client, sample, request_id)
    return prefix + "-" + record["text"]
```

## What a successful run looks like

These lines came from a live run with the bundled `Folder.png`. A new run may select a different image.

```text
POST /submit -> 200
Local form accepted. Image: Folder.png Text: folder Mode: provider
```

`Mode: provider` confirms live recognition. `POST /submit -> 200` confirms that the local server accepted the browser submission. This example verifies a local inventory form only.

## Troubleshooting

| What you see | What to check |
| --- | --- |
| `Missing configuration` | Export the variable named in the message in the same shell as the run command. Use the table above to see which variables the selected command needs. |
| The MCP process cannot start or cannot import `capsolver_mcp` | Check that `CAPSOLVER_MCP_PYTHON` points to `.venv-mcp/bin/python` and that you installed `requirements-mcp.txt` in that environment. Then run the balance check to verify the connection independently of the browser. |
| The balance check works but the model request fails | Check the OpenAI key, access to the selected model, and support for tool calls. A balance check does not contact OpenAI. |
| Recognition succeeds but the form is not accepted | Look for `POST /submit` in the server log. A 400 means the submitted value failed validation. If no POST was logged, check whether the agent reached the Submit step. The field needs the full value returned by the action, including the form identifier. |

See [the example files](examples/README.md) and the [MCP getting started guide](https://docs.capsolver.com/en/guide/mcp/getting-started/).
