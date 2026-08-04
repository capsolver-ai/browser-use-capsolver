import asyncio
from browser_use import Agent, ChatOpenAI
from browser_use_capsolver import create_capsolver_tools


async def main() -> None:
    agent = Agent(
        task="Complete my authorized browser workflow and recover if verification appears.",
        llm=ChatOpenAI(model="gpt-4.1-mini"),
        tools=create_capsolver_tools(),
    )
    await agent.run()


if __name__ == "__main__":
    asyncio.run(main())
