# 🔍 Discovery Agent — Level 1: Enterprise System Discovery

**Aivar AI/ML Hiring Round 3 — Agent 3**

---

## Overview

Discovery Agent is an AI-powered Streamlit application that reads uploaded enterprise documents and automatically extracts all systems, tools, platforms, databases, APIs, cloud services, and integrations mentioned — returning a structured JSON report.

This submission implements **Level 1** completely. Levels 2 and 3 are shown as **Coming Soon**.

---

## Features

| Feature | Status |
|---|---|
| PDF, TXT, DOCX, CSV, XLSX upload | ✅ |
| Format-specific text extraction | ✅ |
| GPT-4o-mini powered discovery | ✅ |
| Structured JSON output (validated) | ✅ |
| 8-field system extraction | ✅ |
| Confidence score (0–100 int) | ✅ |
| Criticality validation (low/medium/high/unknown) | ✅ |
| Missing fields replaced with "unknown" | ✅ |
| Sample demo (no API key needed) | ✅ |
| JSON + Markdown export | ✅ |
| Professional dark theme UI | ✅ |
| Level 2 & 3 shown as Coming Soon | ✅ |

---

## Project Structure

```
discovery_agent/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
└── sample_docs/
    └── sample_company_systems.txt  # Sample document for demo
```

---

## Setup & Installation

### 1. Clone / Download the project

```bash
cd discovery_agent
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## Usage

### Option A — Sample Demo (no API key required)

1. Click **⚡ Try Sample Demo**
2. View 34 pre-discovered enterprise systems from a sample company document
3. Export as JSON or Markdown

### Option B — Real Analysis (requires OpenAI API key)

1. Enter your **OpenAI API key** in the sidebar
2. Upload a document (PDF, TXT, DOCX, CSV, or XLSX)
3. Click **🔍 Run Discovery Analysis**
4. Review discovered systems, metrics, and system cards
5. Export the JSON or Markdown report

---

## Output JSON Schema

```json
{
  "agent": "Discovery Agent",
  "level": "Level 1",
  "document_name": "uploaded_file_name",
  "summary": "Short summary of what the document contains",
  "systems": [
    {
      "id": 1,
      "name": "System or tool name",
      "category": "CRM / ERP / Database / Cloud / Communication / Analytics / Payment / API / Other",
      "purpose": "What this system is used for",
      "business_process": "Related business process",
      "data_handled": "Type of data handled if mentioned",
      "integration_mentions": "Any integrations or connected systems mentioned",
      "criticality": "low / medium / high / unknown",
      "confidence": 90
    }
  ],
  "total_systems_found": 1,
  "generated_at": "2024-01-01T00:00:00"
}
```

---

## Validation Rules

- `systems` must be a list
- `confidence` must be integer 0–100
- `criticality` must be one of: `low`, `medium`, `high`, `unknown`
- All missing fields are replaced with `"unknown"`

---

## Error Handling

| Scenario | Behavior |
|---|---|
| No API key provided | Shows: *"Please enter your OpenAI API key before analysis."* |
| Invalid/fake API key | Shows OpenAI error message directly |
| Sample demo clicked | Loads local pre-built output — no API call made |
| Empty document | Shows extraction error |
| Malformed JSON from model | Shows parsing error with details |

---

## Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web UI framework |
| `openai` | GPT-4o-mini API client |
| `PyPDF2` | PDF text extraction |
| `python-docx` | DOCX text extraction |
| `openpyxl` | XLSX reading |
| `pandas` | CSV and XLSX parsing |

---

## UI Overview

- **Dark theme** with custom CSS (JetBrains Mono + Syne fonts)
- **Sidebar**: API key input, model info, Level 1 checklist, coming-soon levels
- **How it works**: Upload → Extract → Discover → Export cards
- **Metrics**: Total systems, High criticality count, Average confidence, Document type
- **System cards**: Per-system detail cards with confidence bar, criticality badge
- **Coming Soon section**: Level 2 (Process Mining) and Level 3 (Gap Analysis)

---

## Notes

- Sample demo output is entirely local — no network call is made
- Real analysis only uses GPT-4o-mini — sample output is never used as fallback
- Text is capped at 12,000 characters before sending to the model to stay within token limits
- The model is prompted with `temperature=0.1` for consistent structured output

---

*Aivar AI/ML Hiring Round 3 | Discovery Agent | Agent 3 | Level 1*
