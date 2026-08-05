"""Register CapSolver Agent as Browser Use actions."""

import asyncio
import json
import os

from browser_use import Agent, ChatOpenAI, Tools
from capsolver_agent import create_executor


tools = Tools()
capsolver = create_executor()


@tools.action(
    description=(
        "Solve a supported CAPTCHA for a lawful, user-authorized browser workflow. "
        "Call this only when the page URL, CAPTCHA type, and site key are known."
    )
)
async def solve_captcha(captcha_type: str, website_url: str, website_key: str) -> str:
    result = await capsolver.execute(
        "solve_captcha",
        {
            "captcha_type": captcha_type,
            "website_url": website_url,
            "website_key": website_key,
        },
    )
    return json.dumps(result, ensure_ascii=False)


@tools.action(description="Return the current CapSolver account balance.")
async def get_capsolver_balance() -> str:
    result = await capsolver.execute("get_balance", {})
    return json.dumps(result, ensure_ascii=False)


async def main() -> None:
    agent = Agent(
        task=os.getenv(
            "DEMO_TASK",
            "Open an authorized test page and use CapSolver only if a supported CAPTCHA blocks the workflow.",
        ),
        llm=ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini")),
        tools=tools,
    )
    await agent.run()


if __name__ == "__main__":
    asyncio.run(main())
