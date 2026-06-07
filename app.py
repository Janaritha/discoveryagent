import streamlit as st
import json
import io
import os
import datetime
import re

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Document Analysis · Level 2",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Syne:wght@400;600;700;800&display=swap');

/* ── Root variables ── */
:root {
    --bg-0: #08090c;
    --bg-1: #0e1018;
    --bg-2: #141620;
    --bg-3: #1c1f2e;
    --bg-4: #232638;
    --accent: #6c63ff;
    --accent-2: #a78bfa;
    --cyan: #22d3ee;
    --green: #34d399;
    --amber: #fbbf24;
    --red: #f87171;
    --text-1: #f1f5f9;
    --text-2: #94a3b8;
    --text-3: #475569;
    --border: rgba(255,255,255,0.07);
    --glow: 0 0 40px rgba(108,99,255,0.15);
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: var(--bg-0) !important;
    color: var(--text-1) !important;
}

.main .block-container {
    background: var(--bg-0) !important;
    padding: 2rem 2.5rem 4rem !important;
    max-width: 1200px;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg-1) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .block-container { padding: 1.5rem 1rem !important; }
[data-testid="stSidebar"] * { color: var(--text-1) !important; }

/* ── Hero header ── */
.hero-wrap {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
    margin-bottom: 2.5rem;
    padding-bottom: 2rem;
    border-bottom: 1px solid var(--border);
    position: relative;
}
.hero-wrap::before {
    content: '';
    position: absolute;
    top: -40px; left: -40px;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(108,99,255,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-size: 3rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #f1f5f9 0%, var(--accent-2) 60%, var(--cyan) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1;
    margin: 0;
}
.hero-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: var(--text-2);
    letter-spacing: 0.05em;
    margin: 0;
}
.badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: linear-gradient(135deg, rgba(108,99,255,0.2), rgba(167,139,250,0.1));
    border: 1px solid rgba(108,99,255,0.4);
    border-radius: 100px;
    padding: 0.35rem 1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--accent-2) !important;
    letter-spacing: 0.04em;
    margin-bottom: 0.5rem;
}
.badge-dot {
    width: 6px; height: 6px;
    background: var(--cyan);
    border-radius: 50%;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}

/* ── How it works cards ── */
.how-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 2.5rem;
}
.how-card {
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s;
}
.how-card:hover { border-color: rgba(108,99,255,0.3); }
.how-card::before {
    content: attr(data-step);
    position: absolute;
    top: -10px; right: -5px;
    font-size: 5rem;
    font-weight: 800;
    color: rgba(255,255,255,0.03);
    line-height: 1;
    font-family: 'Syne', sans-serif;
}
.how-icon {
    font-size: 1.6rem;
    margin-bottom: 0.6rem;
    display: block;
}
.how-label {
    font-size: 0.7rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--accent-2);
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.25rem;
}
.how-title {
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-1);
    margin-bottom: 0.3rem;
}
.how-desc {
    font-size: 0.78rem;
    color: var(--text-2);
    line-height: 1.5;
}

/* ── Section headers ── */
.section-header {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text-1);
    margin: 2rem 0 1rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.section-header span {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: var(--text-3);
    font-weight: 400;
}

/* ── Upload zone ── */
[data-testid="stFileUploader"] {
    background: var(--bg-2) !important;
    border: 1.5px dashed rgba(108,99,255,0.35) !important;
    border-radius: 14px !important;
    padding: 1rem !important;
    transition: border-color 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(108,99,255,0.6) !important;
}
[data-testid="stFileUploader"] * { color: var(--text-2) !important; }
[data-testid="stFileUploader"] label { color: var(--text-1) !important; }

/* ── Buttons ── */
.stButton > button {
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    border-radius: 10px !important;
    padding: 0.6rem 1.4rem !important;
    transition: all 0.2s !important;
    border: none !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--accent), var(--accent-2)) !important;
    color: white !important;
    box-shadow: 0 4px 20px rgba(108,99,255,0.4) !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 6px 28px rgba(108,99,255,0.6) !important;
    transform: translateY(-1px) !important;
}
.stButton > button[kind="secondary"] {
    background: var(--bg-3) !important;
    color: var(--text-1) !important;
    border: 1px solid var(--border) !important;
}
.stButton > button[kind="secondary"]:hover {
    background: var(--bg-4) !important;
    border-color: rgba(108,99,255,0.3) !important;
}

