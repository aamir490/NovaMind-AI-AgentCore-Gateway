"""Local, read-only AgentCore Gateway learning UI. No model inference."""
import asyncio
import json
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'frontend'))
from novamind_ui import apply_style, hero, footer, sidebar_brand, show_working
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
apply_style()
sidebar_brand()
hero('Gateway Explorer','Discover and execute live MCP tools manually, without any LLM inference.',eyebrow='NOVAMIND AI / TOOL CONNECTIVITY',tags=('AWS IAM','SigV4','MCP','Read-only'))
st.sidebar.header('Lab configuration')
from runtime_config import PROFILE, REGION, require_gateway
st.sidebar.write('AWS profile: ' + (PROFILE or 'default credential chain'))
st.sidebar.write('Region: ' + REGION)
st.sidebar.write('Authentication: AWS IAM / SigV4')
st.sidebar.caption('Local use only. Requests use your existing AWS CLI credentials on the server.')
st.sidebar.info('AWS requests occur only when you click Refresh / discover tools or Execute. Small Gateway, Lambda and logging charges may apply.')

if 'discovery' not in st.session_state:
    st.session_state.discovery = None
if 'history' not in st.session_state:
    st.session_state.history = []

# UI-only state: clearing hides results but retains the session evidence.
def clear_gateway_view():
    st.session_state['nm_gateway_visible_count'] = 0
    st.session_state['nm_gateway_blank_inputs'] = True
    for key in list(st.session_state.keys()):
        if key == 'nm_gateway_tool' or key.startswith('nm_gateway_arg_'):
            del st.session_state[key]


def restore_gateway_view():
    st.session_state['nm_gateway_visible_count'] = None


if 'nm_gateway_visible_count' not in st.session_state:
    st.session_state['nm_gateway_visible_count'] = None
st.subheader('1. Discover live MCP tools')
refresh_col, clear_col, restore_col = st.columns(3)
refresh_requested = refresh_col.button('Refresh', type='primary', key='nm_gateway_refresh',
    help='Discover tools again from the live Gateway. No model inference.')
clear_col.button('Clear', key='nm_gateway_clear', on_click=clear_gateway_view,
    help='Reset the input and hide current results. Session evidence is retained.')
restore_col.button('Show history', key='nm_gateway_restore', on_click=restore_gateway_view,
    disabled=st.session_state['nm_gateway_visible_count'] is None,
    help='Show retained results from this browser session.')
st.caption('Refresh performs live MCP discovery. Clear resets the form and visible results only.')
if refresh_requested:
    try:
        with st.spinner('Connecting and requesting tools/list...'):
            st.session_state.discovery = asyncio.run(discover())
    except Exception as exc:
        st.session_state.discovery = None
        st.error(f'Discovery failed ({type(exc).__name__}). Check your AWS profile and Gateway status.')

info = st.session_state.discovery
if info is None:
    st.info('Click Refresh to discover tools from the live Gateway.')
    footer()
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
    footer()
    st.stop()

st.divider()
st.subheader('2. Execute a business tool')
left, right = st.columns([1, 1])
with left:
    name = st.selectbox('Choose a discovered tool', sorted(tools), key='nm_gateway_tool')
    tool = tools[name]
    st.write(tool.get('description') or '')
    field = ALLOWED[name]
    schema = tool.get('inputSchema', {})
    st.caption('Argument schema returned by Gateway')
    st.json(schema)
    if schema.get('type') != 'object' or schema.get('required') != [field] or schema.get('properties', {}).get(field, {}).get('type') != 'string':
        st.error('Discovered tool schema does not match the expected lab interface.')
        footer()
        st.stop()
    with st.form('execute_' + name):
        value = st.text_input(field, value='' if st.session_state.get('nm_gateway_blank_inputs') else ('ORD-1001' if field == 'order_id' else 'P1001'), max_chars=100, key='nm_gateway_arg_' + name)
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
                if st.session_state['nm_gateway_visible_count'] is not None:
                    st.session_state['nm_gateway_visible_count'] = min(30, st.session_state['nm_gateway_visible_count'] + 1)
            except Exception as exc:
                st.error(f'Invocation failed ({type(exc).__name__}). No successful response was recorded.')

with right:
    st.markdown('**Request route**')
    st.code('Browser UI\n    |\nPython MCP client + SigV4\n    |\nAgentCore Gateway\n    |\nInventory target\n    |\nAWS Lambda\n    |\nPackaged JSON dataset', language='text')
    st.caption('Architecture diagram, not per-hop telemetry. Only the client-observed elapsed time is measured.')
    st.write('This page chooses tools manually. The Agentic AI Playground lets the LLM choose automatically.')

st.divider()
st.subheader('3. Inspect actual execution')
visible_count = st.session_state['nm_gateway_visible_count']
visible_history = st.session_state.history if visible_count is None else st.session_state.history[:visible_count]
if not visible_history:
    st.info('Execute a tool to see a new live result here. Use Show history to restore hidden results.')
else:
    last = visible_history[0]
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
    st.dataframe([{'Tool': r['tool'], 'Arguments': json.dumps(r['arguments']), 'Latency (ms)': r['latency_ms'], 'MCP error': bool(r['raw_response'].get('isError')), 'Business error': (r['business_response'].get('error', '') if isinstance(r['business_response'], dict) else '')} for r in visible_history], hide_index=True)
if st.session_state.history:
    st.download_button('Export execution evidence (JSON)', json.dumps(st.session_state.history, indent=2), file_name='gateway_explorer_evidence.json', mime='application/json')
    st.caption('Export includes retained session results, even when hidden. Session retention remains limited to the latest 30 results.')

footer()
