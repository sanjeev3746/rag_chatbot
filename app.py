"""
DocMind AI — Streamlit UI (Light Theme, Bold & Animated)
Run: streamlit run app.py
"""

import streamlit as st
import os
import tempfile
from pathlib import Path

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DocMind AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Master CSS ────────────────────────────────────────────────────────────────
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,300;0,700;0,900;1,700&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

:root {
    --cream:       #fdf8f2;
    --white:       #ffffff;
    --ink:         #1a1523;
    --ink-soft:    #4a3f5c;
    --ink-dim:     #9389a8;
    --indigo:      #4f39f6;
    --indigo-lt:   #ede9fe;
    --indigo-mid:  #7c68f8;
    --coral:       #ff5c5c;
    --amber:       #f59e0b;
    --mint:        #10b981;
    --border:      #e8e0f0;
    --shadow-sm:   0 2px 8px rgba(79,57,246,0.08);
    --shadow-md:   0 8px 32px rgba(79,57,246,0.14);
}

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"],
.main .block-container {
    background: var(--cream) !important;
    font-family: 'DM Sans', sans-serif !important;
    color: var(--ink) !important;
    padding-top: 0 !important;
}

[data-testid="stSidebar"] {
    background: var(--white) !important;
    border-right: 2px solid var(--border) !important;
    box-shadow: 4px 0 24px rgba(79,57,246,0.06) !important;
}
[data-testid="stSidebar"] * { color: var(--ink) !important; }

[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background-image:
        radial-gradient(circle at 15% 20%, rgba(79,57,246,0.07) 0%, transparent 40%),
        radial-gradient(circle at 85% 10%, rgba(255,92,92,0.07) 0%, transparent 35%),
        radial-gradient(circle at 50% 90%, rgba(16,185,129,0.05) 0%, transparent 40%);
    animation: bgS 10s ease-in-out infinite alternate;
}
@keyframes bgS { from{opacity:.5;transform:scale(1)} to{opacity:1;transform:scale(1.04)} }

/* HERO */
.hero { padding: 2.5rem 0 1rem; text-align: center; position: relative; }
.hero-eyebrow {
    display: inline-flex; align-items: center; gap: 8px;
    background: var(--indigo-lt); color: var(--indigo);
    font-size: 0.7rem; font-weight: 600;
    letter-spacing: 0.18em; text-transform: uppercase;
    padding: 6px 18px; border-radius: 40px;
    border: 1.5px solid rgba(79,57,246,0.2);
    margin-bottom: 1rem;
    animation: popIn .5s cubic-bezier(.34,1.56,.64,1);
}
@keyframes popIn { from{opacity:0;transform:scale(.7) translateY(10px)} to{opacity:1;transform:scale(1) translateY(0)} }

.hero-title {
    font-family: 'Fraunces', serif;
    font-weight: 900;
    font-size: clamp(2.6rem, 5.5vw, 4.2rem);
    color: var(--ink);
    line-height: 1.08;
    letter-spacing: -0.03em;
    margin: 0;
    animation: slideUp .6s cubic-bezier(.22,1,.36,1) .1s both;
}
@keyframes slideUp { from{opacity:0;transform:translateY(30px)} to{opacity:1;transform:translateY(0)} }

.hero-title .accent {
    background: linear-gradient(135deg, var(--indigo), var(--coral));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; background-size: 200%;
    animation: gShift 4s ease-in-out infinite alternate;
}
@keyframes gShift { from{background-position:0%} to{background-position:100%} }

.hero-sub {
    font-size: 1rem; color: var(--ink-soft); font-weight: 300;
    margin-top: .6rem; letter-spacing: .01em;
    animation: slideUp .6s cubic-bezier(.22,1,.36,1) .25s both;
}

