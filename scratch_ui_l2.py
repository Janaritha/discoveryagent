import sys

with open('app.py', 'r') as f:
    content = f.read()

# 1. Update dropdown
content = content.replace(
    '("Level 1: System Discovery", "Level 2: Document Analysis")',
    '("Level 1: System Discovery", "Level 2: Process Mining")'
)

# 2. Update btn_title
content = content.replace(
    'btn_title = "Run Level 1 System Discovery" if is_level_1 else "Run Level 2 Document Analysis"',
    'btn_title = "Run Level 1 System Discovery" if is_level_1 else "Run Level 2 Process Mining"'
)

# 3. Update sidebar checklist
old_sidebar = """        <div class="sb-section">
            <div class="sb-title">✅ Level 2 Requirements</div>
            <div class="req-item"><span class="req-check">✓</span> Document Identification</div>
            <div class="req-item"><span class="req-check">✓</span> Detailed Summary</div>
            <div class="req-item"><span class="req-check">✓</span> Key Information</div>
            <div class="req-item"><span class="req-check">✓</span> Section-wise Explanation</div>
            <div class="req-item"><span class="req-check">✓</span> Important Points</div>
            <div class="req-item"><span class="req-check">✓</span> L2 Understanding Questions</div>
        </div>"""

new_sidebar = """        <div class="sb-section">
            <div class="sb-title">✅ Level 2 Requirements</div>
            <div class="req-item"><span class="req-check">✓</span> Maps 5+ use cases to systems</div>
            <div class="req-item"><span class="req-check">✓</span> Traces data flows & triggers</div>
            <div class="req-item"><span class="req-check">✓</span> Identifies integration gaps</div>
            <div class="req-item"><span class="req-check">✓</span> Estimates implementation effort</div>
            <div class="req-item"><span class="req-check">✓</span> Prioritizes gaps by business impact</div>
            <div class="req-item"><span class="req-check">✓</span> Produces dependency mapping</div>
        </div>"""

content = content.replace(old_sidebar, new_sidebar)

# 4. Update Hero
old_hero = """    <div class="hero-wrap">
        <div class="badge"><span class="badge-dot"></span>Agent 3 &nbsp;•&nbsp; Level 2 &nbsp;•&nbsp; Document Analysis Assistant</div>
        <h1 class="hero-title">Document Analysis</h1>
        <p class="hero-sub">Upload a PDF → run comprehensive deep-reading analysis → export structured 10-part report</p>
    </div>"""

new_hero = """    <div class="hero-wrap">
        <div class="badge"><span class="badge-dot"></span>Agent 3 &nbsp;•&nbsp; Level 2 &nbsp;•&nbsp; Process Mining Agent</div>
        <h1 class="hero-title">Process Mining</h1>
        <p class="hero-sub">Upload documents → map use cases & data flows → identify integration gaps</p>
    </div>"""

content = content.replace(old_hero, new_hero)

# 5. Update How it works Level 2
old_how = """    <div class="how-grid">
        <div class="how-card" data-step="1">
            <span class="how-icon">📤</span>
            <div class="how-label">Step 01</div>
            <div class="how-title">Upload</div>
            <div class="how-desc">Upload your PDF documents for deep-reading analysis.</div>
        </div>
        <div class="how-card" data-step="2">
            <span class="how-icon">📝</span>
            <div class="how-label">Step 02</div>
            <div class="how-title">Extract</div>
            <div class="how-desc">Text is precisely extracted from your PDF using format-specific parsers.</div>
        </div>
        <div class="how-card" data-step="3">
            <span class="how-icon">🤖</span>
            <div class="how-label">Step 03</div>
            <div class="how-title">Analyze</div>
            <div class="how-desc">Llama 3 runs a comprehensive 10-section analysis to answer complex Level 2 questions.</div>
        </div>
        <div class="how-card" data-step="4">
            <span class="how-icon">📦</span>
            <div class="how-label">Step 04</div>
            <div class="how-title">Export</div>
            <div class="how-desc">Download the structured 10-part analysis report as JSON or Markdown for further use.</div>
        </div>
    </div>"""

new_how = """    <div class="how-grid">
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
    </div>"""

content = content.replace(old_how, new_how)

with open('app.py', 'w') as f:
    f.write(content)
