import argparse
import asyncio
import sys

from browser_use import Agent, Browser, ChatOpenAI, Tools
from inventory_form import local_form
from label_flow import account_balance, new_request, pick_label, read_label, required, session_for


async def main(balance_only=False):
    if balance_only:
        python, = required("CAPSOLVER_MCP_PYTHON")
        async with session_for(python) as client:
            print("CapSolver balance:", await account_balance(client))
        return

    python, _, model = required("CAPSOLVER_MCP_PYTHON", "OPENAI_API_KEY", "OPENAI_MODEL")
    sample, request_id = pick_label(), new_request()
    async with session_for(python) as client:
        with local_form(sample) as (origin, prefix, accepted):
            tools = Tools()
            record = None
            lock = asyncio.Lock()

            @tools.action("Read the current CapSolver balance only when requested.")
            async def get_capsolver_balance() -> str:
                return str(await account_balance(client))

            @tools.action("Read the office label for this local inventory form.")
            async def read_inventory_label() -> str:
                nonlocal record
                async with lock:
                    if record is None:
                        try:
                            record = await read_label(client, sample, request_id)
                        except RuntimeError as exc:
                            print(exc, file=sys.stderr, flush=True)
                            raise
                return prefix + "-" + record["text"]

            browser = Browser("chromium", headless=True, allowed_domains=["127.0.0.1"])
            try:
                agent = Agent(
                    task=(
                        "Call read_inventory_label once, then execute the following browser Python "
                        "cell. Replace LABEL_VALUE with the exact string returned by the tool. "
                        "Use the literal as returned, including the prefix.\n"
                        f"new_tab({origin + '/'!r})\n"
                        "wait_for_load()\n"
                        "js(\"document.querySelector('input[name=response]').focus()\")\n"
                        "type_text(LABEL_VALUE)\n"
                        "js(\"document.querySelector('button[type=submit]').click()\")\n"
                        "Then read the page text and finish."
                    ),
                    llm=ChatOpenAI(model=model), browser=browser, tools=tools, judge=False,
                )
                await agent.run(max_steps=10, timeout=120)
                if record is None or not accepted.is_set():
                    raise RuntimeError("The inventory form did not accept a provider result.")
                print("Local form accepted.", "Image:", sample.name, "Text:", record["text"],
                      "Mode:", record["execution_mode"])
            finally:
                await browser.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the local inventory demo or check the account balance.")
    parser.add_argument("--balance", action="store_true", help="Read the account balance without using a model.")
    asyncio.run(main(parser.parse_args().balance))
