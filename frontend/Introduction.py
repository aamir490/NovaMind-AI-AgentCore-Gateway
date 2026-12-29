"""NovaMind AI introduction — static and offline, even when AWS is unavailable."""
import streamlit as st
from novamind_ui import apply_style, hero, footer, sidebar_brand

st.set_page_config(page_title='NovaMind AI | Introduction', page_icon='🟢', layout='wide')
apply_style()
sidebar_brand()
st.sidebar.caption('Local demonstration · Synthetic business data · Read-only tools')
hero('NovaMind AI', 'AgentCore Gateway Explorer — intelligent agents, secure tool connectivity and grounded business answers.', tags=('Amazon Bedrock','Nova 2 Lite','AgentCore Gateway','MCP','Strands SDK'))
st.markdown('**Built by Aamir**  ·  Hands-on AWS Agentic AI engineering project')
a,b,c = st.columns(3)
a.metric('Synthetic products','5,000')
b.metric('Synthetic orders','25,000')
c.metric('Read-only MCP tools','3')
left,right=st.columns(2)
with left:
    st.page_link('pages/01_Gateway_Explorer.py',label='Explore Gateway tools',icon='🔗')
with right:
    st.page_link('pages/02_Agentic_AI_Chat.py',label='Open Agentic AI Playground',icon='🤖')
left,right=st.columns(2)
with left:
    st.page_link('pages/03_Product_Catalog.py',label='Browse Product Catalog',icon='📦')
with right:
    st.page_link('pages/04_Order_Catalog.py',label='Browse Order Catalog',icon='📋')
st.caption('Catalog browsing reads local synthetic JSON snapshots; only explicit AI or Gateway executions contact AWS.')
st.divider()
st.markdown('<div class="nm-section">01 / The business problem</div>',unsafe_allow_html=True)
st.header('From a question to a business answer')
st.write('A language model cannot automatically access private inventory or order data. This lab demonstrates how an AI agent discovers approved business tools, selects the right operations, retrieves records and generates an answer based on those results.')
x,y,z=st.columns(3)
for col,title,desc in [(x,'Product pricing','Retrieve the stored INR price using a product ID.'),(y,'Stock availability','Check the available quantity of a product.'),(z,'Order tracking','Retrieve the recorded order status by order ID.')]:
    with col:
        with st.container(border=True):
            st.subheader(title); st.write(desc)
