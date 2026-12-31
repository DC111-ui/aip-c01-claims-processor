"""AgentCore Runtime entry point (HTTP protocol, /invocations and /ping served by the SDK)."""

from __future__ import annotations

import traceback
from typing import Any

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from botocore.exceptions import ClientError

from claims_agents import run_assess, run_extract

app = BedrockAgentCoreApp()

RETRYABLE = {"ThrottlingException", "ServiceUnavailableException", "ModelNotReadyException",
             "InternalServerException", "ModelTimeoutException"}


def classify(exc: BaseException) -> str:
    """throttled errors are retried by the workflow; anything else goes to a human."""
    name = type(exc).__name__
    if isinstance(exc, ClientError):
        name = exc.response.get("Error", {}).get("Code", name)
    if name in RETRYABLE or "Throttl" in name or "throttl" in str(exc):
        return "throttled"
    return "failed"


@app.entrypoint
def invoke(payload: dict[str, Any]) -> dict[str, Any]:
    task = payload.get("task")
    try:
        if task == "extract":
            return {"ok": True, "result": run_extract(payload)}
        if task == "assess":
            return {"ok": True, "result": run_assess(payload)}
        return {"ok": False, "error": {"type": "failed", "message": f"Unknown task {task!r}"}}
    except Exception as exc:  # the workflow decides what a failure means; never a default verdict
        traceback.print_exc()
        return {"ok": False, "error": {"type": classify(exc), "name": type(exc).__name__,
                                       "message": str(exc)[:1000]}}


if __name__ == "__main__":
    app.run()