/* ── Metric cards ── */
.metrics-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.metric-card {
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    position: relative;
    overflow: hidden;
}
.metric-card::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 2px;
}
.metric-card.total::after { background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
.metric-card.high::after { background: linear-gradient(90deg, var(--red), #fb923c); }
.metric-card.avg::after { background: linear-gradient(90deg, var(--green), var(--cyan)); }
.metric-card.dtype::after { background: linear-gradient(90deg, var(--amber), #f97316); }
.metric-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: var(--text-3);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.metric-value {
    font-size: 2rem;
    font-weight: 800;
    color: var(--text-1);
    line-height: 1;
    margin-bottom: 0.15rem;
}
.metric-value.small { font-size: 1.2rem; }
.metric-sub {
    font-size: 0.72rem;
    color: var(--text-3);
}

/* ── System cards ── */
.sys-card {
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s, transform 0.15s;
}
.sys-card:hover {
    border-color: rgba(108,99,255,0.25);
    transform: translateX(3px);
}
.sys-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 1rem;
    gap: 1rem;
}
.sys-name-wrap { display: flex; align-items: center; gap: 0.75rem; }
.sys-id {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: var(--text-3);
    background: var(--bg-3);
    padding: 0.2rem 0.5rem;
    border-radius: 5px;
    min-width: 32px;
    text-align: center;
}
.sys-name {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-1);
}
.sys-badges { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
.cat-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    background: rgba(34,211,238,0.1);
    border: 1px solid rgba(34,211,238,0.25);
    color: var(--cyan);
    white-space: nowrap;
}
.crit-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    white-space: nowrap;
}
.crit-high { background: rgba(248,113,113,0.12); border: 1px solid rgba(248,113,113,0.3); color: var(--red); }
.crit-medium { background: rgba(251,191,36,0.12); border: 1px solid rgba(251,191,36,0.3); color: var(--amber); }
.crit-low { background: rgba(52,211,153,0.12); border: 1px solid rgba(52,211,153,0.3); color: var(--green); }
.crit-unknown { background: rgba(148,163,184,0.1); border: 1px solid rgba(148,163,184,0.2); color: var(--text-3); }
.conf-bar-wrap { display: flex; align-items: center; gap: 0.5rem; min-width: 120px; }
.conf-bar {
    flex: 1;
    height: 4px;
    background: var(--bg-3);
    border-radius: 2px;
    overflow: hidden;
}
.conf-fill {
    height: 100%;
    border-radius: 2px;
    background: linear-gradient(90deg, var(--accent), var(--cyan));
}
.conf-pct {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-2);
    min-width: 36px;
    text-align: right;
}
.sys-fields {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
}
.sys-field { }
.sys-field-key {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    color: var(--text-3);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.2rem;
}
.sys-field-val {
    font-size: 0.82rem;
    color: var(--text-2);
    line-height: 1.45;
}

/* ── Summary box ── */
.summary-box {
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.5rem;
    font-size: 0.9rem;
    color: var(--text-2);
    line-height: 1.65;
}
.summary-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: var(--accent-2);
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
    font-weight: 600;
}

/* ── Demo banner ── */
.demo-banner {
    background: linear-gradient(135deg, rgba(251,191,36,0.08), rgba(249,115,22,0.06));
    border: 1px solid rgba(251,191,36,0.3);
    border-radius: 12px;
    padding: 0.85rem 1.25rem;
    font-size: 0.82rem;
    color: var(--amber);
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 1.5rem;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Coming soon cards ── */
.coming-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
    margin-top: 1.5rem;
}
.coming-card {
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 2rem;
    text-align: center;
    opacity: 0.55;
    position: relative;
    overflow: hidden;
}
.coming-card::before {
    content: 'COMING SOON';
    position: absolute;
    top: 12px; right: -20px;
    background: var(--bg-3);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.12em;
    color: var(--text-3);
    padding: 0.2rem 1.5rem;
    transform: rotate(35deg);
}
.coming-level {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: var(--text-3);
    margin-bottom: 0.6rem;
}
.coming-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-2);
    margin-bottom: 0.5rem;
}
.coming-desc {
    font-size: 0.8rem;
    color: var(--text-3);
    line-height: 1.5;
}

/* ── Sidebar extras ── */
.sb-section {
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 1rem;
}
.sb-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: var(--accent-2);
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.7rem;
    font-weight: 600;
}
.sb-row {
    font-size: 0.78rem;
    color: var(--text-2);
    margin-bottom: 0.3rem;
    display: flex;
    gap: 0.4rem;
}
.sb-row b { color: var(--text-1); }
.req-item {
    font-size: 0.75rem;
    color: var(--text-2);
    padding: 0.25rem 0;
    border-bottom: 1px solid var(--border);
    display: flex;
    gap: 0.5rem;
}
.req-item:last-child { border-bottom: none; }
.req-check { color: var(--green); flex-shrink: 0; }

/* ── Download buttons ── */
.stDownloadButton > button {
    font-family: 'Syne', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    background: var(--bg-3) !important;
    color: var(--text-1) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.2s !important;
    width: 100%;
}
.stDownloadButton > button:hover {
    background: var(--bg-4) !important;
    border-color: rgba(108,99,255,0.3) !important;
    transform: translateY(-1px) !important;
}

/* ── Info / warning boxes ── */
.stAlert {
    border-radius: 10px !important;
    border: 1px solid !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
}
[data-testid="stTextInput"] input {
    background: var(--bg-2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-1) !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.82rem !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: rgba(108,99,255,0.5) !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.1) !important;
}

/* Divider */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 2rem 0 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ──────────────────────────────────────────────────────────────────

