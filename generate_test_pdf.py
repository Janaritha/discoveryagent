from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.cell(0, 10, 'Acme Corp - Enterprise Architecture & Process Map (2024)', 0, 1, 'C')
        self.ln(10)

    def chapter_title(self, title):
        self.set_font('Helvetica', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 10, title, 0, 1, 'L', 1)
        self.ln(4)

    def chapter_body(self, body):
        self.set_font('Helvetica', '', 11)
        self.multi_cell(0, 6, body)
        self.ln()

pdf = PDF()
pdf.add_page()

# Section 1: System Inventory (For Level 1)
pdf.chapter_title("1. Enterprise Systems Inventory")
sys_body = """
The following systems are currently deployed across Acme Corp's IT infrastructure:

1. Workday
- Category: Human Resources Information System (HRIS)
- Authentication: SAML SSO via Okta
- Key Entities: Employee Profiles, Payroll Data, Leave Requests
- Business Processes: Onboarding, Payroll Management, Offboarding
- Criticality: High (Tier 1)

2. ServiceNow
- Category: IT Service Management (ITSM)
- Authentication: OAuth 2.0
- Key Entities: IT Tickets, Provisioning Requests, Asset Inventory
- Business Processes: IT Support, Asset Provisioning
- Criticality: High (Tier 1)

3. Salesforce
- Category: Customer Relationship Management (CRM)
- Authentication: SAML SSO via Okta
- Key Entities: Customer Records, Opportunities, Contracts
- Business Processes: Quote to Cash, Lead Generation
- Criticality: High (Tier 1)

4. SAP ERP
- Category: Enterprise Resource Planning
- Authentication: Legacy Active Directory (NTLM) - Warning: Deprecated
- Key Entities: Invoices, Supply Chain Data, Financial Ledgers
- Business Processes: Automated Billing, Supply Chain Management
- Criticality: Critical (Tier 0)

5. Slack
- Category: Internal Communications
- Authentication: SAML SSO via Okta
- Key Entities: Chat Logs, Channel Metadata
- Business Processes: Internal Coordination
- Criticality: Medium (Tier 2)

6. Legacy On-Prem File Server
(Note: This system is briefly mentioned in the Q3 audit report but is slated for decommissioning. We believe it handles old contract archives, but we are not 100% sure what auth it uses.)
"""
pdf.chapter_body(sys_body)

pdf.add_page()

# Section 2: Process Mining & Integration Gaps (For Level 2)
pdf.chapter_title("2. Key Business Use Cases & Data Flows")
use_cases_body = """
Use Case 1: Employee Onboarding
Frequency: High
Criticality: High
This use case is triggered when HR approves a new hire record in Workday. Workday sends the Employee Profile data to Okta. Currently, Okta does not automatically trigger an IT Provisioning Request to ServiceNow; this is a known missing integration that requires medium effort to build but blocks 3 downstream processes (laptop provisioning, badge access, software licensing).
- Downstream Use Cases Blocked: 3
- Missing Integration: Okta to ServiceNow

Use Case 2: Quote to Cash
Frequency: High
Criticality: High
Triggered when a Contract is Signed in Salesforce. The Closed Won Opportunity data must be sent to SAP ERP to begin Automated Billing. Currently, the integration from Salesforce to SAP ERP is missing, requiring significant manual data entry (High effort to build). This missing link has a huge business impact (Impact Score: 10/10).
- Downstream Use Cases Blocked: 1
- Missing Integration: Salesforce to SAP ERP

Use Case 3: Customer Support Ticketing
Frequency: Medium
Criticality: Medium
When a customer logs a complaint in Salesforce, a Customer Ticket entity is sent to ServiceNow via an existing integration. 
- Trigger: Customer logs complaint
- Integration Status: Available

Use Case 4: IT Offboarding
Frequency: Low
Criticality: High
When an employee resigns, Workday sends a termination event to Okta to revoke access. Okta then automatically disables the user in Slack. Both integrations (Workday -> Okta and Okta -> Slack) are available and functioning.

Use Case 5: Automated Billing
Frequency: High
Criticality: Critical
Once SAP ERP processes the invoice, it sends the Payment Record to a third-party gateway (Stripe). This integration is currently available. However, please note that the "Quote to Cash" workflow (Salesforce -> SAP ERP) must be fully automated before this Automated Billing use case can be truly touchless.

Dependency Mapping Rules:
1. Integration Okta -> ServiceNow must exist before IT Provisioning can be automated.
2. Integration Salesforce -> SAP ERP must exist before Automated Billing can be completely touchless.
"""
pdf.chapter_body(use_cases_body)

pdf.output('AcmeCorp_Architecture_Document.pdf')
print("PDF Generated Successfully!")
