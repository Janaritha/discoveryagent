import sys
import re

with open('app.py', 'r') as f:
    content = f.read()

# Replace sidebar and main section
new_sidebar_and_main = """
# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(\"\"\"
    <div style="font-family:'Syne',sans-serif;font-size:1.2rem;font-weight:800;
    background:linear-gradient(135deg,#f1f5f9,#a78bfa);-webkit-background-clip:text;
    -webkit-text-fill-color:transparent;margin-bottom:1.2rem;">
    📄 Multi-Agent Assistant
    </div>\"\"\", unsafe_allow_html=True)
    
    mode = st.selectbox(
        "Select Agent Mode",
        ("Level 1: System Discovery", "Level 2: Document Analysis")
    )
    
    is_level_1 = (mode == "Level 1: System Discovery")

    st.markdown('<div class="sb-section"><div class="sb-title">🔑 Groq API Key</div>', unsafe_allow_html=True)
    api_key = st.text_input("", type="password", placeholder="sk-...", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(\"\"\"
    <div class="sb-section">
        <div class="sb-title">⚙ Model Info</div>
        <div class="sb-row">🤖 <b>Model:</b> llama-3.3-70b-versatile</div>
        <div class="sb-row">📄 <b>Max tokens:</b> 4,000</div>
        <div class="sb-row">🌡 <b>Temperature:</b> 0.1</div>
    </div>\"\"\", unsafe_allow_html=True)

    if is_level_1:
        st.markdown(\"\"\"
        <div class="sb-section">
            <div class="sb-title">✅ Level 1 Requirements</div>
            <div class="req-item"><span class="req-check">✓</span> Bulk document upload</div>
            <div class="req-item"><span class="req-check">✓</span> Advanced OCR</div>
            <div class="req-item"><span class="req-check">✓</span> Llama 3 analysis</div>
            <div class="req-item"><span class="req-check">✓</span> Structured JSON output</div>
            <div class="req-item"><span class="req-check">✓</span> 8-field deep extraction</div>
        </div>\"\"\", unsafe_allow_html=True)
    else:
        st.markdown(\"\"\"
        <div class="sb-section">
            <div class="sb-title">✅ Level 2 Requirements</div>
            <div class="req-item"><span class="req-check">✓</span> Document Identification</div>
            <div class="req-item"><span class="req-check">✓</span> Detailed Summary</div>
            <div class="req-item"><span class="req-check">✓</span> Key Information</div>
            <div class="req-item"><span class="req-check">✓</span> Section-wise Explanation</div>
            <div class="req-item"><span class="req-check">✓</span> Important Points</div>
            <div class="req-item"><span class="req-check">✓</span> L2 Understanding Questions</div>
        </div>\"\"\", unsafe_allow_html=True)

# ── Main ──────────────────────────────────────────────────────────────────────

# Hero
if is_level_1:
    st.markdown(\"\"\"
    <div class="hero-wrap">
        <div class="badge"><span class="badge-dot"></span>Agent 3 &nbsp;•&nbsp; Level 1 &nbsp;•&nbsp; Enterprise System Discovery</div>
        <h1 class="hero-title">Discovery Agent</h1>
        <p class="hero-sub">Upload a document → extract enterprise systems → export structured intelligence</p>
    </div>\"\"\", unsafe_allow_html=True)
else:
    st.markdown(\"\"\"
    <div class="hero-wrap">
        <div class="badge"><span class="badge-dot"></span>Agent 3 &nbsp;•&nbsp; Level 2 &nbsp;•&nbsp; Document Analysis Assistant</div>
        <h1 class="hero-title">Document Analysis</h1>
        <p class="hero-sub">Upload a PDF → run comprehensive deep-reading analysis → export structured 10-part report</p>
    </div>\"\"\", unsafe_allow_html=True)

# How it works
st.markdown(\"\"\"
<div class="how-grid">
    <div class="how-card" data-step="1">
        <span class="how-icon">📤</span>
        <div class="how-label">Step 01</div>
        <div class="how-title">Upload</div>
        <div class="how-desc">Upload a collection of documents (PDF, TXT, MD, DOCX, CSV, XLSX, PNG, JPG).</div>
    </div>
    <div class="how-card" data-step="2">
        <span class="how-icon">📝</span>
        <div class="how-label">Step 02</div>
        <div class="how-title">Extract</div>
        <div class="how-desc">Text is extracted automatically from your document using format-specific parsers.</div>
    </div>
    <div class="how-card" data-step="3">
        <span class="how-icon">🤖</span>
        <div class="how-label">Step 03</div>
        <div class="how-title">Analyze</div>
        <div class="how-desc">Llama 3 processes the text based on your selected agent mode.</div>
    </div>
    <div class="how-card" data-step="4">
        <span class="how-icon">📦</span>
        <div class="how-label">Step 04</div>
        <div class="how-title">Export</div>
        <div class="how-desc">Download the validated discovery report as JSON or Markdown for further use.</div>
    </div>
</div>\"\"\", unsafe_allow_html=True)

st.markdown('<hr>', unsafe_allow_html=True)

# ── Analysis ───────────────────────────────────────────────────────────────
btn_title = "Run Level 1 System Discovery" if is_level_1 else "Run Level 2 Document Analysis"
st.markdown(f'<div class="section-header">🚀 <span>Run via Groq</span></div>', unsafe_allow_html=True)

uploaded = st.file_uploader(
    "Upload your document",
    type=["pdf", "txt", "md", "docx", "csv", "xlsx", "png", "jpg", "jpeg"],
    accept_multiple_files=True,
    help="Supported: Bulk PDF, TXT, MD, DOCX, CSV, XLSX, PNG, JPG",
)

col_analyze, col_demo = st.columns([1, 1])

with col_analyze:
    analyze_clicked = st.button(f"🔍 {btn_title}", type="primary", use_container_width=True)

with col_demo:
    demo_clicked = st.button("⚡ Try Sample Demo", type="secondary", use_container_width=True)

# ── Demo path ──
if demo_clicked:
    with st.spinner("Loading sample demo output…"):
        sample = get_sample_output_level1() if is_level_1 else get_sample_output_level2()
    st.markdown('<hr>', unsafe_allow_html=True)
    if is_level_1:
        render_result_level1(sample, is_demo=True)
    else:
        render_result_level2(sample, is_demo=True)

# ── Real analysis path ──
elif analyze_clicked:
    if not api_key:
        st.error("⚠️ Please enter your Groq API key before analysis.")
    elif not uploaded:
        st.warning("📂 Please upload at least one document.")
    else:
        with st.spinner(f"Extracting text from {len(uploaded)} document(s)…"):
            text_blocks = []
            for file in uploaded:
                ext_text = extract_text_from_file(api_key, file)
                text_blocks.append(f"--- START DOCUMENT: {file.name} ---\\n{ext_text}\\n--- END DOCUMENT: {file.name} ---")
            combined_text = "\\n\\n".join(text_blocks)

        if not combined_text.strip():
            st.error("❌ Could not extract any text from the uploaded files.")
        else:
            with st.spinner(f"Analyzing with Llama 3 — running {mode}…"):
                try:
                    if is_level_1:
                        raw_data = call_groq_level1(api_key, combined_text)
                        raw_data["documents_count"] = len(uploaded)
                        result = validate_and_clean_level1(raw_data)
                        st.markdown('<hr>', unsafe_allow_html=True)
                        render_result_level1(result, is_demo=False)
                    else:
                        raw_data = call_groq_level2(api_key, combined_text)
                        raw_data["documents_count"] = len(uploaded)
                        result = validate_and_clean_level2(raw_data)
                        st.markdown('<hr>', unsafe_allow_html=True)
                        render_result_level2(result, is_demo=False)
                except Exception as e:
                    err = str(e)
                    if "api_key" in err.lower() or "authentication" in err.lower() or "invalid" in err.lower():
                        st.error(f"🔑 Groq API Error: {err}")
                    elif "json" in err.lower():
                        st.error(f"⚠️ Failed to parse model response as JSON. Try again or check your document. Details: {err}")
                    else:
                        st.error(f"❌ Error during analysis: {err}")
"""

# Extract the part before # ── Sidebar
match = re.split(r'# ── Sidebar ─+', content)
new_content = match[0] + new_sidebar_and_main

# ensure import streamlit as st is at the top
with open('app.py', 'w') as f:
    f.write(new_content)