def extract_text_from_file(api_key: str, uploaded_file) -> str:
    name = uploaded_file.name.lower()
    try:
        if name.endswith((".txt", ".md")):
            return uploaded_file.read().decode("utf-8", errors="ignore")

        elif name.endswith(".pdf"):
            import PyPDF2
            import io
            reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
            return "\\n".join(p.extract_text() or "" for p in reader.pages)

        elif name.endswith(".docx"):
            from docx import Document
            import io
            doc = Document(io.BytesIO(uploaded_file.read()))
            return "\\n".join(p.text for p in doc.paragraphs)

        elif name.endswith(".csv"):
            import pandas as pd
            import io
            df = pd.read_csv(io.BytesIO(uploaded_file.read()))
            return df.to_string(index=False)

        elif name.endswith((".xlsx", ".xls")):
            import pandas as pd
            import io
            df = pd.read_excel(io.BytesIO(uploaded_file.read()))
            return df.to_string(index=False)
            
        elif name.endswith((".png", ".jpg", ".jpeg")):
            import base64
            from groq import Groq
            client = Groq(api_key=api_key)
            base64_image = base64.b64encode(uploaded_file.read()).decode('utf-8')
            mime = "image/png" if name.endswith(".png") else "image/jpeg"
            response = client.chat.completions.create(
                model="llama-3.2-90b-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Extract all text from this image precisely as it appears. Do not include any conversational filler, just the text from the document."},
                            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{base64_image}"}}
                        ]
                    }
                ],
                temperature=0.1,
                max_tokens=2000,
            )
            return response.choices[0].message.content.strip()

        else:
            return ""
    except Exception as e:
        return f"[Error extracting text: {e}]"



import datetime
import json
import re

def validate_and_clean_level1(data: dict) -> dict:
    data.setdefault("agent", "Discovery Agent")
    data.setdefault("level", "Level 1")
    data.setdefault("summary", "Analysis completed.")
    data.setdefault("systems", [])
    data.setdefault("generated_at", datetime.datetime.now(datetime.UTC).isoformat())

    if not isinstance(data["systems"], list):
        data["systems"] = []

    cleaned = []
    for idx, sys_ in enumerate(data["systems"], 1):
        if not isinstance(sys_, dict):
            continue
        entry = {
            "id": sys_.get("id", idx),
            "name": sys_.get("name", "unknown"),
            "category": sys_.get("category", "unknown"),
            "auth_method": sys_.get("auth_method", "unknown"),
            "key_entities": sys_.get("key_entities", "unknown"),
            "business_processes": sys_.get("business_processes", "unknown"),
            "criticality": sys_.get("criticality", "unknown").lower(),
            "confidence": sys_.get("confidence", 50),
            "source_document": sys_.get("source_document", "unknown"),
            "flag_notes": sys_.get("flag_notes"),
            "missing_evidence": sys_.get("missing_evidence")
        }
        if entry["criticality"] not in ("low", "medium", "high", "unknown"):
            entry["criticality"] = "unknown"
        try:
            entry["confidence"] = max(0, min(100, int(entry["confidence"])))
        except (TypeError, ValueError):
            entry["confidence"] = 50
        cleaned.append(entry)

    data["systems"] = cleaned
    data["total_systems_found"] = len(cleaned)
    return data