/* PILLS */
.pill-row { display:flex; gap:10px; justify-content:center; flex-wrap:wrap; margin:1rem 0; animation:slideUp .6s ease-out .35s both; }
.pill {
    display:inline-flex; align-items:center; gap:6px;
    padding:7px 18px; border-radius:40px;
    font-size:.78rem; font-weight:600; letter-spacing:.04em;
    transition:transform .2s,box-shadow .2s; cursor:default;
}
.pill:hover { transform:translateY(-2px); box-shadow:var(--shadow-md); }
.pill-good { background:#ecfdf5; color:#065f46; border:1.5px solid #6ee7b7; }
.pill-warn { background:#fffbeb; color:#92400e; border:1.5px solid #fcd34d; }
.pill-info { background:var(--indigo-lt); color:var(--indigo); border:1.5px solid rgba(79,57,246,.25); }

/* CHAT SHELL */
.chat-shell {
    background: var(--white);
    border: 2px solid var(--border);
    border-radius: 24px;
    box-shadow: var(--shadow-md);
    overflow: hidden;
}
.chat-topbar {
    background: linear-gradient(135deg, var(--indigo) 0%, #7c68f8 100%);
    padding: 14px 22px;
    display: flex; align-items: center; gap: 10px;
}
.ctl { width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.4); }
.chat-topbar-title {
    font-family:'Fraunces',serif; font-size:1rem; font-weight:700;
    color:white; letter-spacing:.01em;
}
.chat-body {
    padding: 1.5rem;
    max-height: 460px; overflow-y: auto;
    scrollbar-width: thin; scrollbar-color: var(--border) transparent;
}
.chat-body::-webkit-scrollbar { width:5px; }
.chat-body::-webkit-scrollbar-thumb { background:var(--border); border-radius:4px; }

/* BUBBLES */
.msg-row { display:flex;gap:12px;margin-bottom:1.2rem; animation:msgP .35s cubic-bezier(.34,1.2,.64,1); }
@keyframes msgP { from{opacity:0;transform:scale(.92) translateY(12px)} to{opacity:1;transform:scale(1) translateY(0)} }
.msg-row.user { flex-direction:row-reverse; }

.ava {
    width:38px;height:38px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    font-size:1.1rem;flex-shrink:0;box-shadow:var(--shadow-sm);
}
.ava-user { background:linear-gradient(135deg,var(--indigo),#7c68f8); }
.ava-ai   { background:linear-gradient(135deg,#ff5c5c,var(--amber)); }

.bubble { max-width:72%;padding:13px 18px;border-radius:20px;font-size:.92rem;line-height:1.65; }
.bubble-user {
    background:linear-gradient(135deg,var(--indigo),var(--indigo-mid));
    color:white!important;
    border-bottom-right-radius:5px;
    box-shadow:0 4px 16px rgba(79,57,246,.3);
}
.bubble-ai {
    background:var(--cream); color:var(--ink)!important;
    border:1.5px solid var(--border);
    border-bottom-left-radius:5px;
    box-shadow:var(--shadow-sm);
}

/* TYPING */
.typing-bubble {
    display:inline-flex;gap:6px;align-items:center;
    padding:14px 20px; background:var(--cream);
    border:1.5px solid var(--border);border-radius:20px;border-bottom-left-radius:5px;
}
.td {
    width:9px;height:9px;border-radius:50%;
    animation:tdB 1.3s ease-in-out infinite;
}
.td1{background:var(--indigo);}
.td2{background:var(--coral);animation-delay:.18s;}
.td3{background:var(--amber);animation-delay:.36s;}
@keyframes tdB {0%,80%,100%{transform:translateY(0)}40%{transform:translateY(-10px)}}

/* WELCOME */
.welcome {
    text-align:center; padding:3rem 2rem;
    background:linear-gradient(135deg,var(--indigo-lt) 0%,#fff5f5 100%);
    border-radius:24px; border:2px dashed rgba(79,57,246,.2);
    position:relative;overflow:hidden;
}
.welcome::before {
    content:'';position:absolute;inset:0;
    background:radial-gradient(ellipse at 30% 50%,rgba(79,57,246,.05),transparent),
               radial-gradient(ellipse at 70% 50%,rgba(255,92,92,.05),transparent);
}
.welcome-emoji { font-size:3.5rem; display:block; animation:wob 3s ease-in-out infinite; }
@keyframes wob {0%,100%{transform:rotate(-5deg) scale(1)}50%{transform:rotate(5deg) scale(1.1)}}
.welcome-title { font-family:'Fraunces',serif;font-size:1.7rem;font-weight:900;color:var(--ink);margin:.75rem 0 .4rem; }
.welcome-text  { font-size:.95rem;color:var(--ink-soft);max-width:380px;margin:0 auto;line-height:1.6; }

/* STEPS */
.steps { display:flex;gap:1rem;justify-content:center;margin:1.5rem 0 .5rem;flex-wrap:wrap; }
.step {
    display:flex;flex-direction:column;align-items:center;gap:6px;
    flex:1;min-width:80px;padding:12px 8px;
    background:white;border-radius:14px;
    border:1.5px solid var(--border);box-shadow:var(--shadow-sm);
    transition:transform .25s,box-shadow .25s;animation:fadeU .5s ease-out both;
}
.step:nth-child(1){animation-delay:.1s}.step:nth-child(2){animation-delay:.2s}
.step:nth-child(3){animation-delay:.3s}.step:nth-child(4){animation-delay:.4s}
.step:hover{transform:translateY(-4px);box-shadow:var(--shadow-md);}
@keyframes fadeU{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
.sc {
    width:34px;height:34px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    font-size:.8rem;font-weight:700;color:white;
}
.sc1{background:linear-gradient(135deg,var(--indigo),#7c68f8);}
.sc2{background:linear-gradient(135deg,var(--coral),#ff8c5c);}
.sc3{background:linear-gradient(135deg,var(--amber),#f97316);}
.sc4{background:linear-gradient(135deg,var(--mint),#06b6d4);}
.step-label{font-size:.73rem;color:var(--ink-soft);font-weight:500;text-align:center;}

/* SOURCE CARD */
.src-card {
    background:var(--cream); border:1.5px solid var(--border);
    border-left:4px solid var(--indigo); border-radius:12px;
    padding:12px 16px; margin-bottom:10px;
    font-size:.82rem;color:var(--ink-soft);line-height:1.55;
    animation:fadeU .3s ease-out;
    transition:border-left-color .2s;
}
.src-card:hover{border-left-color:var(--coral);}
.src-meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;}
.src-name{font-weight:600;color:var(--indigo);font-size:.78rem;}
.src-score{
    font-family:'DM Mono',monospace;
    background:var(--indigo-lt);color:var(--indigo);
    padding:2px 8px;border-radius:8px;font-size:.72rem;font-weight:500;
}

/* SIDEBAR */
.sb-logo{text-align:center;padding:1.2rem 0 .5rem;border-bottom:2px solid var(--border);margin-bottom:1rem;}
.sb-logo-icon{font-size:2.2rem;animation:wob 4s ease-in-out infinite;}
.sb-logo-title{
    font-family:'Fraunces',serif;font-size:1.4rem;font-weight:900;
    background:linear-gradient(135deg,var(--indigo),var(--coral));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
}
.sb-logo-sub{font-size:.65rem;color:var(--ink-dim);text-transform:uppercase;letter-spacing:.14em;font-weight:600;}
.sb-sect{font-size:.68rem;text-transform:uppercase;letter-spacing:.14em;font-weight:700;color:var(--ink-dim);margin:1.2rem 0 .5rem;}

.doc-card {
    display:flex;align-items:center;gap:10px;
    padding:10px 14px;background:var(--cream);
    border:1.5px solid var(--border);border-radius:12px;
    margin-bottom:8px;font-size:.82rem;font-weight:500;color:var(--ink-soft);
    animation:fadeU .3s ease-out;transition:border-color .2s,transform .2s;
}
.doc-card:hover{border-color:var(--indigo);transform:translateX(4px);}
.doc-icon{font-size:1.3rem;}

.stat-row{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:.5rem;}
.stat-box{background:var(--cream);border:1.5px solid var(--border);border-radius:12px;padding:12px;text-align:center;}
.stat-n{
    font-family:'Fraunces',serif;font-size:1.6rem;font-weight:900;
    background:linear-gradient(135deg,var(--indigo),var(--coral));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
}
.stat-l{font-size:.68rem;color:var(--ink-dim);text-transform:uppercase;letter-spacing:.08em;font-weight:600;margin-top:2px;}

/* INPUTS */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: var(--white) !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--ink) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: .95rem !important;
    transition: border-color .2s, box-shadow .2s !important;
    box-shadow: var(--shadow-sm) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--indigo) !important;
    box-shadow: 0 0 0 4px rgba(79,57,246,.12) !important;
}
label, .stTextInput label, .stTextArea label {
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    color: var(--ink-soft) !important;
    font-size: .82rem !important;
    text-transform: uppercase !important;
    letter-spacing: .08em !important;
}

/* BUTTONS */
.stButton > button {
    background: linear-gradient(135deg, var(--indigo), #7c68f8) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: .9rem !important;
    box-shadow: 0 4px 18px rgba(79,57,246,.3) !important;
    transition: all .22s cubic-bezier(.34,1.2,.64,1) !important;
}
.stButton > button:hover {
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 8px 30px rgba(79,57,246,.4) !important;
}
.stButton > button:active { transform: translateY(-1px) scale(.99) !important; }

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: var(--white) !important;
    border: 2px dashed rgba(79,57,246,.3) !important;
    border-radius: 14px !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--indigo) !important;
    background: var(--indigo-lt) !important;
}

.stExpander {
    background: var(--white) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    box-shadow: var(--shadow-sm) !important;
}

[data-testid="stForm"] { border:none!important;padding:0!important;background:transparent!important; }
hr { border-color: var(--border) !important; }
p, li { color: var(--ink) !important; }
h1,h2,h3 { font-family:'Fraunces',serif!important;color:var(--ink)!important; }
</style>
""", unsafe_allow_html=True)


# ─── Session State ────────────────────────────────────────────────────────────
for k, v in {"chatbot":None,"messages":[],"api_key_set":False,"saved_api_key":"","total_queries":0}.items():
    if k not in st.session_state: st.session_state[k] = v


# ─── Helpers ──────────────────────────────────────────────────────────────────
def ficon(n):
    return {"pdf":"📄","docx":"📝","doc":"📝","txt":"📃","md":"📋"}.get(Path(n).suffix.lower().lstrip("."), "📁")

def render_msg(role, content, sources=None):
    if role == "user":
        st.markdown(f'<div class="msg-row user"><div class="ava ava-user">👤</div><div class="bubble bubble-user">{content}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="msg-row"><div class="ava ava-ai">🔍</div><div class="bubble bubble-ai">{content}</div></div>', unsafe_allow_html=True)
        if sources:
            with st.expander(f"📚 {len(sources)} source chunk(s) used", expanded=False):
                for i, s in enumerate(sources, 1):
                    bar = "■"*int(s['score']*10)+"□"*(10-int(s['score']*10))
                    st.markdown(f'<div class="src-card"><div class="src-meta"><span class="src-name">📄 {s["source"]} · Chunk {i}</span><span class="src-score">{bar} {s["score"]:.3f}</span></div>{s["chunk"][:320]}{"…" if len(s["chunk"])>320 else ""}</div>', unsafe_allow_html=True)


# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sb-logo"><div class="sb-logo-icon">🔍</div><div class="sb-logo-title">DocMind AI</div><div class="sb-logo-sub">RAG · FAISS · Llama 3.1</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-sect">🔑 Groq API Key</div>', unsafe_allow_html=True)
    api_key = st.text_input("key", type="password", placeholder="gsk_...", label_visibility="collapsed")
    if api_key and api_key != st.session_state.saved_api_key:
        try:
            from rag_engine import RAGChatbot
            st.session_state.chatbot = RAGChatbot(api_key=api_key)
            st.session_state.api_key_set = True
            st.session_state.saved_api_key = api_key
            st.success("✅ Connected!")
        except Exception as e:
            st.error(f"Error: {e}")

    st.divider()
    st.markdown('<div class="sb-sect">📁 Upload Documents</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("files", type=["pdf","docx","txt","md"], accept_multiple_files=True, label_visibility="collapsed")
    if uploaded:
        if not st.session_state.chatbot:
            st.warning("⚠️ Enter API key first")
        else:
            if st.button("⚡ Index Documents", use_container_width=True):
                with st.spinner("🔄 Processing & embedding…"):
                    for uf in uploaded:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uf.name).suffix) as tmp:
                            tmp.write(uf.read()); tp = tmp.name
                        ok, msg = st.session_state.chatbot.load_document(tp)
                        os.unlink(tp)
                        (st.success if ok else st.error)(msg)

    st.divider()
    cb = st.session_state.chatbot
    if cb and cb.loaded_docs:
        st.markdown('<div class="sb-sect">📚 Indexed Documents</div>', unsafe_allow_html=True)
        for d in cb.loaded_docs:
            st.markdown(f'<div class="doc-card"><span class="doc-icon">{ficon(d)}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{d}</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="stat-row"><div class="stat-box"><div class="stat-n">{cb.faiss_index.num_chunks}</div><div class="stat-l">Chunks</div></div><div class="stat-box"><div class="stat-n">{len(cb.loaded_docs)}</div><div class="stat-l">Docs</div></div></div>', unsafe_allow_html=True)
        st.divider()

    st.markdown('<div class="sb-sect">⚙️ Controls</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.messages = []
            if cb: cb.clear_history()
            st.rerun()
    with c2:
        if st.button("♻️ Reset", use_container_width=True):
            st.session_state.messages = []; st.session_state.total_queries = 0
            if cb: cb.clear_all()
            st.rerun()


# ─── MAIN ─────────────────────────────────────────────────────────────────────
cb = st.session_state.chatbot

st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">🧠 AI-Powered Document Intelligence</div>
    <h1 class="hero-title">Ask anything about<br>your <span class="accent">documents.</span></h1>
    <p class="hero-sub">Upload · Index · Converse — powered by FAISS + Llama 3.1 8B via Groq</p>
</div>""", unsafe_allow_html=True)

ap = '<span class="pill pill-good">✅ API Connected</span>' if st.session_state.api_key_set else '<span class="pill pill-warn">⚠️ No API Key</span>'
dp = f'<span class="pill pill-good">📚 {cb.faiss_index.num_chunks} Chunks Ready</span>' if (cb and cb.is_ready) else '<span class="pill pill-warn">📁 No Documents</span>'
qp = f'<span class="pill pill-info">💬 {st.session_state.total_queries} Queries</span>'
st.markdown(f'<div class="pill-row">{ap}{dp}{qp}</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# Chat or Welcome
if not st.session_state.messages:
    st.markdown("""
    <div class="welcome">
        <span class="welcome-emoji">🔍</span>
        <div class="welcome-title">Ready to explore your documents?</div>
        <p class="welcome-text">Upload PDFs, Word docs or text files in the sidebar, then ask anything. DocMind finds the most relevant passages and gives you precise, grounded answers.</p>
        <div class="steps">
            <div class="step"><div class="sc sc1">1</div><div class="step-label">Enter Groq API Key</div></div>
            <div class="step"><div class="sc sc2">2</div><div class="step-label">Upload Documents</div></div>
            <div class="step"><div class="sc sc3">3</div><div class="step-label">Click Index ⚡</div></div>
            <div class="step"><div class="sc sc4">4</div><div class="step-label">Ask Anything!</div></div>
        </div>
    </div>""", unsafe_allow_html=True)
else:
    st.markdown('<div class="chat-shell"><div class="chat-topbar"><div class="ctl"></div><div class="ctl"></div><div class="ctl"></div><div class="chat-topbar-title">💬 Conversation</div></div><div class="chat-body" id="cbody">', unsafe_allow_html=True)
    for m in st.session_state.messages:
        render_msg(m["role"], m["content"], m.get("sources"))
    st.markdown("</div></div>", unsafe_allow_html=True)
    st.markdown('<script>var e=document.getElementById("cbody");if(e)e.scrollTop=e.scrollHeight;</script>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Suggestions
if cb and cb.is_ready and not st.session_state.messages:
    sugs = ["Summarize the main topics", "What are the key findings?", "List important conclusions", "Explain the methodology"]
    cols = st.columns(4)
    for i, s in enumerate(sugs):
        with cols[i]:
            if st.button(s, key=f"sg{i}", use_container_width=True):
                st.session_state._pq = s; st.rerun()

# Query form
with st.form("qf", clear_on_submit=True):
    qc, bc = st.columns([6,1])
    with qc:
        query = st.text_input("q", label_visibility="collapsed", placeholder="✨ Ask a question about your documents…")
    with bc:
        go = st.form_submit_button("Ask →", use_container_width=True)

if hasattr(st.session_state, "_pq"):
    query = st.session_state._pq; go = True; del st.session_state._pq

if go and query.strip():
    if not st.session_state.api_key_set:
        st.warning("⚠️ Enter your Groq API key in the sidebar first.")
    elif not (cb and cb.is_ready):
        st.warning("⚠️ Upload and index at least one document first.")
    else:
        st.session_state.messages.append({"role":"user","content":query})
        st.session_state.total_queries += 1
        with st.spinner("🔍 Searching & generating answer…"):
            try:
                answer, sources = cb.chat(query)
                st.session_state.messages.append({"role":"ai","content":answer,"sources":sources})
            except Exception as e:
                st.session_state.messages.append({"role":"ai","content":f"⚠️ Error: {e}","sources":[]})
        st.rerun()