# Browser Use + CapSolver MCP examples

[![Demo repository](https://img.shields.io/badge/type-runnable%20demo-0A7BBB)](#repository-scope)
[![CI](https://github.com/capsolver-ai/browser-use-capsolver/actions/workflows/ci.yml/badge.svg)](https://github.com/capsolver-ai/browser-use-capsolver/actions/workflows/ci.yml)
[![License: ISC](https://img.shields.io/badge/license-ISC-green.svg)](LICENSE)

Run a Browser Use agent that reads an inventory label through CapSolver MCP and submits a local form.

> This is an examples repository. It is not a separately published Python package and does not contain another CapSolver SDK.

## Repository scope

| This repository contains | This repository does not contain |
| --- | --- |
| Browser Use action registration | A `browser-use-capsolver` PyPI package |
| Runnable integration examples | A second implementation of label recognition |
| Environment and CI templates | Independent SDK releases or versioning |

## How it works

1. The Browser Use action sends a bundled image to the MCP server over standard input and output (stdio).
2. The server returns the recognized text. If the task is still processing, the action waits on the same task ID.
3. The agent enters the form identifier and text, then clicks **Submit**. The local server validates both before the example prints `Local form accepted.`

## Quick start

Use Python 3.11 or later and a CapSolver API key. The agent also needs an OpenAI key and a model that supports tool calls. Run these commands in a macOS or Linux shell.

```bash
git clone https://github.com/capsolver-ai/browser-use-capsolver.git
cd browser-use-capsolver
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
browser-use install
python -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
export CAPSOLVER_MCP_PYTHON="$PWD/.venv-mcp/bin/python"
```

The browser client and MCP server use separate Python environments because their dependencies differ. Export `CAPSOLVER_API_KEY`, `OPENAI_API_KEY`, and `OPENAI_MODEL` in the same shell. See [`.env.example`](.env.example) for the variable names.

Use `python examples/quickstart.py --balance` for a balance check without a model call. Run `python examples/quickstart.py` for the live browser example. Model calls and image recognition may incur charges.

## Troubleshooting

If the MCP server does not start, tools are missing, or you run into authentication or task errors, see the [CapSolver MCP troubleshooting guide](https://docs.capsolver.com/en/guide/mcp/troubleshooting/).

## Key integration code

```python
@tools.action("Read the current CapSolver balance only when requested.")
async def get_capsolver_balance() -> str:
    return str(await account_balance(client))
```

See [`examples/quickstart.py`](examples/quickstart.py) for the complete example.

## Available CapSolver actions

- `read_inventory_label` reads the bundled image and returns the value for the local form.
- `get_capsolver_balance` reads the account balance on request.

## Project layout

```text
examples/quickstart.py   Browser Use action registration and agent run
examples/label_flow.py   MCP setup and result handling
requirements.txt         Browser Use client dependencies
requirements-mcp.txt     Standalone MCP server dependencies
tests/test_demo.py        Offline structure and syntax checks
.github/workflows/ci.yml  Demo validation on supported Python versions
```

## Documentation

- [Current MCP documentation](https://docs.capsolver.com/en/guide/mcp/overview/)
- [Browser Use custom tools](https://docs.browser-use.com/open-source/customize/tools/add)

## Responsible use

Use these examples only for lawful, user-authorized automation that respects the target site's terms and policies. Never commit API keys, cookies, proxy credentials, solved tokens, or private target data.

## Contributing and support

See [CONTRIBUTING.md](CONTRIBUTING.md), [SUPPORT.md](SUPPORT.md), and [SECURITY.md](SECURITY.md).

## License and attribution

Licensed under the [ISC License](LICENSE). Browser Use is a third-party project. This repository is maintained by CapSolver and is not affiliated with or endorsed by Browser Use.
