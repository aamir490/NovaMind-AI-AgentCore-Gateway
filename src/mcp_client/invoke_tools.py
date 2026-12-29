import asyncio
import json
import time

from gateway_client import (
    ROOT,
    GATEWAY_URL,
    GatewayAuth,
    ClientSession,
    streamablehttp_client
)


from runtime_config import EVIDENCE

EXPECTED_RESPONSES = {'stock': {'product_id': 'P1001', 'product': 'Samsung Galaxy S25', 'stock': 25, 'available': True}, 'price': {'product_id': 'P1001', 'product': 'Samsung Galaxy S25', 'price': 74999, 'currency': 'INR'}, 'order': {'order_id': 'ORD-1001', 'status': 'Shipped'}, 'unknown_product': {'error': 'Product not found'}}

TESTS = [
    (
        "stock",
        "inventory___get_stock",
        {"product_id": "P1001"}
    ),
    (
        "price",
        "inventory___get_price",
        {"product_id": "P1001"}
    ),
    (
        "order",
        "inventory___track_order",
        {"order_id": "ORD-1001"}
    ),
    (
        "unknown_product",
        "inventory___get_stock",
        {"product_id": "INVALID-PRODUCT"}
    )
]


def extract_payload(response):
    if response.structuredContent is not None:
        return response.structuredContent

    for item in response.content:
        if item.type == "text":
            try:
                return json.loads(item.text)
            except json.JSONDecodeError:
                continue

    raise ValueError("No JSON business response found")


async def main():

    evidence = EVIDENCE
    evidence.mkdir(parents=True, exist_ok=True)
    results = []

    async with streamablehttp_client(
        GATEWAY_URL,
        auth=GatewayAuth()
    ) as (reader, writer, _):

        async with ClientSession(reader, writer) as session:

            await session.initialize()

            print("PASS | MCP session initialized")

            for name, tool, arguments in TESTS:

                expected = EXPECTED_RESPONSES[name]

                started = time.perf_counter()

                response = await session.call_tool(
                    tool,
                    arguments=arguments
                )

                latency = round(
                    (time.perf_counter() - started) * 1000,
                    2
                )

                record = {
                    "test": name,
                    "tool": tool,
                    "arguments": arguments,
                    "latency_ms": latency,
                    "raw_response": response.model_dump(
                        mode="json"
                    )
                }

                try:
                    payload = extract_payload(response)

                    passed = (
                        payload == expected
                        and not response.isError
                    )

                    record["business_response"] = payload
                    record["expected_response"] = expected
                    record["passed"] = passed

                except ValueError as exc:
                    passed = False
                    record["passed"] = False
                    record["error"] = str(exc)

                results.append(record)

                (evidence / "mcp_invocation_results.json").write_text(
                    json.dumps(results, indent=2),
                    encoding="utf-8"
                )

                print("\n" + "=" * 50)
                print("Tool:", tool)
                print("Arguments:", arguments)
                print("Latency:", latency, "ms")
                print(json.dumps(record, indent=2))
                print("PASS" if passed else "FAIL", "|", name)

    passed_count = sum(r["passed"] for r in results)

    print("\nFINAL RESULT:", passed_count, "/", len(TESTS))

    if passed_count != len(TESTS):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
