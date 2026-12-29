"""NovaMind Gateway lab: a single, bounded, live Strands agent pilot."""
import argparse
import json
import sys
import time
from pathlib import Path

import boto3
from botocore.config import Config
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src' / 'mcp_client'))
from gateway_client import GATEWAY_URL, GatewayAuth, streamablehttp_client
from runtime_config import PROFILE, REGION, EVIDENCE, require_gateway

MODEL = 'us.amazon.nova-2-lite-v1:0'
QUESTION = 'What is the price of product P1001?'
EXPECTED = {'inventory___get_stock', 'inventory___get_price', 'inventory___track_order'}
MAX_CALLS = 5
MAX_OUTPUT = 512
MAX_BODY_BYTES = 12000
SYSTEM = ('You are a read-only inventory assistant. Use the discovered tools for '
          'all business facts. Select only the tools needed for the question. '
          'Never invent prices, stock or order status. Do not repeat a successful '
          'lookup. Report errors honestly. Keep the final answer concise.')


class PilotBudget:
    def __init__(self):
        self.attempts = 0
        self.responses = []

    def before_send(self, request, **kwargs):
        if self.attempts >= MAX_CALLS:
            raise RuntimeError('STOP: model HTTP attempt limit reached')
        body = request.body
        if isinstance(body, str):
            body = body.encode('utf-8')
        if not isinstance(body, bytes) or len(body) > MAX_BODY_BYTES:
            raise RuntimeError('STOP: unexpected or oversized model request')
        payload = json.loads(body)
        maximum = payload.get('inferenceConfig', {}).get('maxTokens')
        if not isinstance(maximum, int) or not 1 <= maximum <= MAX_OUTPUT:
            raise RuntimeError('STOP: missing or excessive output-token limit')
        self.attempts += 1
        print(f'MODEL HTTP ATTEMPT | {self.attempts}/{MAX_CALLS}', flush=True)

    def reject_stream(self, **kwargs):
        raise RuntimeError('STOP: streaming inference is not enabled in this pilot')

    def after_call(self, http_response, parsed, **kwargs):
        usage = parsed.get('usage', {})
        self.responses.append({'http_status': http_response.status_code,
                               'usage': usage, 'stop_reason': parsed.get('stopReason')})
        print('MODEL USAGE |', json.dumps(usage), flush=True)


def _run_pilot():
    require_gateway()
    budget = PilotBudget()
    aws = boto3.Session(profile_name=PROFILE, region_name=REGION)
    aws.events.register('before-send.bedrock-runtime.Converse', budget.before_send)
    aws.events.register('before-send.bedrock-runtime.ConverseStream', budget.reject_stream)
    aws.events.register('after-call.bedrock-runtime.Converse', budget.after_call)
    model = BedrockModel(model_id=MODEL, boto_session=aws, streaming=False,
                         max_tokens=MAX_OUTPUT, temperature=0,
                         boto_client_config=Config(retries={'total_max_attempts': 1, 'mode': 'standard'},
                                                   connect_timeout=10, read_timeout=90))
    mcp = MCPClient(lambda: streamablehttp_client(GATEWAY_URL, auth=GatewayAuth()))
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    marker = EVIDENCE / 'phase12_question01_attempt.lock'
    report_path = EVIDENCE / 'phase12_question01_result.json'
    if marker.exists() or report_path.exists():
        raise RuntimeError('Question 01 already reserved. Inspect its evidence; do not rerun.')
    with mcp:
        tools = []
        token = None
        while True:
            page = mcp.list_tools_sync(pagination_token=token)
            tools.extend(page)
            token = page.pagination_token
            if token is None:
                break
        names = [tool.tool_name for tool in tools]
        if set(names) != EXPECTED or len(names) != len(EXPECTED):
            raise RuntimeError(f'Unexpected tool catalog: {names}')
        print('DISCOVERED |', ', '.join(names))
        agent = Agent(model=model, tools=tools, system_prompt=SYSTEM, callback_handler=None)
        # Reserve the one approved pilot before any inference, even if it later fails.
        with marker.open('x', encoding='utf-8') as f:
            f.write(QUESTION + '\n')
        started = time.perf_counter()
        report = {'question': QUESTION, 'model_id': MODEL, 'discovered_tools': names,
                  'status': 'FAILED_OR_INCOMPLETE'}
        try:
            print('QUESTION |', QUESTION, flush=True)
            result = agent(QUESTION)
            report['answer'] = str(result)
            report['stop_reason'] = str(result.stop_reason)
            print('\nANSWER |', report['answer'])
            report['status'] = 'COMPLETED_PENDING_REVIEW'
        except Exception as exc:
            report['error'] = str(exc)
            raise
        finally:
            report['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
            report['model_http_attempts'] = budget.attempts
            report['model_responses'] = budget.responses
            report['messages'] = agent.messages
            report['tool_events'] = [block for msg in agent.messages
                                     for block in msg.get('content', [])
                                     if 'toolUse' in block or 'toolResult' in block]
            report['tool_names_requested'] = [b['toolUse']['name'] for b in report['tool_events'] if 'toolUse' in b]
            inp = sum(r['usage'].get('inputTokens', 0) for r in budget.responses)
            out = sum(r['usage'].get('outputTokens', 0) for r in budget.responses)
            report['reported_input_tokens'] = inp
            report['reported_output_tokens'] = out
            report['estimated_inference_usd'] = round((inp * .30 + out * 2.50) / 1_000_000, 8)
            report['usage_complete'] = bool(budget.attempts and len(budget.responses) == budget.attempts and all('inputTokens' in r['usage'] and 'outputTokens' in r['usage'] for r in budget.responses))
            report_path.write_text(json.dumps(report, indent=2, default=str), encoding='utf-8')
            print('\nTOOL EVENTS |', json.dumps(report['tool_events'], indent=2, default=str))
            print('SUMMARY |', json.dumps({k: report[k] for k in ('status', 'model_http_attempts', 'reported_input_tokens', 'reported_output_tokens', 'estimated_inference_usd', 'usage_complete', 'latency_ms')}))
            print('EVIDENCE |', report_path)
            if report['status'] == 'COMPLETED_PENDING_REVIEW' and not report['usage_complete']:
                raise RuntimeError('STOP: incomplete model usage evidence; review before further calls')


def run():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    lock = EVIDENCE / 'phase12_chat_in_progress.lock'
    with lock.open('x', encoding='utf-8') as f:
        f.write('CLI pilot question 01\n')
    try:
        if any(EVIDENCE.glob('phase12_question*_result.json')) or any(EVIDENCE.glob('phase13_custom*_result.json')) or any(EVIDENCE.glob('*_attempt.lock')):
            raise RuntimeError('Existing execution evidence; use the chat page for remaining questions.')
        _run_pilot()
    finally:
        lock.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--live', action='store_true', help='Run the single approved question')
    args = parser.parse_args()
    if args.live:
        run()
    else:
        print('PASS | Agent module imports; no model calls initiated')
