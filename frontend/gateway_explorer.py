"""Local, read-only AgentCore Gateway learning UI. No model inference."""
import asyncio
import json
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src' / 'mcp_client'))
from gateway_client import (  # noqa: E402
    GATEWAY_URL, GatewayAuth, ClientSession, streamablehttp_client
)

ALLOWED = {
    'inventory___get_stock': 'product_id',
    'inventory___get_price': 'product_id',
    'inventory___track_order': 'order_id',
}


async def discover():
    async with streamablehttp_client(GATEWAY_URL, auth=GatewayAuth()) as (r, w, _):
        async with ClientSession(r, w) as session:
            initialized = await session.initialize()
            start = time.perf_counter()
            result = await session.list_tools()
            tools = list(result.tools)
            while result.nextCursor:
                result = await session.list_tools(cursor=result.nextCursor)
                tools.extend(result.tools)
            return {
                'protocol': initialized.protocolVersion,
                'latency_ms': round((time.perf_counter() - start) * 1000, 2),
                'tools': [t.model_dump(mode='json') for t in tools],
            }


def extract_business(raw):
    if raw.get('structuredContent') is not None:
        return raw['structuredContent']
    for item in raw.get('content', []):
        if item.get('type') == 'text':
            try:
                return json.loads(item['text'])
            except (ValueError, KeyError, TypeError):
                continue
    return None


async def invoke(name, arguments):
    if name not in ALLOWED or set(arguments) != {ALLOWED[name]}:
        raise ValueError('Tool or arguments outside the lab allowlist.')
    async with streamablehttp_client(GATEWAY_URL, auth=GatewayAuth()) as (r, w, _):
        async with ClientSession(r, w) as session:
            initialized = await session.initialize()
            start = time.perf_counter()
            result = await session.call_tool(name, arguments=arguments)
            elapsed = round((time.perf_counter() - start) * 1000, 2)
            raw = result.model_dump(mode='json')
            return {'tool': name, 'arguments': arguments,
                    'protocol': initialized.protocolVersion, 'latency_ms': elapsed,
                    'raw_response': raw, 'business_response': extract_business(raw)}


st.set_page_config(page_title='NovaMind AI | Gateway Explorer', page_icon='🔗', layout='wide')
st.title('NovaMind AI — Gateway Explorer')
st.caption('Live AWS AgentCore Gateway · Read-only learning lab · No LLM inference')
st.sidebar.header('Lab configuration')
from runtime_config import PROFILE, REGION, require_gateway
st.sidebar.write('AWS profile: ' + (PROFILE or 'default credential chain'))
st.sidebar.write('Region: ' + REGION)
st.sidebar.write('Authentication: AWS IAM / SigV4')
st.sidebar.caption('Local use only. Requests use your existing AWS CLI credentials on the server.')
st.sidebar.info('AWS requests occur only when you click Discover or Execute. Small Gateway, Lambda and logging charges may apply.')

if 'discovery' not in st.session_state:
    st.session_state.discovery = None
if 'history' not in st.session_state:
    st.session_state.history = []

st.subheader('1. Discover live MCP tools')
if st.button('Discover / refresh tools', type='primary'):
    try:
        with st.spinner('Connecting and requesting tools/list...'):
            st.session_state.discovery = asyncio.run(discover())
    except Exception as exc:
        st.session_state.discovery = None
        st.error(f'Discovery failed ({type(exc).__name__}). Check your AWS profile and Gateway status.')

info = st.session_state.discovery
if info is None:
    st.info('Click Discover / refresh tools to connect to the live Gateway.')
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric('Discovered tools', len(info['tools']))
c2.metric('MCP protocol', info['protocol'])
c3.metric('Discovery latency', f"{info['latency_ms']:,.2f} ms")
st.success('Last discovery succeeded. This is not a continuous health check.')
with st.expander('View Gateway endpoint and complete discovered schemas'):
    st.code(GATEWAY_URL, language='text')
    st.json(info['tools'])

tools = {t['name']: t for t in info['tools'] if t['name'] in ALLOWED}
if not tools:
    st.warning('No allowed lab tools discovered.')
    st.stop()

