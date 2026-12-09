"""Recognize a bundled office-supply label using the live provider."""

import base64
import os
import secrets
import sys
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SAMPLES = Path(__file__).with_name("samples")


def pick_label():
    return secrets.choice(sorted(SAMPLES.glob("*.png")))


def required(*keys):
    missing = [key for key in keys if not os.environ.get(key, "").strip()]
    if missing:
        raise SystemExit("Missing configuration: " + ", ".join(missing))
    return [os.environ[key] for key in keys]


def server_params(python=None):
    key, = required("CAPSOLVER_API_KEY")
    env = {"CAPSOLVER_API_KEY": key, "CAPSOLVER_OFFLINE": "0"}
    if os.getenv("CAPSOLVER_STATE_DIR"):
        env["CAPSOLVER_STATE_DIR"] = os.environ["CAPSOLVER_STATE_DIR"]
    return {"command": python or sys.executable, "args": ["-m", "capsolver_mcp"], "env": env}


@asynccontextmanager
async def session_for(python=None):
    async with stdio_client(StdioServerParameters(**server_params(python))) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            yield session


def structured(response):
    # The two MCP client versions use different field names.
    data = getattr(response, "structured_content", None) or getattr(response, "structuredContent", None) or {}
    if getattr(response, "is_error", False) or getattr(response, "isError", False) or not data.get("ok"):
        error = data.get("error") or {}
        raise RuntimeError(f"MCP tool failed: {error.get('code', 'unknown') if isinstance(error, dict) else 'unknown'}")
    if data.get("execution_mode") != "provider":
        raise RuntimeError("The server did not report provider mode.")
    return data


async def account_balance(client):
    """Return only the numeric balance, without any other account details."""
    data = structured(await client.call_tool("get_account_balance", {}))
    balance = (data.get("account") or {}).get("balance")
    if type(balance) not in (int, float):
        raise RuntimeError("The provider did not return a numeric balance.")
    return balance


async def read_label(client, sample, request_id):
    if sample not in SAMPLES.glob("*.png"):
        raise ValueError("Select a bundled inventory label.")
    print("Request ID:", request_id, flush=True)
    data = structured(await client.call_tool("create_task", {
        "task": {"type": "ImageToTextTask", "body": base64.b64encode(sample.read_bytes()).decode("ascii")},
        "request_id": request_id,
    }))
    task_id = data.get("task_id")
    if not task_id:
        raise RuntimeError(f"No task ID returned. Keep request ID {request_id}.")
    if data.get("state") == "processing":
        try:
            reply = await client.call_tool("wait_for_result", {"task_id": task_id, "timeout": 60})
        except Exception as exc:
            raise RuntimeError(
                f"Wait failed ({type(exc).__name__}). Check existing task {task_id} before submitting again."
            ) from exc
        try:
            data = structured(reply)
        except RuntimeError as exc:
            raise RuntimeError(f"{exc}. Check existing task {task_id} before submitting again.") from exc
    text = (data.get("solution") or {}).get("text")
    if data.get("state") != "ready" or data.get("task_id") != task_id or not isinstance(text, str) or not text.strip():
        raise RuntimeError(f"No readable label returned. Keep task ID {task_id}.")
    return {"task_id": task_id, "text": text, "execution_mode": data["execution_mode"], "state": data["state"]}


def matches_label(text, sample):
    # Only printed office labels use this comparison. Preserve the original text.
    return text.strip().casefold() == sample.stem.casefold()


def new_request():
    return str(uuid.uuid4())