def call_groq_level1(api_key: str, text: str) -> dict:
    from groq import Groq
    client = Groq(api_key=api_key)

    schema = {
        "agent": "Discovery Agent",
        "level": "Level 1",
        "summary": "Short summary of the overall landscape discovered",
        "systems": [{
            "id": 1,
            "name": "System or tool name",
            "category": "CRM / ERP / Database / Cloud / Communication / Analytics / Payment / API / Other",
            "auth_method": "How users authenticate to this system",
            "key_entities": "Key data entities or types of data handled",
            "business_processes": "Related business processes",
            "criticality": "low / medium / high / unknown",
            "confidence": 95,
            "source_document": "Name of the document where this was found",
            "flag_notes": "If confidence < 70, explain what was inferred here. If none, null.",
            "missing_evidence": "If confidence < 70, explain what evidence is missing. If none, null."
        }],
        "total_systems_found": 1,
        "generated_at": "current timestamp"
    }

    prompt = f"""You are a Discovery Agent for enterprise system discovery.
Your task is to read the uploaded document texts and identify all enterprise systems, tools, platforms, databases, cloud services, applications, APIs, and integrations mentioned.
Extract only information that is present or strongly implied in the documents.
Return only valid JSON. Do not include markdown or explanation.
Use the exact schema provided below.

Critical Instructions:
- Processes multiple document types. Combine findings across documents.
- For each system capture: name, category, auth method, key entities, business processes, and criticality.
- Provide a confidence score for each extraction based on these rules:
  - 95+ for explicit mentions (strong evidence).
  - 70-90 for inferred systems (moderate evidence).
  - Below 70 for systems mentioned once in passing or with very little detail.
- Flag uncertain findings (confidence < 70) by providing details in "flag_notes" (what was inferred) and "missing_evidence" (what is missing).
- Set "source_document" to the name of the document(s) the system was found in.
- Zero hallucinations: Do not invent systems absent from the source documents.

Schema:
{json.dumps(schema, indent=2)}

Documents text:
{text[:40000]}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=4000,
    )

    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```(?:json)?", "", raw).rstrip("`").strip()
    return json.loads(raw)

def get_sample_output_level1() -> dict:
    return {
        "agent": "Discovery Agent",
        "level": "Level 1",
        "document_name": "sample_company_systems.txt",
        "summary": "TechCorp Enterprises operates a global IT ecosystem across 12 countries with 8,000+ employees. The document outlines CRM, ERP, HR, collaboration, analytics, cloud infrastructure, databases, payment, security, DevOps, and support systems in use.",
        "systems": [
            {"id": 1, "name": "Salesforce Sales Cloud", "category": "CRM", "purpose": "Manages leads, opportunities, accounts, and contacts for 500+ sales reps", "business_process": "Sales & Revenue Management", "key_entities": "Customer data, deal stages, revenue forecasts", "auth_method": "Okta SSO", "criticality": "high", "confidence": 97},
            {"id": 2, "name": "SAP S/4HANA", "category": "ERP", "purpose": "Enterprise resource planning", "business_process": "Finance & Operations", "key_entities": "Financial records, supply chain data", "auth_method": "Active Directory", "criticality": "high", "confidence": 96, "flag_notes": "Assumed AD based on legacy setup", "missing_evidence": "Explicit auth method not mentioned"}
        ],
        "total_systems_found": 2,
        "generated_at": datetime.datetime.now(datetime.UTC).isoformat(),
    }

def build_markdown_report_level1(data: dict) -> str:
    lines = [
        f"# Discovery Agent — {data['level']} Report",
        f"",
        f"**Generated:** {data['generated_at']}  ",
        f"**Total Systems Found:** {data['total_systems_found']}",
        f"",
        f"## Summary",
        f"",
        data.get("summary", ""),
        f"",
        f"---",
        f"",
        f"## Discovered Systems",
        f"",
    ]
    for s in data.get("systems", []):
        lines += [
            f"### {s['id']}. {s['name']}",
            f"",
            f"| Field | Value |",
            f"|---|---|",
            f"| **Category** | {s.get('category','unknown')} |",
            f"| **Source Document** | {s.get('source_document','unknown')} |",
            f"| **Criticality** | {s.get('criticality','unknown')} |",
            f"| **Confidence** | {s.get('confidence','unknown')}% |",
            f"| **Auth Method** | {s.get('auth_method','unknown')} |",
            f"| **Business Processes** | {s.get('business_processes','unknown')} |",
            f"| **Key Entities** | {s.get('key_entities','unknown')} |",
        ]
        if int(s.get('confidence', 100)) < 70:
            lines += [
                f"| **Flag Notes** | {s.get('flag_notes', 'N/A')} |",
                f"| **Missing Evidence** | {s.get('missing_evidence', 'N/A')} |",
            ]
        lines += [""]
    return "\n".join(lines)

def criticality_class(c: str) -> str:
    return {"high": "crit-high", "medium": "crit-medium", "low": "crit-low"}.get(c, "crit-unknown")

def render_result_level1(data: dict, is_demo: bool = False):
    import streamlit as st
    if is_demo:
        st.markdown("""
        <div class="demo-banner">
            ⚡ SAMPLE DEMO OUTPUT — This is pre-loaded example data. No API key was used.
        </div>""", unsafe_allow_html=True)

    # Summary
    st.markdown(f"""
    <div class="summary-box">
        <div class="summary-label">Document Summary</div>
        {data.get('summary', 'No summary available.')}
    </div>""", unsafe_allow_html=True)

    # Metrics
    systems = data.get("systems", [])
    total = data["total_systems_found"]
    high_crit = sum(1 for s in systems if s.get("criticality") == "high")
    avg_conf = round(sum(s.get("confidence", 0) for s in systems) / len(systems)) if systems else 0
    
    st.markdown(f"""
    <div class="metrics-grid">
        <div class="metric-card total">
            <div class="metric-label">Total Systems Found</div>
            <div class="metric-value">{total}</div>
            <div class="metric-sub">across all categories</div>
        </div>
        <div class="metric-card high">
            <div class="metric-label">High Criticality</div>
            <div class="metric-value">{high_crit}</div>
            <div class="metric-sub">business-critical systems</div>
        </div>
        <div class="metric-card avg">
            <div class="metric-label">Average Confidence</div>
            <div class="metric-value">{avg_conf}<span style="font-size:1rem;opacity:.6">%</span></div>
            <div class="metric-sub">extraction confidence</div>
        </div>
        <div class="metric-card dtype">
            <div class="metric-label">Documents Parsed</div>
            <div class="metric-value small">{data.get('documents_count', 1)} Files</div>
            <div class="metric-sub">Processed in batch</div>
        </div>
    </div>""", unsafe_allow_html=True)

    # System cards
    st.markdown('<div class="section-header">🖥 Discovered Systems <span>— all extracted entities</span></div>', unsafe_allow_html=True)

    for s in systems:
        crit = s.get("criticality", "unknown")
        conf = s.get("confidence", 50)
        
        flag_html = ""
        if conf < 70:
            flag_html = f"""
                <div style="grid-column: 1 / -1; margin-top: 0.5rem;">
                    <div class="stAlert" style="background-color: rgba(248,113,113,0.1); border-color: rgba(248,113,113,0.3); padding: 0.75rem;">
                        <div style="color: var(--red); font-weight: 700; font-size: 0.8rem; margin-bottom: 0.25rem;">⚠️ FLAGGED FOR REVIEW (Confidence < 70%)</div>
                        <div style="font-size: 0.75rem; color: var(--text-2);"><b>Inferred:</b> {s.get('flag_notes', 'N/A')}</div>
                        <div style="font-size: 0.75rem; color: var(--text-2);"><b>Missing Evidence:</b> {s.get('missing_evidence', 'N/A')}</div>
                    </div>
                </div>
            """
            
        st.markdown(f"""
        <div class="sys-card">
            <div class="sys-card-top">
                <div class="sys-name-wrap">
                    <span class="sys-id">#{s.get('id','?')}</span>
                    <span class="sys-name">{s.get('name','unknown')}</span>
                </div>
                <div class="sys-badges">
                    <span class="cat-badge">{s.get('category','unknown')}</span>
                    <span class="crit-badge {criticality_class(crit)}">{crit.upper()}</span>
                    <div class="conf-bar-wrap">
                        <div class="conf-bar"><div class="conf-fill" style="width:{conf}%"></div></div>
                        <span class="conf-pct">{conf}%</span>
                    </div>
                </div>
            </div>
            <div class="sys-fields">
                <div class="sys-field">
                    <div class="sys-field-key">Auth Method</div>
                    <div class="sys-field-val">{s.get('auth_method','unknown')}</div>
                </div>
                <div class="sys-field">
                    <div class="sys-field-key">Business Processes</div>
                    <div class="sys-field-val">{s.get('business_processes','unknown')}</div>
                </div>
                <div class="sys-field">
                    <div class="sys-field-key">Key Entities</div>
                    <div class="sys-field-val">{s.get('key_entities','unknown')}</div>
                </div>
                <div class="sys-field" style="grid-column: 1 / -1">
                    <div class="sys-field-key">Source Document</div>
                    <div class="sys-field-val">{s.get('source_document','unknown')}</div>
                </div>
{flag_html}
</div>
</div>""", unsafe_allow_html=True)

    # Export
    st.markdown('<div class="section-header">📦 Export Results <span>— download your report</span></div>', unsafe_allow_html=True)
    col1, col2, _ = st.columns([1, 1, 2])
    with col1:
        st.download_button(
            "⬇ Download JSON Report",
            data=json.dumps(data, indent=2),
            file_name="discovery_report.json",
            mime="application/json",
            key="export_json_l1"
        )
    with col2:
        st.download_button(
            "⬇ Download Markdown Report",
            data=build_markdown_report_level1(data),
            file_name="discovery_report.md",
            mime="text/markdown",
            key="export_md_l1"
        )
def validate_and_clean_level2(data: dict) -> dict:
    import datetime
    data.setdefault("agent", "Process Mining Agent")
    data.setdefault("level", "Level 2")
    data.setdefault("use_cases", [])
    data.setdefault("dependency_mapping", [])
    data.setdefault("generated_at", datetime.datetime.now(datetime.UTC).isoformat())
    
    # Ensure all required fields exist to prevent UI crashes
    for uc in data.get("use_cases", []):
        uc.setdefault("id", "UC-??")
        uc.setdefault("name", "Unknown Use Case")
        uc.setdefault("frequency", "Unknown")
        uc.setdefault("criticality", "Unknown")
        uc.setdefault("downstream_use_cases_blocked", 0)
        uc.setdefault("involved_systems", [])
        
        uc.setdefault("data_flows", [])
        for df in uc["data_flows"]:
            df.setdefault("source_system", "Unknown")
            df.setdefault("destination_system", "Unknown")
            df.setdefault("entity_type", "Unknown")
            df.setdefault("trigger_event", "Unknown")
            
        uc.setdefault("integration_gaps", [])
        for gap in uc["integration_gaps"]:
            gap.setdefault("missing_integration", "Unknown")
            gap.setdefault("status", "missing")
            gap.setdefault("estimated_effort", "Unknown")
    
    return data

def call_groq_level2(api_key: str, text: str) -> dict:
    from groq import Groq
    import json
    import re
    client = Groq(api_key=api_key)

    schema = {
        "agent": "Process Mining Agent",
        "level": "Level 2",
        "use_cases": [
            {
                "id": "UC-01",
                "name": "Name of the use case",
                "frequency": "High/Medium/Low",
                "criticality": "High/Medium/Low",
                "downstream_use_cases_blocked": 1,
                "involved_systems": ["System A", "System B"],
                "data_flows": [
                    {
                        "source_system": "System A",
                        "destination_system": "System B",
                        "entity_type": "Data Entity (e.g., Customer Record)",
                        "trigger_event": "What triggers the flow"
                    }
                ],
                "integration_gaps": [
                    {
                        "missing_integration": "System A -> System B",
                        "status": "missing or available",
                        "estimated_effort": "Low/Medium/High",
                        "business_impact_score": 10
                    }
                ]
            }
        ],
        "dependency_mapping": [
            "Integration X must exist before use case Y can be automated"
        ]
    }

    prompt = f"""You are a Level 2 Process Mining Agent.
