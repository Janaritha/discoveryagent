import re

with open('app.py', 'r') as f:
    content = f.read()

# Update extract_text_from_file
new_extract = """def extract_text_from_file(api_key: str, uploaded_file) -> str:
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
"""
content = re.sub(r'def extract_text_from_file\(uploaded_file\) -> str:.*?def validate_and_clean', new_extract + '\\n\\ndef validate_and_clean', content, flags=re.DOTALL)

# Update validate_and_clean
new_validate = """def validate_and_clean(data: dict) -> dict:
    \"\"\"Validate and sanitize the JSON output from the model.\"\"\"
    data.setdefault("agent", "Discovery Agent")
    data.setdefault("level", "Level 1")
    data.setdefault("summary", "Analysis completed.")
    data.setdefault("systems", [])
    data.setdefault("generated_at", datetime.datetime.utcnow().isoformat())

    if not isinstance(data["systems"], list):
        data["systems"] = []

    cleaned = []
    for idx, sys in enumerate(data["systems"], 1):
        if not isinstance(sys, dict):
            continue
        entry = {
            "id": sys.get("id", idx),
            "name": sys.get("name", "unknown"),
            "category": sys.get("category", "unknown"),
            "auth_method": sys.get("auth_method", "unknown"),
            "key_entities": sys.get("key_entities", "unknown"),
            "business_processes": sys.get("business_processes", "unknown"),
            "criticality": sys.get("criticality", "unknown").lower(),
            "confidence": sys.get("confidence", 50),
            "source_document": sys.get("source_document", "unknown"),
            "flag_notes": sys.get("flag_notes"),
            "missing_evidence": sys.get("missing_evidence")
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
    return data"""
content = re.sub(r'def validate_and_clean\(data: dict, doc_name: str\) -> dict:.*?def call_groq', new_validate + '\\n\\n\\ndef call_groq', content, flags=re.DOTALL)

# Update call_groq
new_call = """def call_groq(api_key: str, text: str) -> dict:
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
    import re
    raw = re.sub(r"^```(?:json)?", "", raw).rstrip("`").strip()
    import json
    return json.loads(raw)"""
content = re.sub(r'def call_groq\(api_key: str, text: str, doc_name: str\) -> dict:.*?def get_sample_output', new_call + '\\n\\n\\ndef get_sample_output', content, flags=re.DOTALL)

# Update build_markdown_report
new_markdown = """def build_markdown_report(data: dict) -> str:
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
    return "\\n".join(lines)"""
content = re.sub(r'def build_markdown_report\(data: dict\) -> str:.*?def criticality_class', new_markdown + '\\n\\n\\ndef criticality_class', content, flags=re.DOTALL)


# Update render_result (metric card and fields)
content = re.sub(r'<div class="metric-card dtype">.*?</div>\s*</div>\s*</div>', 
'''<div class="metric-card dtype">
            <div class="metric-label">Documents Parsed</div>
            <div class="metric-value small">{data.get('documents_count', 1)} Files</div>
            <div class="metric-sub">Processed in batch</div>
        </div>
    </div>''', content, flags=re.DOTALL)


content = re.sub(r'<div class="sys-fields">.*?</div\s*>\s*</div\s*>', 
'''<div class="sys-fields">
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
                {f"""
                <div style="grid-column: 1 / -1; margin-top: 0.5rem;">
                    <div class="stAlert" style="background-color: rgba(248,113,113,0.1); border-color: rgba(248,113,113,0.3); padding: 0.75rem;">
                        <div style="color: var(--red); font-weight: 700; font-size: 0.8rem; margin-bottom: 0.25rem;">⚠️ FLAGGED FOR REVIEW (Confidence < 70%)</div>
                        <div style="font-size: 0.75rem; color: var(--text-2);"><b>Inferred:</b> {s.get('flag_notes', 'N/A')}</div>
                        <div style="font-size: 0.75rem; color: var(--text-2);"><b>Missing Evidence:</b> {s.get('missing_evidence', 'N/A')}</div>
                    </div>
                </div>
                """ if conf < 70 else ""}
            </div>
        </div>''', content, flags=re.DOTALL)

# Update sidebar req-items
content = re.sub(r'<div class="req-item"><span class="req-check">✓</span> PDF, TXT, DOCX, CSV, XLSX upload</div>\s*<div class="req-item"><span class="req-check">✓</span> Text extraction per file type</div>', 
'''<div class="req-item"><span class="req-check">✓</span> Bulk PDF, TXT, MD, DOCX, CSV, XLSX, IMG upload</div>
        <div class="req-item"><span class="req-check">✓</span> Advanced bulk extraction & OCR</div>''', content)

content = re.sub(r'<div class="req-item"><span class="req-check">✓</span> 8-field system extraction</div>\s*<div class="req-item"><span class="req-check">✓</span> Validation & defaults</div>',
'''<div class="req-item"><span class="req-check">✓</span> Deep 8-field & uncertainty flagging</div>
        <div class="req-item"><span class="req-check">✓</span> Strict confidence grading (95/70)</div>''', content)

# Update hero & how it works
content = content.replace('Upload PDF, TXT, DOCX, CSV, or XLSX documents about your enterprise.', 'Upload a collection of documents (PDF, TXT, MD, DOCX, CSV, XLSX, PNG, JPG).')


# Update file_uploader
content = content.replace('type=["pdf", "txt", "docx", "csv", "xlsx"],', 'type=["pdf", "txt", "md", "docx", "csv", "xlsx", "png", "jpg", "jpeg"],\n    accept_multiple_files=True,')
content = content.replace('help="Supported: PDF, TXT, DOCX, CSV, XLSX",', 'help="Supported: Bulk PDF, TXT, MD, DOCX, CSV, XLSX, PNG, JPG",')

# Update analysis execution logic
content = re.sub(r'    elif not uploaded:\s*st.warning\("📂 Please upload a document first."\)\s*else:\s*with st.spinner\("Extracting text from document…"\):\s*text = extract_text_from_file\(uploaded\)\s*if not text.strip\(\):\s*st.error\("❌ Could not extract any text from the uploaded file."\)\s*else:\s*with st.spinner\("Analyzing with Llama 3 — discovering enterprise systems…"\):\s*try:\s*raw_data = call_groq\(api_key, text, uploaded.name\)\s*result = validate_and_clean\(raw_data, uploaded.name\)\s*st.markdown\(\'<hr>\', unsafe_allow_html=True\)\s*render_result\(result, is_demo=False\)',
'''    elif not uploaded:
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
            with st.spinner("Analyzing with Llama 3 — discovering enterprise systems…"):
                try:
                    raw_data = call_groq(api_key, combined_text)
                    raw_data["documents_count"] = len(uploaded)
                    result = validate_and_clean(raw_data)
                    st.markdown('<hr>', unsafe_allow_html=True)
                    render_result(result, is_demo=False)''', content, flags=re.DOTALL)

# Fix file name for download
content = content.replace("f\"discovery_{data['document_name'].replace(' ','_')}.json\"", '"discovery_report.json"')
content = content.replace("f\"discovery_{data['document_name'].replace(' ','_')}.md\"", '"discovery_report.md"')
content = content.replace("doc_ext = data[\"document_name\"].rsplit(\".\", 1)[-1].upper() if \".\" in data[\"document_name\"] else \"—\"", "")

with open('app.py', 'w') as f:
    f.write(content)

