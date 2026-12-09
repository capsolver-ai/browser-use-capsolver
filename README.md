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

Set `CAPSOLVER_API_KEY`, `OPENAI_API_KEY` and `OPENAI_MODEL` in your shell. Use an OpenAI model that supports tool calls. The program makes real provider and model requests, which may incur charges.

```bash
.venv/bin/python examples/quickstart.py
```

The agent calls the inventory-label action and receives the recognized text through the MCP server's standard input/output (stdio) connection. It enters the value and clicks Submit. Look for `POST /submit -> 200` followed by `Local form accepted.` The selected image and its text may vary. This example covers ordinary image recognition and a local form. It does not test a third-party website.

## Check the account connection

With the same client and server environments, run the following read-only command to display your CapSolver balance in your own terminal. It requires the server interpreter and CapSolver API key, without a model key or an OCR submission. The browser agent also registers the balance tool.

```bash
.venv/bin/python examples/quickstart.py --balance
```

See [the example files](examples/README.md) and the [MCP getting started guide](https://docs.capsolver.com/en/guide/mcp/getting-started/).
