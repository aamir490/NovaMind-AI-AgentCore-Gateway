import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = os.environ.get("AWS_PROFILE") or None
REGION = os.environ.get("AWS_REGION", "us-east-1")
GATEWAY_URL = os.environ.get("NOVAMIND_GATEWAY_URL", "").strip()
EVIDENCE = ROOT / ".runtime" / "evidence"


def require_gateway():
    if REGION != "us-east-1":
        raise RuntimeError("This lab uses us-east-1 and a US Nova inference profile.")
    pattern = r"https://[a-z0-9-]+\.gateway\.bedrock-agentcore\." + re.escape(REGION) + r"\.amazonaws\.com/mcp"
    if not re.fullmatch(pattern, GATEWAY_URL):
        raise RuntimeError("Set NOVAMIND_GATEWAY_URL to your own regional AgentCore Gateway MCP endpoint.")
    return GATEWAY_URL
