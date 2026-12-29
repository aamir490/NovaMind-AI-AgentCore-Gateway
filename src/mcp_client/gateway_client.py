import asyncio
import json
from pathlib import Path

import boto3
import httpx

from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


from runtime_config import PROFILE, REGION, ROOT, GATEWAY_URL, EVIDENCE, require_gateway


class GatewayAuth(httpx.Auth):

    requires_request_body = True

    def __init__(self):
        require_gateway()
        self.session = boto3.Session(
            profile_name=PROFILE,
            region_name=REGION
        )

    def auth_flow(self, request):

        credentials = self.session.get_credentials()

        if credentials is None:
            raise RuntimeError("AWS credentials unavailable")

        headers = {"host": request.url.host}

        if "content-type" in request.headers:
            headers["content-type"] = request.headers["content-type"]

        signed_request = AWSRequest(
            method=request.method,
            url=str(request.url),
            data=request.content,
            headers=headers
        )

        SigV4Auth(
            credentials.get_frozen_credentials(),
            "bedrock-agentcore",
            REGION
        ).add_auth(signed_request)

        request.headers.update(dict(signed_request.headers))

        yield request


async def main():

    print("Connecting to AgentCore Gateway...")

    async with streamablehttp_client(
        GATEWAY_URL,
        auth=GatewayAuth()
    ) as (reader, writer, _):

        async with ClientSession(reader, writer) as session:

            initialization = await session.initialize()

            print("PASS | MCP initialization")
            print("Protocol:", initialization.protocolVersion)

            response = await session.list_tools()
            tools = list(response.tools)

            while response.nextCursor:
                response = await session.list_tools(
                    cursor=response.nextCursor
                )
                tools.extend(response.tools)

            names = {tool.name for tool in tools}

            expected = {
                "inventory___get_stock",
                "inventory___get_price",
                "inventory___track_order"
            }

            print("\nTotal discovered tools:", len(tools))

            for tool in tools:
                print("\nTool:", tool.name)
                print("Description:", tool.description)
                print("Schema:", json.dumps(
                    tool.inputSchema, indent=2
                ))

            evidence = {
                "protocol": initialization.protocolVersion,
                "tool_count": len(tools),
                "tools": [
                    tool.model_dump(mode="json")
                    for tool in tools
                ]
            }

            EVIDENCE.mkdir(parents=True, exist_ok=True)
            (EVIDENCE / "mcp_tools_list.json").write_text(
                json.dumps(evidence, indent=2),
                encoding="utf-8"
            )

            if names != expected or len(tools) != 3:
                raise RuntimeError(
                    f"Unexpected tools: {names}"
                )

            print("\nPASS | MCP tool discovery: 3/3")


if __name__ == "__main__":
    asyncio.run(main())
