# Contributing

Thanks for helping improve this CapSolver integration demo.

1. Open an issue before proposing a large change.
2. Keep CapSolver behavior in the [standalone MCP server](https://github.com/capsolver-ai/capsolver-mcp); this repository should contain examples only.
3. Add or update a runnable file under `examples/`.
4. Complete the README environment setup, then run `.venv/bin/python -m unittest discover -s tests -v`. Keep `CAPSOLVER_MCP_PYTHON` set to include the stdio check. The tests do not need provider keys.
5. Never commit API keys, cookies, tokens, proxy credentials, or target-site account data.

Examples must be limited to lawful, user-authorized, terms-compliant automation.