Your task is to analyze the provided documents and map out enterprise use cases, data flows, and integration gaps.

Critical Instructions:
- Map 5 or more use cases to their involved systems correctly.
- Trace data flows for each use case: source system, destination system, entity type, and trigger event.
- Identify integration gaps: mark each required integration as available or missing.
- Estimate implementation effort for each missing integration (Low/Medium/High).
- Prioritize gaps by business impact: use case frequency, criticality, and number of downstream use cases blocked.
- Produce dependency mapping: 'Integration X must exist before use case Y can be automated'.
- Output structured JSON matching the exact schema below.

Schema:
{json.dumps(schema, indent=2)}

Documents text:
{text[:40000]}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=4000,
        response_format={"type": "json_object"}
    )

    raw = response.choices[0].message.content
    if not raw:
        raise ValueError("Model returned an empty response")
    
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?", "", raw).rstrip("`").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON: {e}\nRaw output: {raw[:200]}...")

def get_sample_output_level2() -> dict:
    import datetime
    return {
        "agent": "Process Mining Agent",
        "level": "Level 2",
        "use_cases": [
            {
                "id": "UC-01",
                "name": "Employee Onboarding",
                "frequency": "High",
                "criticality": "High",
                "downstream_use_cases_blocked": 3,
                "involved_systems": ["Workday", "Active Directory", "ServiceNow"],
                "data_flows": [
                    {
                        "source_system": "Workday",
                        "destination_system": "Active Directory",
                        "entity_type": "Employee Profile",
                        "trigger_event": "HR approves new hire"
                    },
                    {
                        "source_system": "Active Directory",
                        "destination_system": "ServiceNow",
                        "entity_type": "IT Provisioning Request",
                        "trigger_event": "AD Account Created"
                    }
                ],
                "integration_gaps": [
                    {
                        "missing_integration": "Active Directory -> ServiceNow",
                        "status": "missing",
                        "estimated_effort": "Medium",
                        "business_impact_score": 9
                    }
                ]
            },
            {
                "id": "UC-02",
                "name": "Quote to Cash",
                "frequency": "High",
                "criticality": "High",
                "downstream_use_cases_blocked": 1,
                "involved_systems": ["Salesforce", "SAP ERP", "Stripe"],
                "data_flows": [
                    {
                        "source_system": "Salesforce",
                        "destination_system": "SAP ERP",
                        "entity_type": "Closed Won Opportunity",
                        "trigger_event": "Contract Signed"
                    }
                ],
                "integration_gaps": [
                    {
                        "missing_integration": "Salesforce -> SAP ERP",
                        "status": "missing",
                        "estimated_effort": "High",
                        "business_impact_score": 10
                    }
                ]
            }
        ],
        "dependency_mapping": [
            "Integration Workday -> Active Directory must exist before IT Provisioning can be automated in ServiceNow",
            "Integration Salesforce -> SAP ERP must exist before Automated Billing can be executed"
        ],
        "generated_at": datetime.datetime.now(datetime.UTC).isoformat()
    }

def build_markdown_report_level2(data: dict) -> str:
    lines = [
        f"# {data.get('agent', 'Process Mining Agent')} - Level 2 Report",
        f"",
        f"**Generated:** {data.get('generated_at', '')}",
        f"",
        f"## Use Cases",
        f""
    ]
    
    for uc in data.get('use_cases', []):
        lines.extend([
            f"### {uc.get('id')} - {uc.get('name')}",
            f"- **Frequency:** {uc.get('frequency')}",
            f"- **Criticality:** {uc.get('criticality')}",
            f"- **Downstream Blocked:** {uc.get('downstream_use_cases_blocked')}",
            f"- **Involved Systems:** {', '.join(uc.get('involved_systems', []))}",
            f"",
            f"#### Data Flows"
        ])
        for df in uc.get('data_flows', []):
            lines.append(f"- `{df.get('source_system')} -> {df.get('destination_system')}`: {df.get('entity_type')} (Trigger: {df.get('trigger_event')})")
        
        lines.extend([f"", f"#### Integration Gaps"])
        for gap in uc.get('integration_gaps', []):
            lines.append(f"- **{gap.get('missing_integration')}** [{gap.get('status').upper()}] | Effort: {gap.get('estimated_effort')} | Impact Score: {gap.get('business_impact_score')}")
        lines.append("")

    lines.extend([
        f"## Dependency Mapping",
        f""
    ])
    for dep in data.get('dependency_mapping', []):
        lines.append(f"- {dep}")

    return "\n".join(lines)

def render_result_level2(data: dict, is_demo: bool = False):
    import streamlit as st
    import json
    
    if is_demo:
        st.markdown("""
        <div class="demo-banner">
            ⚡ SAMPLE DEMO OUTPUT — This is pre-loaded example data. No API key was used.
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">🔄 Process Mining & Integrations</div>', unsafe_allow_html=True)

    use_cases = data.get("use_cases", [])
    
    # Render Use Cases
    for uc in use_cases:
        st.markdown(f"""<div class="sys-card">
<div class="sys-card-top" style="border-bottom: 1px solid var(--border); padding-bottom: 0.75rem; margin-bottom: 0.75rem;">
<div class="sys-name-wrap">
<span class="sys-id">{uc.get('id', '')}</span>
<span class="sys-name">{uc.get('name', 'Unknown')}</span>
</div>
<div class="sys-badges">
<span class="crit-badge" style="background:var(--blue-light);color:var(--blue);">Freq: {uc.get('frequency', '')}</span>
<span class="crit-badge" style="background:var(--red-light);color:var(--red);">Crit: {uc.get('criticality', '')}</span>
<span class="cat-badge">Blocked: {uc.get('downstream_use_cases_blocked', 0)}</span>
</div>
</div>
<div style="font-size: 0.85rem; color: var(--text-2); margin-bottom: 1rem;">
<b>Involved Systems:</b> {', '.join(uc.get('involved_systems', []))}
</div>
<div style="font-weight: 700; font-size: 0.9rem; margin-bottom: 0.5rem; color: var(--text-1);">Data Flows</div>
""", unsafe_allow_html=True)
        
        for df in uc.get("data_flows", []):
            st.markdown(f"""<div style="background: var(--bg-card); border: 1px solid var(--border); border-radius: 6px; padding: 0.5rem 0.75rem; margin-bottom: 0.5rem; font-size: 0.85rem; display: flex; align-items: center; gap: 0.5rem;">
<span style="font-weight: 600; color: var(--primary);">{df.get('source_system')}</span>
<span style="color: var(--text-3);">→</span>
<span style="font-weight: 600; color: var(--primary);">{df.get('destination_system')}</span>
<span style="color: var(--text-3);">|</span>
<span><b>Entity:</b> {df.get('entity_type')}</span>
<span style="color: var(--text-3);">|</span>
<span style="color: var(--text-2);"><i>Trigger: {df.get('trigger_event')}</i></span>
</div>""", unsafe_allow_html=True)
            
        st.markdown('<div style="font-weight: 700; font-size: 0.9rem; margin: 1rem 0 0.5rem; color: var(--text-1);">Integration Gaps</div>', unsafe_allow_html=True)
        for gap in uc.get("integration_gaps", []):
            status = gap.get("status", "missing").lower()
            color = "var(--red)" if status == "missing" else "var(--green)"
            st.markdown(f"""<div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px dashed var(--border); padding: 0.5rem 0; font-size: 0.85rem;">
<div>
<span style="font-weight: 600;">{gap.get('missing_integration')}</span>
<span style="margin-left: 0.5rem; font-size: 0.7rem; padding: 2px 6px; border-radius: 12px; background: {color}22; color: {color}; text-transform: uppercase;">{status}</span>
</div>
<div style="display: flex; gap: 1rem; color: var(--text-2);">
<span><b>Effort:</b> {gap.get('estimated_effort')}</span>
<span><b>Impact:</b> {gap.get('business_impact_score')}/10</span>
</div>
</div>""", unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True)

    # Dependency Mapping
    st.markdown('<div class="section-header">🔗 Dependency Mapping</div>', unsafe_allow_html=True)
    st.markdown('<div class="summary-box" style="margin-bottom: 2rem;">', unsafe_allow_html=True)
    for dep in data.get("dependency_mapping", []):
        st.markdown(f'<div style="margin-bottom: 0.5rem; font-size: 0.9rem;">• {dep}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Export
    st.markdown('<div class="section-header">📦 Export Results <span>— download your report</span></div>', unsafe_allow_html=True)
    col1, col2, _ = st.columns([1, 1, 2])
    with col1:
        st.download_button(
            "⬇ Download JSON Report",
            data=json.dumps(data, indent=2),
            file_name="process_mining_report.json",
            mime="application/json",
            key="export_json_l2"
        )
    with col2:
        st.download_button(
            "⬇ Download Markdown Report",
            data=build_markdown_report_level2(data),
            file_name="process_mining_report.md",
            mime="text/markdown",
            key="export_md_l2"
        )


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Syne',sans-serif;font-size:1.2rem;font-weight:800;
    background:linear-gradient(135deg,#f1f5f9,#a78bfa);-webkit-background-clip:text;
    -webkit-text-fill-color:transparent;margin-bottom:1.2rem;">
    📄 Multi-Agent Assistant
    </div>""", unsafe_allow_html=True)
    
    mode = st.selectbox(
        "Select Agent Mode",
        ("Level 1: System Discovery", "Level 2: Process Mining")
    )
    
    is_level_1 = (mode == "Level 1: System Discovery")

    st.markdown('<div class="sb-section"><div class="sb-title">🔑 Groq API Key</div>', unsafe_allow_html=True)
    api_key = st.text_input("Groq API Key", type="password", placeholder="sk-...", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="sb-section">
        <div class="sb-title">⚙ Model Info</div>
        <div class="sb-row">🤖 <b>Model:</b> llama-3.3-70b-versatile</div>
        <div class="sb-row">📄 <b>Max tokens:</b> 4,000</div>
        <div class="sb-row">🌡 <b>Temperature:</b> 0.1</div>
    </div>""", unsafe_allow_html=True)

    if is_level_1:
        st.markdown("""
        <div class="sb-section">
            <div class="sb-title">✅ Level 1 Requirements</div>
            <div class="req-item"><span class="req-check">✓</span> Bulk document upload</div>
            <div class="req-item"><span class="req-check">✓</span> Advanced OCR</div>
            <div class="req-item"><span class="req-check">✓</span> Llama 3 analysis</div>
            <div class="req-item"><span class="req-check">✓</span> Structured JSON output</div>
            <div class="req-item"><span class="req-check">✓</span> 8-field deep extraction</div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="sb-section">
            <div class="sb-title">✅ Level 2 Requirements</div>
            <div class="req-item"><span class="req-check">✓</span> Maps 5+ use cases to systems</div>
            <div class="req-item"><span class="req-check">✓</span> Traces data flows & triggers</div>
            <div class="req-item"><span class="req-check">✓</span> Identifies integration gaps</div>
            <div class="req-item"><span class="req-check">✓</span> Estimates implementation effort</div>
            <div class="req-item"><span class="req-check">✓</span> Prioritizes gaps by business impact</div>
            <div class="req-item"><span class="req-check">✓</span> Produces dependency mapping</div>
        </div>""", unsafe_allow_html=True)

# ── Main ──────────────────────────────────────────────────────────────────────

# Hero
if is_level_1:
    st.markdown("""
    <div class="hero-wrap">
        <div class="badge"><span class="badge-dot"></span>Agent 3 &nbsp;•&nbsp; Level 1 &nbsp;•&nbsp; Enterprise System Discovery</div>
        <h1 class="hero-title">Discovery Agent</h1>
        <p class="hero-sub">Upload a document → extract enterprise systems → export structured intelligence</p>
    </div>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="hero-wrap">
        <div class="badge"><span class="badge-dot"></span>Agent 3 &nbsp;•&nbsp; Level 2 &nbsp;•&nbsp; Process Mining Agent</div>
        <h1 class="hero-title">Process Mining</h1>
        <p class="hero-sub">Upload documents → map use cases & data flows → identify integration gaps</p>
    </div>""", unsafe_allow_html=True)

# How it works
if is_level_1:
    st.markdown("""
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
            <div class="how-title">Discover</div>
            <div class="how-desc">Llama 3 analyzes the text and discovers all enterprise systems and integrations.</div>
        </div>
        <div class="how-card" data-step="4">
            <span class="how-icon">📦</span>
            <div class="how-label">Step 04</div>
            <div class="how-title">Export</div>
            <div class="how-desc">Download the validated discovery report as JSON or Markdown for further use.</div>
        </div>
    </div>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="how-grid">
        <div class="how-card" data-step="1">
            <span class="how-icon">📤</span>
            <div class="how-label">Step 01</div>
            <div class="how-title">Upload</div>
            <div class="how-desc">Upload architecture docs, meeting transcripts, or process diagrams.</div>
        </div>
        <div class="how-card" data-step="2">
            <span class="how-icon">📝</span>
            <div class="how-label">Step 02</div>
            <div class="how-title">Extract</div>
            <div class="how-desc">Text is precisely extracted from your documents using format-specific parsers.</div>
        </div>
        <div class="how-card" data-step="3">
            <span class="how-icon">🤖</span>
            <div class="how-label">Step 03</div>
            <div class="how-title">Process Mining</div>
            <div class="how-desc">Llama 3 maps use cases to systems, traces data flows, and identifies gaps.</div>
        </div>
        <div class="how-card" data-step="4">
            <span class="how-icon">📦</span>
            <div class="how-label">Step 04</div>
            <div class="how-title">Export</div>
            <div class="how-desc">Download the structured gap analysis and dependencies report as JSON or Markdown.</div>
        </div>
    </div>""", unsafe_allow_html=True)

st.markdown('<hr>', unsafe_allow_html=True)

# ── Analysis ───────────────────────────────────────────────────────────────
btn_title = "Run Level 1 System Discovery" if is_level_1 else "Run Level 2 Process Mining"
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
                text_blocks.append(f"--- START DOCUMENT: {file.name} ---\n{ext_text}\n--- END DOCUMENT: {file.name} ---")
            combined_text = "\n\n".join(text_blocks)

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
