import sys
import re

with open('app.py', 'r') as f:
    content = f.read()

# The start of level 2 functions
# We want to replace everything from `def validate_and_clean_level2` up to `# ── Sidebar`

start_marker = "def validate_and_clean_level2"
end_marker = "# ── Sidebar"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print("Could not find markers")
    sys.exit(1)

NEW_LEVEL2_CODE = """def validate_and_clean_level2(data: dict) -> dict:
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

    prompt = f\"\"\"You are a Level 2 Process Mining Agent.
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

    return "\\n".join(lines)

def render_result_level2(data: dict, is_demo: bool = False):
    import streamlit as st
    import json
    
    if is_demo:
        st.markdown(\"\"\"
        <div class="demo-banner">
            ⚡ SAMPLE DEMO OUTPUT — This is pre-loaded example data. No API key was used.
        </div>\"\"\", unsafe_allow_html=True)

    st.markdown('<div class="section-header">🔄 Process Mining & Integrations</div>', unsafe_allow_html=True)

    use_cases = data.get("use_cases", [])
    
    # Render Use Cases
    for uc in use_cases:
        st.markdown(f\"\"\"
        <div class="sys-card">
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
        \"\"\", unsafe_allow_html=True)
        
        for df in uc.get("data_flows", []):
            st.markdown(f\"\"\"
            <div style="background: var(--bg-card); border: 1px solid var(--border); border-radius: 6px; padding: 0.5rem 0.75rem; margin-bottom: 0.5rem; font-size: 0.85rem; display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-weight: 600; color: var(--primary);">{df.get('source_system')}</span>
                <span style="color: var(--text-3);">→</span>
                <span style="font-weight: 600; color: var(--primary);">{df.get('destination_system')}</span>
                <span style="color: var(--text-3);">|</span>
                <span><b>Entity:</b> {df.get('entity_type')}</span>
                <span style="color: var(--text-3);">|</span>
                <span style="color: var(--text-2);"><i>Trigger: {df.get('trigger_event')}</i></span>
            </div>
            \"\"\", unsafe_allow_html=True)
            
        st.markdown('<div style="font-weight: 700; font-size: 0.9rem; margin: 1rem 0 0.5rem; color: var(--text-1);">Integration Gaps</div>', unsafe_allow_html=True)
        for gap in uc.get("integration_gaps", []):
            status = gap.get("status", "missing").lower()
            color = "var(--red)" if status == "missing" else "var(--green)"
            st.markdown(f\"\"\"
            <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px dashed var(--border); padding: 0.5rem 0; font-size: 0.85rem;">
                <div>
                    <span style="font-weight: 600;">{gap.get('missing_integration')}</span>
                    <span style="margin-left: 0.5rem; font-size: 0.7rem; padding: 2px 6px; border-radius: 12px; background: {color}22; color: {color}; text-transform: uppercase;">{status}</span>
                </div>
                <div style="display: flex; gap: 1rem; color: var(--text-2);">
                    <span><b>Effort:</b> {gap.get('estimated_effort')}</span>
                    <span><b>Impact:</b> {gap.get('business_impact_score')}/10</span>
                </div>
            </div>
            \"\"\", unsafe_allow_html=True)
            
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


"""

new_content = content[:start_idx] + NEW_LEVEL2_CODE + content[end_idx:]

with open('app.py', 'w') as f:
    f.write(new_content)
