import streamlit as st
import os
import time
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Debrief AI · AI Meeting Assistant",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Base & background ── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
    background: #09090b;
    color: #e4e4e7;
}
[data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse 80% 50% at 50% -20%, rgba(139,92,246,0.15), transparent),
                radial-gradient(ellipse 60% 40% at 80% 80%, rgba(6,182,212,0.08), transparent),
                #09090b;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: #111113; }

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

/* ── Hero header ── */
.hero {
    text-align: center;
    padding: 3rem 0 2.5rem;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(139,92,246,0.12);
    border: 1px solid rgba(139,92,246,0.3);
    border-radius: 100px;
    padding: 4px 14px;
    font-size: 12px;
    font-weight: 500;
    color: #a78bfa;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}
.hero h1 {
    font-size: 3.2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #ffffff 0%, #a78bfa 50%, #22d3ee 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.15;
    margin: 0 0 0.8rem;
    letter-spacing: -0.02em;
}
.hero p {
    font-size: 1.1rem;
    color: #71717a;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.6;
    font-weight: 400;
}

/* ── Divider ── */
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(139,92,246,0.3), transparent);
    margin: 2rem 0;
}

/* ── Cards ── */
.card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.card:hover { border-color: rgba(139,92,246,0.3); }

.card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 1rem;
}
.card-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
}
.icon-purple { background: rgba(139,92,246,0.15); }
.icon-cyan   { background: rgba(6,182,212,0.15); }
.icon-green  { background: rgba(34,197,94,0.15); }
.icon-orange { background: rgba(249,115,22,0.15); }
.icon-pink   { background: rgba(236,72,153,0.15); }

.card-title {
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #a1a1aa;
}

/* ── Stat pills ── */
.stat-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 1.2rem;
}
.stat-pill {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 100px;
    padding: 3px 12px;
    font-size: 12px;
    color: #a1a1aa;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Transcript box ── */
.transcript-box {
    background: #0d0d0f;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    line-height: 1.8;
    color: #a1a1aa;
    max-height: 320px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
}
.transcript-box::-webkit-scrollbar { width: 4px; }
.transcript-box::-webkit-scrollbar-track { background: transparent; }
.transcript-box::-webkit-scrollbar-thumb { background: rgba(139,92,246,0.4); border-radius: 4px; }

/* ── Chat messages ── */
.chat-msg-user {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 12px;
}
.chat-msg-ai {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 12px;
}
.bubble-user {
    background: linear-gradient(135deg, #7c3aed, #6d28d9);
    border-radius: 18px 18px 4px 18px;
    padding: 10px 16px;
    max-width: 75%;
    font-size: 0.9rem;
    line-height: 1.5;
    color: #fff;
    box-shadow: 0 4px 20px rgba(124,58,237,0.3);
}
.bubble-ai {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px 18px 18px 4px;
    padding: 10px 16px;
    max-width: 75%;
    font-size: 0.9rem;
    line-height: 1.5;
    color: #e4e4e7;
}
.avatar {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    margin-top: 2px;
    flex-shrink: 0;
}
.avatar-user { background: linear-gradient(135deg,#7c3aed,#6d28d9); margin-left: 8px; }
.avatar-ai   { background: rgba(6,182,212,0.2); margin-right: 8px; }

/* ── Input & button overrides ── */
[data-testid="stTextInput"] > div > div > input,
[data-testid="stTextArea"] > div > div > textarea {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e4e4e7 !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stTextInput"] > div > div > input:focus,
[data-testid="stTextArea"] > div > div > textarea:focus {
    border-color: rgba(139,92,246,0.5) !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,0.1) !important;
}
[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e4e4e7 !important;
}
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.02) !important;
    border: 1px dashed rgba(139,92,246,0.35) !important;
    border-radius: 12px !important;
}
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #6d28d9) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.55rem 1.4rem !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 15px rgba(124,58,237,0.25) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 25px rgba(124,58,237,0.4) !important;
}
[data-testid="stTabs"] [role="tablist"] {
    gap: 0;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 4px;
}
[data-testid="stTabs"] button[role="tab"] {
    border-radius: 9px !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    color: #71717a !important;
    padding: 6px 18px !important;
    transition: all 0.2s !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: rgba(139,92,246,0.2) !important;
    color: #a78bfa !important;
}
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 12px !important;
}

