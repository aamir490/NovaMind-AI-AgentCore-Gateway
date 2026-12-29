"""Presentation only: no AWS calls or credential access."""
import streamlit as st

STYLE = """
<style>
:root {--nm-green:#34d399;--nm-muted:#9caeaa;}
.block-container {max-width:1200px;padding-top:2.4rem;padding-bottom:2rem;}
[data-testid="stSidebar"] {border-right:1px solid rgba(52,211,153,.15);}
[data-testid="stMetric"] {border:1px solid rgba(52,211,153,.20);border-radius:14px;padding:14px 16px;background:rgba(52,211,153,.035);}
[data-testid="stMetricValue"] {font-size:clamp(1.1rem,2.1vw,1.75rem);}
[data-testid="stChatMessage"] {border:1px solid rgba(148,163,184,.14);border-radius:14px;}
[data-testid="stExpander"] {border-radius:12px;}
.nm-hero {color:#f1faf6;position:relative;overflow:hidden;padding:clamp(24px,4vw,50px);border:1px solid #275c49;border-radius:22px;background:radial-gradient(ellipse at 88% 0%,#174e3d 0%,transparent 58%),linear-gradient(135deg,#101c19,#0e171d);margin-bottom:1.2rem;}
.nm-hero:after {content:'';position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(#52d6ab35 1px,transparent 1px);background-size:24px 24px;mask-image:linear-gradient(90deg,transparent 38%,black);}
.nm-hero>* {position:relative;z-index:1;}
.nm-eyebrow {color:#75e3b4;font-size:.72rem;letter-spacing:.15em;font-weight:800;margin-bottom:12px;}
.nm-hero h1 {font-size:clamp(2.1rem,4vw,3.65rem);line-height:1.1;margin:0 0 12px;color:#f3fff9;letter-spacing:-.045em;}
.nm-hero p {color:#bacdc7;max-width:760px;line-height:1.65;margin:10px 0;}
.nm-tags {display:flex;flex-wrap:wrap;gap:8px;margin-top:20px;}
.nm-tags span {border:1px solid #376c59;border-radius:99px;padding:5px 12px;font-size:.76rem;color:#b0ead1;background:#15392f;}
.nm-section {font-size:.75rem;color:#34d399;text-transform:uppercase;letter-spacing:.13em;font-weight:800;margin-top:1.4rem;}
.nm-footer {border-top:1px solid rgba(52,211,153,.22);padding:24px 0 6px;margin-top:32px;text-align:center;}
.nm-footer strong {font-size:1.13rem;font-weight:850;color:#34d399;}
.nm-footer p {font-size:.8rem;color:inherit;opacity:.7;margin:7px 0;}
.nm-running {border:1px solid #2d785b;border-radius:12px;background:#112d24;padding:15px 18px;margin:12px 0;color:#dcfce7;}
.nm-running small {display:block;color:#a7c9b8;margin-top:7px;}
.nm-track {height:5px;background:#294a3e;border-radius:12px;overflow:hidden;margin:13px 0 4px;}
.nm-sweep {height:100%;width:30%;background:linear-gradient(90deg,transparent,#34d399,#d1fae5,transparent);box-shadow:0 0 12px #34d399;animation:nm-slide 1.25s linear infinite;}
@keyframes nm-slide {from{transform:translateX(-110%)}to{transform:translateX(440%)}}
@media(prefers-reduced-motion:reduce){.nm-sweep{animation:none;width:100%;opacity:.7;}}

.nm-journey {max-width:760px;margin:18px auto;padding:clamp(14px,3vw,24px);border:1px solid #31443c;border-radius:18px;background:#0e1715;color:#e8f3ee;}
.nm-journey-label {font-size:.72rem;letter-spacing:.12em;font-weight:800;color:#6ee7b7;margin-bottom:20px;}
.nm-journey ol {list-style:none;padding:0!important;margin:0!important;}
.nm-journey-step {display:grid;grid-template-columns:44px minmax(0,1fr);column-gap:14px;align-items:start;position:relative;padding:0 0 34px;margin:0!important;}
.nm-journey-step:not(:last-child):after {content:'↓';position:absolute;left:0;width:44px;text-align:center;bottom:8px;color:#9cafa5;font-size:1.05rem;}
.nm-journey-step:last-child {padding-bottom:4px;}
.nm-journey-icon {display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:12px;background:#222c2d;color:#b9c7ca;font-size:1.2rem;}
.nm-journey-model .nm-journey-icon {background:#2e2146;color:#c4b5fd;}
.nm-journey-agent .nm-journey-icon {background:#172d48;color:#93c5fd;}
.nm-journey-aws .nm-journey-icon {background:#3a2b18;color:#fbbf24;}
.nm-journey-done .nm-journey-icon {background:#123e30;color:#6ee7b7;font-weight:800;}
.nm-journey-copy strong {display:block;color:#f3faf6;font-size:1.05rem;line-height:1.4;}
.nm-journey-copy p {margin:5px 0 0!important;color:#bdcdc5;font-size:.93rem;line-height:1.55;overflow-wrap:anywhere;}
.nm-journey-note {border-top:1px solid #31443c;margin-top:17px;padding-top:13px;color:#a5b7ad;font-size:.78rem;line-height:1.5;}
@media(max-width:480px){.nm-journey-step{grid-template-columns:36px minmax(0,1fr);gap:10px;}.nm-journey-icon,.nm-journey-step:not(:last-child):after{width:36px;}.nm-journey-icon{height:36px;}}
</style>
"""

def apply_style():
    st.markdown(STYLE, unsafe_allow_html=True)


def hero(title, description, eyebrow='AWS AGENTIC AI LEARNING LAB', tags=()):
    # Only pass developer-authored static strings, never model or user text.
    pills = ''.join(f'<span>{t}</span>' for t in tags)
    st.markdown(f'<section class="nm-hero"><div class="nm-eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p><div class="nm-tags">{pills}</div></section>', unsafe_allow_html=True)


def footer():
    st.markdown('<div class="nm-footer"><strong>Built by Aamir</strong><p>NovaMind AI · AWS Agentic AI Engineering · Learning project · 2026</p></div>', unsafe_allow_html=True)


def sidebar_brand():
    st.sidebar.markdown('### NovaMind AI\n**Built by Aamir**')


def show_working(slot, message='Agent working'):
    # Static markup; indeterminate indicator, not a percentage or per-hop trace.
    slot.markdown(f'<div class="nm-running" role="status"><b>● {message}</b><div class="nm-track"><div class="nm-sweep"></div></div><small>Live request in progress · elapsed time and tool events are shown after completion.</small></div>', unsafe_allow_html=True)