st.divider()
st.subheader('2. Execute a business tool')
left, right = st.columns([1, 1])
with left:
    name = st.selectbox('Choose a discovered tool', sorted(tools))
    tool = tools[name]
    st.write(tool.get('description') or '')
    field = ALLOWED[name]
    schema = tool.get('inputSchema', {})
    st.caption('Argument schema returned by Gateway')
    st.json(schema)
    if schema.get('type') != 'object' or schema.get('required') != [field] or schema.get('properties', {}).get(field, {}).get('type') != 'string':
        st.error('Discovered tool schema does not match the expected lab interface.')
        st.stop()
    with st.form('execute_' + name):
        value = st.text_input(field, value='ORD-1001' if field == 'order_id' else 'P1001', max_chars=100)
        submitted = st.form_submit_button('Execute live MCP tool', type='primary')
    if submitted:
        if not value.strip():
            st.warning('Enter a non-empty identifier.')
        else:
            try:
                with st.spinner('Initializing MCP session and invoking Gateway...'):
                    record = asyncio.run(invoke(name, {field: value.strip()}))
                st.session_state.history.insert(0, record)
                st.session_state.history = st.session_state.history[:30]
            except Exception as exc:
                st.error(f'Invocation failed ({type(exc).__name__}). No successful response was recorded.')

with right:
    st.markdown('**Request route**')
    st.code('Browser UI\n    |\nPython MCP client + SigV4\n    |\nAgentCore Gateway\n    |\nInventory target\n    |\nAWS Lambda\n    |\nPackaged JSON dataset', language='text')
    st.caption('Architecture diagram, not per-hop telemetry. Only the client-observed elapsed time is measured.')
    st.write('The UI chooses the tool manually. An LLM will choose tools in the next lab.')

st.divider()
st.subheader('3. Inspect actual execution')
if not st.session_state.history:
    st.info('Execute a tool to see the live result here.')
else:
    last = st.session_state.history[0]
    raw = last['raw_response']
    payload = last['business_response']
    st.caption('Last completed invocation: ' + last['tool'])
    a, b = st.columns(2)
    a.metric('Client-observed tool latency', f"{last['latency_ms']:,.2f} ms")
    b.metric('MCP isError', str(bool(raw.get('isError'))).lower())
    if raw.get('isError'):
        st.error('MCP tool returned an error.')
    elif isinstance(payload, dict) and 'error' in payload:
        st.warning('Business response: ' + str(payload['error']))
    elif payload is None:
        st.warning('No JSON business payload could be decoded; inspect the raw response.')
    else:
        st.success('MCP returned a business response.')
    business, request, response = st.tabs(['Business response', 'Request preview', 'Raw MCP response'])
    with business:
        if isinstance(payload, dict) and not raw.get('isError'):
            if 'stock' in payload:
                st.metric('Available stock', payload['stock'])
            if 'price' in payload:
                st.metric('Price', f"{payload.get('currency', 'INR')} {payload['price']:,}")
            if 'status' in payload:
                st.metric('Order status', payload['status'])
        st.json(payload)
    with request:
        st.caption('Equivalent request body reconstructed from submitted arguments; not a captured network packet. Request ID and authentication headers omitted.')
        st.json({'jsonrpc': '2.0', 'method': 'tools/call', 'params': {'name': last['tool'], 'arguments': last['arguments']}})
    with response:
        st.json(raw)

    st.subheader('4. Session execution history')
    st.dataframe([{'Tool': r['tool'], 'Arguments': json.dumps(r['arguments']), 'Latency (ms)': r['latency_ms'], 'MCP error': bool(r['raw_response'].get('isError')), 'Business error': (r['business_response'].get('error', '') if isinstance(r['business_response'], dict) else '')} for r in st.session_state.history], hide_index=True)
    st.download_button('Export execution evidence (JSON)', json.dumps(st.session_state.history, indent=2), file_name='gateway_explorer_evidence.json', mime='application/json')
    if st.button('Clear session history'):
        st.session_state.history = []
        st.rerun()