/* ── Progress / spinner ── */
.stSpinner > div { border-top-color: #7c3aed !important; }
[data-testid="stProgress"] > div > div { background: linear-gradient(90deg,#7c3aed,#22d3ee) !important; }

/* ── Action items / decisions list ── */
.item-list { list-style: none; padding: 0; margin: 0; }
.item-list li {
    display: flex;
    gap: 10px;
    padding: 10px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    font-size: 0.9rem;
    line-height: 1.5;
    color: #d4d4d8;
    align-items: flex-start;
}
.item-list li:last-child { border-bottom: none; }
.item-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    margin-top: 7px;
    flex-shrink: 0;
}
.dot-purple { background: #a78bfa; }
.dot-cyan   { background: #22d3ee; }
.dot-green  { background: #4ade80; }

/* ── Title display ── */
.meeting-title {
    font-size: 1.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #ffffff, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 0.4rem;
    line-height: 1.3;
}

/* ── Success banner ── */
.success-banner {
    background: rgba(34,197,94,0.08);
    border: 1px solid rgba(34,197,94,0.2);
    border-radius: 10px;
    padding: 10px 16px;
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.88rem;
    color: #4ade80;
    margin-bottom: 1.5rem;
}

/* ── Section label ── */
.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #52525b;
    margin-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
for key in ["result", "chat_history", "processing", "rag_chain"]:
    if key not in st.session_state:
        st.session_state[key] = None if key != "chat_history" else []


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">🎙️ &nbsp; AI Powered</div>
    <h1>Debrief AI</h1>
    <p>Drop a YouTube link or upload audio. Get transcription, summaries, action items and a smart chat assistant — instantly.</p>
</div>
""", unsafe_allow_html=True)


# ── Input panel ───────────────────────────────────────────────────────────────
with st.container():
    col_input, col_settings = st.columns([2, 1], gap="large")

    with col_input:
        st.markdown('<div class="section-label">Source</div>', unsafe_allow_html=True)
        source_tab = st.tabs(["🔗  YouTube URL", "📁  Upload File"])

        with source_tab[0]:
            yt_url = st.text_input(
                label="url",
                label_visibility="collapsed",
                placeholder="https://www.youtube.com/watch?v=...",
                key="yt_url_input",
            )

        with source_tab[1]:
            uploaded_file = st.file_uploader(
                label="upload",
                label_visibility="collapsed",
                type=["mp3", "wav", "m4a", "mp4", "ogg", "flac", "webm"],
                key="file_uploader",
            )

    with col_settings:
        st.markdown('<div class="section-label">Language</div>', unsafe_allow_html=True)
        language = st.selectbox(
            label="language",
            label_visibility="collapsed",
            options=["english", "hindi", "french", "spanish", "german", "portuguese", "japanese", "chinese"],
            index=0,
            key="language_select",
        )

        translate_to_en = st.checkbox(
            "Translate to English",
            value=False,
            help="Uses Whisper's translation mode for non-Hindi languages",
            key="translate_check",
        )

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── Run button ────────────────────────────────────────────────────────────────
run_col, _ = st.columns([1, 3])
with run_col:
    run_btn = st.button("⚡  Analyze Meeting", use_container_width=True, key="run_btn")


# ── Pipeline ──────────────────────────────────────────────────────────────────
if run_btn:
    # Validate input
    source_path = None
    if yt_url and yt_url.strip():
        source_path = yt_url.strip()
    elif uploaded_file is not None:
        source_path = uploaded_file  # handled below
    else:
        st.error("⚠️  Please paste a YouTube URL or upload an audio file.")
        st.stop()

    st.session_state.chat_history = []
    st.session_state.result = None

    steps = [
        ("📥", "Fetching audio..."),
        ("✂️", "Chunking audio..."),
        ("🗣️", "Transcribing..."),
        ("🧠", "Summarising..."),
        ("📋", "Extracting action items & decisions..."),
        ("🔍", "Building RAG index..."),
    ]

    progress_bar = st.progress(0, text="Starting pipeline…")
    status_area  = st.empty()

    try:
        from utils.audio_processor import process_input, save_uploaded_file
        from core.transcriber import transcribe_all
        from core.summarise import summarize, generate_title
        from core.extractor import extract_action_items, extract_decisions, extract_questions
        from core.rag_engine import build_rag_chain

        # Step 1 – fetch
        status_area.markdown(f"**{steps[0][0]} {steps[0][1]}**")
        if isinstance(source_path, str):
            chunks = process_input(source_path)
        else:
            saved = save_uploaded_file(source_path)
            chunks = process_input(saved)
        progress_bar.progress(15, text="Audio ready…")

        # Step 2 – transcribe
        status_area.markdown(f"**{steps[2][0]} {steps[2][1]}**")
        transcript = transcribe_all(
            chunks,
            language=language,
            translate=translate_to_en and language.lower() not in {"hindi", "hi"},
        )
        progress_bar.progress(40, text="Transcription done…")

        # Step 3 – title
        status_area.markdown("**🏷️ Generating title…**")
        title = generate_title(transcript)
        progress_bar.progress(52, text="Title generated…")

        # Step 4 – summarise
        status_area.markdown(f"**{steps[3][0]} {steps[3][1]}**")
        summary = summarize(transcript)
        progress_bar.progress(65, text="Summary ready…")

        # Step 5 – extract
        status_area.markdown(f"**{steps[4][0]} {steps[4][1]}**")
        action_items = extract_action_items(transcript)
        decisions    = extract_decisions(transcript)
        questions    = extract_questions(transcript)
        progress_bar.progress(82, text="Extraction done…")

        # Step 6 – RAG
        status_area.markdown(f"**{steps[5][0]} {steps[5][1]}**")
        rag_chain = build_rag_chain(transcript)
        progress_bar.progress(100, text="All done!")
        time.sleep(0.4)

        st.session_state.result = {
            "title":        title,
            "transcript":   transcript,
            "summary":      summary,
            "action_items": action_items,
            "decisions":    decisions,
            "questions":    questions,
        }
        st.session_state.rag_chain = rag_chain

        progress_bar.empty()
        status_area.empty()

    except Exception as e:
        progress_bar.empty()
        status_area.empty()
        st.error(f"❌ Pipeline error: {e}")
        st.stop()


# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    st.markdown(f"""
    <div class="success-banner">
        ✅ &nbsp; Analysis complete
    </div>
    <div class="meeting-title">{r['title']}</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab_summary, tab_transcript, tab_actions, tab_chat = st.tabs([
        "📝  Summary",
        "📄  Transcript",
        "✅  Actions & Decisions",
        "💬  Chat",
    ])

    # ── Summary tab ───────────────────────────────────────────────────────────
    with tab_summary:
        col_s1, col_s2 = st.columns([3, 2], gap="large")

        with col_s1:
            st.markdown("""
            <div class="card">
                <div class="card-header">
                    <div class="card-icon icon-purple">📝</div>
                    <span class="card-title">Meeting Summary</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(r["summary"])
            st.markdown("</div>", unsafe_allow_html=True)

        with col_s2:
            word_count  = len(r["transcript"].split())
            chunk_count = len(r["transcript"]) // 500 + 1

            st.markdown(f"""
            <div class="card">
                <div class="card-header">
                    <div class="card-icon icon-cyan">📊</div>
                    <span class="card-title">Stats</span>
                </div>
                <div class="stat-row">
                    <span class="stat-pill">~{word_count:,} words</span>
                    <span class="stat-pill">{chunk_count} segments</span>
                    <span class="stat-pill">{language}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="card">
                <div class="card-header">
                    <div class="card-icon icon-green">❓</div>
                    <span class="card-title">Questions Raised</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(r["questions"])
            st.markdown("</div>", unsafe_allow_html=True)

    # ── Transcript tab ────────────────────────────────────────────────────────
    with tab_transcript:
        st.markdown("""
        <div class="card">
            <div class="card-header">
                <div class="card-icon icon-purple">📄</div>
                <span class="card-title">Full Transcript</span>
            </div>
        """, unsafe_allow_html=True)
        st.markdown(f'<div class="transcript-box">{r["transcript"]}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        dl_col1, dl_col2, _ = st.columns([1, 1, 4])
        with dl_col1:
            st.download_button(
                "⬇️  Download TXT",
                data=r["transcript"],
                file_name="transcript.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with dl_col2:
            full_report = f"""DEBRIEF AI REPORT
{'='*60}

TITLE:
{r['title']}

SUMMARY:
{r['summary']}

ACTION ITEMS:
{r['action_items']}

DECISIONS:
{r['decisions']}

QUESTIONS:
{r['questions']}

FULL TRANSCRIPT:
{r['transcript']}
"""
            st.download_button(
                "⬇️  Full Report TXT",
                data=full_report,
                file_name="meeting_report.txt",
                mime="text/plain",
                use_container_width=True,
            )

    # ── Actions & Decisions tab ───────────────────────────────────────────────
    with tab_actions:
        col_a, col_d = st.columns(2, gap="large")

        with col_a:
            st.markdown("""
            <div class="card">
                <div class="card-header">
                    <div class="card-icon icon-green">✅</div>
                    <span class="card-title">Action Items</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(r["action_items"])
            st.markdown("</div>", unsafe_allow_html=True)

        with col_d:
            st.markdown("""
            <div class="card">
                <div class="card-header">
                    <div class="card-icon icon-orange">⚖️</div>
                    <span class="card-title">Decisions Made</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(r["decisions"])
            st.markdown("</div>", unsafe_allow_html=True)

    # ── Chat tab ──────────────────────────────────────────────────────────────
    with tab_chat:
        st.markdown("""
        <div class="card">
            <div class="card-header">
                <div class="card-icon icon-cyan">💬</div>
                <span class="card-title">Chat with your transcript</span>
            </div>
        """, unsafe_allow_html=True)

        # Render history
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-msg-user">
                        <div class="bubble-user">{msg['content']}</div>
                        <div class="avatar avatar-user">🧑</div>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-msg-ai">
                        <div class="avatar avatar-ai">🤖</div>
                        <div class="bubble-ai">{msg['content']}</div>
                    </div>""", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # Input row
        chat_col, send_col = st.columns([5, 1], gap="small")
        with chat_col:
            user_q = st.text_input(
                label="chat_input",
                label_visibility="collapsed",
                placeholder="Ask anything about the meeting…",
                key="chat_input",
            )
        with send_col:
            send_btn = st.button("Send →", use_container_width=True, key="send_btn")

        if send_btn and user_q.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_q})
            with st.spinner("Thinking…"):
                try:
                    answer = st.session_state.rag_chain.invoke(user_q)
                except Exception as e:
                    answer = f"Error: {e}"
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

        if not st.session_state.chat_history:
            st.markdown("""
            <div style="text-align:center; padding: 2rem 0; color:#3f3f46;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">💬</div>
                <div style="font-size:0.88rem;">Ask a question to start the conversation</div>
            </div>
            """, unsafe_allow_html=True)

# ── Empty state ───────────────────────────────────────────────────────────────
else:
    st.markdown("""
    <div style="text-align:center; padding: 4rem 0; color:#27272a;">
        <div style="font-size:3.5rem; margin-bottom:1rem; opacity:0.4;">🎙️</div>
        <div style="font-size:1rem; font-weight:500; color:#3f3f46;">Paste a URL or upload a file to get started</div>
        <div style="font-size:0.82rem; color:#27272a; margin-top:0.4rem;">
            Supports YouTube, MP3, WAV, M4A, MP4, OGG, FLAC
        </div>
    </div>
    """, unsafe_allow_html=True)
