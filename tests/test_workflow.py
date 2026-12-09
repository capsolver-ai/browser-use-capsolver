import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from inventory_form import local_form
from label_flow import SAMPLES, read_label


def submit(origin, value):
    request = Request(origin + "/submit", data=urlencode({"response": value}).encode())
    # Always exercise the local server directly, including on machines with a proxy.
    with build_opener(ProxyHandler({})).open(request, timeout=5) as response:
        return response.status


class LocalFormTests(unittest.TestCase):
    def test_accepts_current_identifier_and_matching_label(self):
        with local_form(SAMPLES / "Folder.png") as (origin, prefix, accepted):
            self.assertEqual(submit(origin, prefix + "-folder"), 200)
            self.assertTrue(accepted.wait(timeout=1))

    def test_rejects_wrong_label_or_identifier(self):
        with local_form(SAMPLES / "Folder.png") as (origin, prefix, accepted):
            for value in (prefix + "-paper", "old-form-folder"):
                with self.subTest(value=value), self.assertRaises(HTTPError) as error:
                    submit(origin, value)
                try:
                    self.assertEqual(error.exception.code, 400)
                    self.assertFalse(accepted.is_set())
                finally:
                    error.exception.close()


class TaskWaitTests(unittest.IsolatedAsyncioTestCase):
    async def test_failed_wait_preserves_task_id_without_resubmitting(self):
        task_id = "existing-task"
        pending = SimpleNamespace(structured_content={
            "ok": True, "execution_mode": "provider", "state": "processing", "task_id": task_id,
        })
        rejected = SimpleNamespace(structured_content={"ok": False, "error": {"code": "WAIT_TIMEOUT"}})
        for failure, reason in ((rejected, "WAIT_TIMEOUT"), (TimeoutError(), "TimeoutError")):
            with self.subTest(reason=reason):
                client = SimpleNamespace(call_tool=AsyncMock(side_effect=[pending, failure]))
                with self.assertRaises(RuntimeError) as error:
                    await read_label(client, SAMPLES / "Folder.png", "test-request")
                self.assertIn(task_id, str(error.exception))
                self.assertIn(reason, str(error.exception))
                calls = client.call_tool.await_args_list
                self.assertEqual([call.args[0] for call in calls], ["create_task", "wait_for_result"])
                self.assertEqual(calls[1].args[1]["task_id"], task_id)