st.markdown('<div class="nm-section">02 / Architecture</div>',unsafe_allow_html=True)
st.header('How AgentCore Gateway connects intelligence to tools')
st.write('The Gateway is the managed MCP-facing connectivity layer. It authenticates the incoming client, exposes tool definitions, routes calls to the registered Lambda target and returns results. The model chooses tools; Strands coordinates execution; Lambda reads the dataset.')
st.markdown("""
<div style="max-width:700px;margin:18px auto;text-align:center;color:#e7f8ef;line-height:1.5">
  <div style="background:#132b24;border:1px solid #35a880;border-radius:12px;padding:13px"><b>User / Streamlit</b><br><small>Natural-language business question</small></div>
  <div style="color:#34d399;font-size:22px">↕</div>
  <div style="background:#292341;border:1px solid #a78bfa;border-radius:12px;padding:16px">
    <div style="color:#c4b5fd;font-size:12px;letter-spacing:1px;margin-bottom:8px">AGENT INTELLIGENCE</div>
    <div style="display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap"><div><b>Strands Agent</b><br><small>Execution loop</small></div><span style="color:#c4b5fd;font-size:22px">↔</span><div><b>Amazon Bedrock</b><br><small>Nova 2 Lite</small></div></div>
  </div>
  <div style="color:#34d399;font-size:22px">↕ <span style="font-size:11px">MCP · IAM / SigV4</span></div>
  <div style="background:#372c1d;border:1px solid #f59e0b;border-radius:12px;padding:13px"><b>AgentCore Gateway</b><br><small>Discover and route approved tools</small></div>
  <div style="color:#34d399;font-size:22px">↕ <span style="font-size:11px">Gateway IAM role</span></div>
  <div style="background:#372c1d;border:1px solid #f59e0b;border-radius:12px;padding:13px"><b>AWS Lambda · Inventory target</b><br><small>get_price &nbsp; | &nbsp; get_stock &nbsp; | &nbsp; track_order</small></div>
  <div style="color:#34d399;font-size:22px">↕</div>
  <div style="background:#132b24;border:1px solid #35a880;border-radius:12px;padding:13px"><b>Packaged JSON data</b><br><small>5,000 synthetic products · 25,000 synthetic orders</small></div>
</div>
""", unsafe_allow_html=True)
st.caption('Logical architecture, not live per-service telemetry. Agent and frontend run locally; Gateway, Bedrock and Lambda run on AWS. No AgentCore Runtime or external database is deployed.')
st.markdown('<div class="nm-section">03 / Inside the agent execution loop</div>',unsafe_allow_html=True)
st.header('How a question becomes an answer')
st.write('Follow one real example from the lab: the model selects a tool, Strands executes it through Gateway, and the model receives the result before answering. The seven steps below describe the observed execution and known backend route.')
st.markdown('<section class="nm-journey" aria-label="Seven-step historical agent execution"><div class="nm-journey-label">OBSERVED RUN · QUESTION 01</div><ol><li class="nm-journey-step nm-journey-user"><span class="nm-journey-icon" aria-hidden="true">👤</span><div class="nm-journey-copy"><strong>User question</strong><p>What is the price of product P1001?</p></div></li><li class="nm-journey-step nm-journey-model"><span class="nm-journey-icon" aria-hidden="true">🧠</span><div class="nm-journey-copy"><strong>Nova 2 Lite — Model call 1</strong><p>Identified the required tool and product ID.</p></div></li><li class="nm-journey-step nm-journey-agent"><span class="nm-journey-icon" aria-hidden="true">🤖</span><div class="nm-journey-copy"><strong>Strands Agent</strong><p>Executed inventory___get_price with P1001.</p></div></li><li class="nm-journey-step nm-journey-aws"><span class="nm-journey-icon" aria-hidden="true">🔗</span><div class="nm-journey-copy"><strong>AgentCore Gateway</strong><p>Authenticated and routed the MCP request.</p></div></li><li class="nm-journey-step nm-journey-aws"><span class="nm-journey-icon" aria-hidden="true">☁</span><div class="nm-journey-copy"><strong>AWS Lambda</strong><p>Retrieved price: 74999 INR from the packaged JSON data.</p></div></li><li class="nm-journey-step nm-journey-model"><span class="nm-journey-icon" aria-hidden="true">🧠</span><div class="nm-journey-copy"><strong>Nova 2 Lite — Model call 2</strong><p>Converted the tool result into a natural-language answer.</p></div></li><li class="nm-journey-step nm-journey-done"><span class="nm-journey-icon" aria-hidden="true">✓</span><div class="nm-journey-copy"><strong>Final answer</strong><p>Samsung Galaxy S25 costs ₹74,999.</p></div></li></ol><div class="nm-journey-note">Execution sequence reconstructed from actual model and tool events. Service-level steps describe the implemented route, not measured per-hop traces.</div></section>', unsafe_allow_html=True)
p,q,r=st.columns(3)
p.metric('Model HTTP attempts','2')
q.metric('MCP tool calls','1')
r.metric('Observed latency','3.01 s')
st.caption('Historical pilot question 01 · December 29, 2026 · 2,367 reported tokens · estimated inference $0.0008267. Synthetic product data; no new AWS request is made by this page.')
st.markdown('<div class="nm-section">04 / Technology stack</div>',unsafe_allow_html=True)
st.header('Built with AWS and open-source agent tooling')
stack=[('Amazon Bedrock','Foundation model inference'),('Amazon Nova 2 Lite','Natural-language understanding and tool selection'),('AgentCore Gateway','Secure managed MCP tool connectivity'),('Strands Agents SDK','Agent execution and model/tool coordination'),('Model Context Protocol','Standardized discovery and invocation'),('AWS Lambda','Read-only business functions'),('AWS IAM / SigV4','Inbound authentication and target permissions'),('Python / Streamlit','Local application and evidence visualization')]
for i in range(0,len(stack),2):
    for col,(name,desc) in zip(st.columns(2),stack[i:i+2]):
        with col:
            with st.container(border=True):
                st.markdown('**'+name+'**');st.caption(desc)
st.markdown('<div class="nm-section">05 / Demonstration</div>',unsafe_allow_html=True)
st.header('Example: one question, four tool invocations')
st.info('Compare the prices and stock availability of products P1001 and P1002.')
st.table([{'Product':'Samsung Galaxy S25 (P1001)','Price':'₹74,999','Stock':25},{'Product':'Apple iPhone 16 (P1002)','Price':'₹69,999','Stock':12}])
st.caption('Historical example from the verified custom question 02, December 29, 2026. Not a new inference request or real retail price.')
st.write('Learning outcomes: dynamic tool discovery, IAM authentication, LLM tool calling, multi-tool execution, grounded responses, latency and token monitoring, and bounded inference.')
st.warning('Learning lab only: synthetic records, no write tools, no real customer data, and independent questions without conversational memory. Estimated cost controls are not AWS spending caps.')
st.markdown('[Official AWS AgentCore Gateway documentation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway.html) · [GitHub — Aamir](https://github.com/aamir490)')
footer()
