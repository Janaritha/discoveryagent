import sys

with open('app.py', 'r') as f:
    content = f.read()

# 1. Rename functions to _level2
content = content.replace("def validate_and_clean(data: dict) -> dict:", "def validate_and_clean_level2(data: dict) -> dict:")
content = content.replace("def call_groq(api_key: str, text: str) -> dict:", "def call_groq_level2(api_key: str, text: str) -> dict:")
content = content.replace("def get_sample_output() -> dict:", "def get_sample_output_level2() -> dict:")
content = content.replace("def build_markdown_report(data: dict) -> str:", "def build_markdown_report_level2(data: dict) -> str:")
content = content.replace("def render_result(data: dict, is_demo: bool = False):", "def render_result_level2(data: dict, is_demo: bool = False):")

# 2. Add Level 1 functions
LEVEL1_FUNCTIONS = """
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

    prompt = f\"\"\"You are a Discovery Agent for enterprise system discovery.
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
\"\"\"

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
    return "\\n".join(lines)

def criticality_class(c: str) -> str:
    return {"high": "crit-high", "medium": "crit-medium", "low": "crit-low"}.get(c, "crit-unknown")

def render_result_level1(data: dict, is_demo: bool = False):
    import streamlit as st
    if is_demo:
        st.markdown(\"\"\"
        <div class="demo-banner">
            ⚡ SAMPLE DEMO OUTPUT — This is pre-loaded example data. No API key was used.
        </div>\"\"\", unsafe_allow_html=True)

    # Summary
    st.markdown(f\"\"\"
    <div class="summary-box">
        <div class="summary-label">Document Summary</div>
        {data.get('summary', 'No summary available.')}
    </div>\"\"\", unsafe_allow_html=True)

    # Metrics
    systems = data.get("systems", [])
    total = data["total_systems_found"]
    high_crit = sum(1 for s in systems if s.get("criticality") == "high")
    avg_conf = round(sum(s.get("confidence", 0) for s in systems) / len(systems)) if systems else 0
    
    st.markdown(f\"\"\"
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
    </div>\"\"\", unsafe_allow_html=True)

    # System cards
    st.markdown('<div class="section-header">🖥 Discovered Systems <span>— all extracted entities</span></div>', unsafe_allow_html=True)

    for s in systems:
        crit = s.get("criticality", "unknown")
        conf = s.get("confidence", 50)
        
        flag_html = ""
        if conf < 70:
            flag_html = f\"\"\"
                <div style="grid-column: 1 / -1; margin-top: 0.5rem;">
                    <div class="stAlert" style="background-color: rgba(248,113,113,0.1); border-color: rgba(248,113,113,0.3); padding: 0.75rem;">
                        <div style="color: var(--red); font-weight: 700; font-size: 0.8rem; margin-bottom: 0.25rem;">⚠️ FLAGGED FOR REVIEW (Confidence < 70%)</div>
                        <div style="font-size: 0.75rem; color: var(--text-2);"><b>Inferred:</b> {s.get('flag_notes', 'N/A')}</div>
                        <div style="font-size: 0.75rem; color: var(--text-2);"><b>Missing Evidence:</b> {s.get('missing_evidence', 'N/A')}</div>
                    </div>
                </div>
            \"\"\"
            
        st.markdown(f\"\"\"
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
</div>\"\"\", unsafe_allow_html=True)
"""

content = content.replace("def validate_and_clean_level2(data: dict) -> dict:", LEVEL1_FUNCTIONS + "\n\ndef validate_and_clean_level2(data: dict) -> dict:")

with open('app.py', 'w') as f:
    f.write(content)
