import json
from typing import Any

from browser_use import Tools
from capsolver_agent.schema import create_executor


def create_capsolver_tools(api_key: str | None = None) -> Tools:
    """Return Browser Use ``Tools`` with CapSolver actions registered."""
    tools = Tools()
    executor = create_executor(api_key=api_key)

    @tools.action(description="Solve a CAPTCHA from its type, page URL, and site key. Use only for authorized workflows.")
    async def solve_captcha(captcha_type: str, website_url: str, website_key: str) -> str:
        result = await executor.execute("solve_captcha", {
            "captcha_type": captcha_type, "website_url": website_url, "website_key": website_key,
        })
        return json.dumps(result)

    @tools.action(description="Check the CapSolver account balance.")
    async def get_capsolver_balance() -> str:
        return json.dumps(await executor.execute("get_balance", {}))

    return tools

__version__ = "0.1.0"
