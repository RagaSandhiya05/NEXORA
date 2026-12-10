from pathlib import Path
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)

# NEXORA - SYNTHETIC PDF DATASET GENERATOR
# Fictional organization: Asterbyte Technologies

OUTPUT_DIR = Path("data/sample_pdfs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COMPANY = "Asterbyte Technologies"
DISCLAIMER = "SYNTHETIC DEMO DATA - NOT REAL COMPANY POLICY"

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="DocumentTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=22,
    leading=27,
    textColor=colors.HexColor("#172554"),
    alignment=TA_LEFT,
    spaceAfter=8,
))

styles.add(ParagraphStyle(
    name="DocumentSubtitle",
    parent=styles["Normal"],
    fontSize=10,
    leading=15,
    textColor=colors.HexColor("#475569"),
    spaceAfter=15,
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading2"],
    fontSize=13,
    leading=17,
    textColor=colors.HexColor("#1D4ED8"),
    spaceBefore=12,
    spaceAfter=6,
    keepWithNext=True,
))

styles.add(ParagraphStyle(
    name="BodyCustom",
    parent=styles["BodyText"],
    fontSize=9.5,
    leading=15,
    alignment=TA_LEFT,
    spaceAfter=7,
))

styles.add(ParagraphStyle(
    name="BulletCustom",
    parent=styles["BodyText"],
    fontSize=9.5,
    leading=14,
    leftIndent=14,
    firstLineIndent=-8,
    spaceAfter=4,
))

styles.add(ParagraphStyle(
    name="SmallNote",
    parent=styles["Normal"],
    fontSize=8,
    leading=11,
    textColor=colors.HexColor("#64748B"),
))

# Shared fictional company facts

COMMON_FACTS = [
    ["Company", COMPANY],
    ["Headquarters", "Coimbatore, Tamil Nadu, India"],
    ["Founded", "2018"],
    ["Employees", "120"],
    ["Main Product", "OrbitDesk - SaaS workflow platform"],
    ["Document Classification", "Synthetic demonstration material"],
]


def page_decoration(canvas, doc):
    canvas.saveState()
    width, height = A4

    canvas.setFillColor(colors.HexColor("#B91C1C"))
    canvas.setFont("Helvetica-Bold", 7)
    canvas.drawString(18 * mm, height - 12 * mm, DISCLAIMER)

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(18 * mm, height - 15 * mm, width - 18 * mm, height - 15 * mm)

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)

    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(18 * mm, 10 * mm, COMPANY)
    canvas.drawRightString(
        width - 18 * mm, 10 * mm, f"Page {doc.page}"
    )

    canvas.restoreState()


def make_paragraph(text, style="BodyCustom"):
    return Paragraph(text, styles[style])


def create_pdf(filename, title, category, summary, sections):
    path = OUTPUT_DIR / filename

    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=19 * mm,
        leftMargin=19 * mm,
        topMargin=23 * mm,
        bottomMargin=22 * mm,
        title=title,
        author=COMPANY,
        subject=DISCLAIMER,
    )

    story = []

    story.append(Spacer(1, 8 * mm))
    story.append(make_paragraph(title, "DocumentTitle"))
    story.append(make_paragraph(summary, "DocumentSubtitle"))

    metadata = [
        ["Organization", COMPANY],
        ["Document Category", category],
        ["Document ID", filename.replace(".pdf", "").upper()],
        ["Version", "1.0"],
        ["Effective Date", "10 December 2026"],
        ["Status", "Synthetic demonstration document"],
    ]

    table = Table(metadata, colWidths=[43 * mm, 115 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EFF6FF")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1E3A8A")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    story.append(table)
    story.append(Spacer(1, 10 * mm))

    story.append(make_paragraph("Purpose and Scope", "SectionHeading"))
    story.append(make_paragraph(summary))

    for section in sections:
        story.append(make_paragraph(section["heading"], "SectionHeading"))

        for paragraph in section.get("paragraphs", []):
            story.append(make_paragraph(paragraph))

        bullets = section.get("bullets", [])
        for item in bullets:
            story.append(make_paragraph(f"• {item}", "BulletCustom"))

        rows = section.get("table")
        if rows:
            formatted_rows = [
                [make_paragraph(str(cell), "SmallNote") for cell in row]
                for row in rows
            ]
            data_table = Table(
                formatted_rows,
                repeatRows=1,
                colWidths=section.get("column_widths"),
            )
            data_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(Spacer(1, 3 * mm))
            story.append(data_table)
            story.append(Spacer(1, 4 * mm))

    story.append(Spacer(1, 8 * mm))
    story.append(make_paragraph(
        f"<b>Important:</b> {DISCLAIMER}. "
        "This document was created solely for software development, "
        "testing, and demonstration of the NEXORA RAG application.",
        "SmallNote",
    ))

    doc.build(story, onFirstPage=page_decoration, onLaterPages=page_decoration)
    print(f"Created: {path}")


# DOCUMENT DATA

DOCUMENTS = [

    {
        "filename": "01_Company_Overview.pdf",
        "title": "Company Overview",
        "category": "Corporate Information",
        "summary": (
            "An introduction to Asterbyte Technologies, its fictional "
            "business model, teams, workplace structure, and OrbitDesk product."
        ),
        "sections": [
            {
                "heading": "About Asterbyte Technologies",
                "paragraphs": [
                    "Asterbyte Technologies is a fictional software company "
                    "established in 2018 and headquartered in Coimbatore, "
                    "Tamil Nadu, India. The organization is represented in "
                    "this demonstration dataset as a 120-person technology "
                    "company focused on business workflow software.",
                    "Its fictional mission is to simplify everyday business "
                    "operations through accessible, secure, and dependable "
                    "software products."
                ],
                "bullets": [
                    "Founded in 2018.",
                    "Headquarters in Coimbatore, Tamil Nadu.",
                    "Illustrative workforce of 120 employees.",
                    "Primary product: OrbitDesk."
                ],
            },
            {
                "heading": "Departments and Responsibilities",
                "table": [
                    ["Department", "Primary Responsibility"],
                    ["Engineering", "Product development and maintenance"],
                    ["AI and Data", "Automation, analytics, and ML experiments"],
                    ["Quality Assurance", "Software testing and release validation"],
                    ["Customer Success", "Customer onboarding and assistance"],
                    ["Human Resources", "Recruitment and employee operations"],
                    ["IT Operations", "Internal systems and infrastructure"],
                ],
            },
            {
                "heading": "OrbitDesk Product",
                "paragraphs": [
                    "OrbitDesk is a fictional SaaS workflow platform designed "
                    "to help small and medium-sized organizations coordinate "
                    "tasks, approvals, internal requests, and team activities.",
                    "The product is maintained by the Engineering and "
                    "Quality Assurance teams. Customer-facing assistance is "
                    "coordinated by Customer Success."
                ],
                "bullets": [
                    "Task and workflow tracking.",
                    "Approval request management.",
                    "Team activity dashboards.",
                    "Role-based access concepts."
                ],
            },
            {
                "heading": "Working Hours and Communication",
                "paragraphs": [
                    "The illustrative standard support window is Monday "
                    "through Friday, 9:00 AM to 6:00 PM Indian Standard Time. "
                    "Department-specific working arrangements may differ in "
                    "this fictional scenario."
                ],
            },
        ],
    },

    {
        "filename": "02_Product_Documentation.pdf",
        "title": "OrbitDesk Product Documentation",
        "category": "Product Documentation",
        "summary": (
            "A functional overview of OrbitDesk, including its modules, "
            "user roles, workflow lifecycle, and support boundaries."
        ),
        "sections": [
            {
                "heading": "Product Purpose",
                "paragraphs": [
                    "OrbitDesk is a fictional cloud-based workflow platform "
                    "developed by Asterbyte Technologies. It centralizes "
                    "routine work requests and gives teams a shared view of "
                    "task ownership and progress."
                ],
            },
            {
                "heading": "Core Modules",
                "table": [
                    ["Module", "Description"],
                    ["Workspace", "Organization and team workspaces"],
                    ["Task Board", "Task creation, assignment, and tracking"],
                    ["Approvals", "Review and approval request workflows"],
                    ["Reports", "Basic operational and activity summaries"],
                    ["Administration", "User roles and workspace settings"],
                ],
            },
            {
                "heading": "Illustrative User Roles",
                "bullets": [
                    "Workspace Administrator: manages workspace settings and user access.",
                    "Manager: assigns work and reviews team progress.",
                    "Contributor: creates and updates assigned tasks.",
                    "Viewer: views permitted workspace information.",
                ],
            },
            {
                "heading": "Task Lifecycle",
                "paragraphs": [
                    "A typical task begins in the Open state. Once an owner "
                    "accepts responsibility, it moves to In Progress. Work "
                    "awaiting another team may be marked Blocked. After "
                    "completion and review, the task moves to Done."
                ],
                "table": [
                    ["Status", "Meaning"],
                    ["Open", "Created but not yet started"],
                    ["In Progress", "Work is actively being performed"],
                    ["Blocked", "Work is waiting on a dependency"],
                    ["Done", "Work has been completed and reviewed"],
                ],
            },
            {
                "heading": "Support Boundaries",
                "paragraphs": [
                    "Product questions are routed to Customer Success. "
                    "Suspected defects are recorded with reproduction steps "
                    "and forwarded to Engineering through the internal "
                    "support workflow."
                ],
            },
        ],
    },

    {
        "filename": "03_Employee_Handbook.pdf",
        "title": "Employee Handbook",
        "category": "Human Resources",
        "summary": (
            "A fictional employee handbook describing workplace conduct, "
            "communication expectations, onboarding, and general employment practices."
        ),
        "sections": [
            {
                "heading": "Workplace Principles",
                "paragraphs": [
                    "Asterbyte Technologies is represented as a workplace "
                    "that values respectful communication, accountability, "
                    "collaboration, continuous learning, and responsible "
                    "handling of company information."
                ],
                "bullets": [
                    "Treat colleagues and customers respectfully.",
                    "Communicate blockers early.",
                    "Document important project decisions.",
                    "Use company systems responsibly.",
                    "Respect confidentiality requirements."
                ],
            },
            {
                "heading": "Working Arrangements",
                "paragraphs": [
                    "The fictional standard support window is Monday to "
                    "Friday, 9:00 AM to 6:00 PM IST. Employees are expected "
                    "to coordinate attendance and availability with their "
                    "respective managers."
                ],
            },
            {
                "heading": "Probation and Notice",
                "table": [
                    ["Item", "Illustrative Guideline"],
                    ["Probation period", "6 months"],
                    ["Notice period", "30 calendar days"],
                    ["Performance discussion", "At probation review and periodically"],
                ],
                "paragraphs": [
                    "These figures are fictional dataset values and must not "
                    "be interpreted as actual employment terms."
                ],
            },
            {
                "heading": "Learning and Development",
                "paragraphs": [
                    "Employees are encouraged to maintain role-relevant "
                    "learning goals, participate in knowledge-sharing "
                    "sessions, and document useful technical discoveries."
                ],
                "bullets": [
                    "Maintain an individual learning plan.",
                    "Share reusable technical documentation.",
                    "Request feedback during project reviews."
                ],
            },
        ],
    },

    {
        "filename": "04_Leave_Attendance_Policy.pdf",
        "title": "Leave and Attendance Guidelines",
        "category": "Human Resources Policy",
        "summary": (
            "Fictional leave and attendance guidelines covering leave categories, "
            "request procedures, attendance records, and escalation."
        ),
        "sections": [
            {
                "heading": "Illustrative Annual Leave Allocation",
                "table": [
                    ["Leave Category", "Illustrative Annual Allocation"],
                    ["Annual Leave", "18 working days"],
                    ["Sick Leave", "8 working days"],
                    ["Public Holidays", "10 days (illustrative calendar)"],
                ],
                "paragraphs": [
                    "The allocations above are invented values for testing "
                    "document retrieval. They do not describe any real "
                    "organization's leave policy."
                ],
            },
            {
                "heading": "Leave Request Procedure",
                "bullets": [
                    "Submit a leave request through the designated HR workflow.",
                    "Include the requested dates and leave category.",
                    "Notify the reporting manager about work handover needs.",
                    "Wait for the request status to show Approved before treating planned leave as approved.",
                    "For urgent illness, notify the manager as soon as reasonably possible."
                ],
            },
            {
                "heading": "Attendance Records",
                "paragraphs": [
                    "Attendance records in this fictional organization are "
                    "maintained through an internal attendance portal. "
                    "Employees should review recorded entries and report "
                    "discrepancies to HR."
                ],
            },
            {
                "heading": "Frequently Asked Questions",
                "paragraphs": [
                    "<b>How many annual leave days are listed?</b> "
                    "The synthetic example lists 18 working days.",
                    "<b>How many sick leave days are listed?</b> "
                    "The synthetic example lists 8 working days.",
                    "<b>Who handles attendance corrections?</b> "
                    "The HR team coordinates attendance record corrections."
                ],
            },
        ],
    },

    {
        "filename": "05_Employee_Onboarding_SOP.pdf",
        "title": "Employee Onboarding Standard Operating Procedure",
        "category": "Human Resources SOP",
        "summary": (
            "A step-by-step fictional process for preparing accounts, "
            "equipment, orientation, access, and initial employee training."
        ),
        "sections": [
            {
                "heading": "Purpose",
                "paragraphs": [
                    "This procedure describes an illustrative onboarding "
                    "process intended to help new employees understand their "
                    "team, tools, responsibilities, and workplace practices."
                ],
            },
            {
                "heading": "Before the Joining Date",
                "bullets": [
                    "HR confirms the joining schedule.",
                    "The manager identifies the employee's team and mentor.",
                    "IT prepares an approved workstation.",
                    "Required software and access requests are recorded.",
                    "The onboarding checklist is assigned."
                ],
            },
            {
                "heading": "First-Day Activities",
                "table": [
                    ["Activity", "Responsible Team"],
                    ["Welcome and documentation", "Human Resources"],
                    ["Workstation handover", "IT Operations"],
                    ["Team introduction", "Reporting Manager"],
                    ["Product overview", "Assigned Mentor"],
                    ["Security awareness briefing", "IT Operations"],
                ],
            },
            {
                "heading": "First-Week Activities",
                "paragraphs": [
                    "During the first week, the employee reviews team "
                    "documentation, learns the approved communication "
                    "channels, and completes introductory role-based tasks."
                ],
                "bullets": [
                    "Review the employee handbook.",
                    "Understand the team's project workflow.",
                    "Complete required security awareness training.",
                    "Confirm access to approved tools.",
                    "Schedule an introductory discussion with the mentor."
                ],
            },
            {
                "heading": "Completion Criteria",
                "paragraphs": [
                    "Onboarding is considered complete when required "
                    "documentation, access approvals, orientation activities, "
                    "and initial training items have been recorded as complete."
                ],
            },
        ],
    },

    {
        "filename": "06_IT_Security_Policy.pdf",
        "title": "IT Security Policy",
        "category": "Information Security",
        "summary": (
            "Fictional security guidelines for account protection, access "
            "management, device safety, and responsible information handling."
        ),
        "sections": [
            {
                "heading": "Security Objectives",
                "paragraphs": [
                    "The fictional security program aims to protect the "
                    "confidentiality, integrity, and availability of company "
                    "systems and information."
                ],
            },
            {
                "heading": "Account and Authentication",
                "bullets": [
                    "Use unique credentials for approved work accounts.",
                    "Never share passwords or one-time verification codes.",
                    "Enable multi-factor authentication where supported.",
                    "Report unexpected authentication prompts.",
                    "Lock unattended workstations."
                ],
            },
            {
                "heading": "Access Management",
                "paragraphs": [
                    "Access should be granted according to job "
                    "responsibilities and approved business needs. Managers "
                    "request access, and designated system owners review "
                    "and approve permissions."
                ],
                "table": [
                    ["Role", "Access Responsibility"],
                    ["Employee", "Use only assigned permissions"],
                    ["Manager", "Request role-appropriate access"],
                    ["System Owner", "Review and approve access"],
                    ["IT Operations", "Provision and revoke approved access"],
                ],
            },
            {
                "heading": "Device and Data Safety",
                "bullets": [
                    "Install software only from approved sources.",
                    "Keep operating systems and applications updated.",
                    "Do not transfer company information to personal storage without authorization.",
                    "Avoid unknown USB devices and suspicious attachments.",
                    "Report lost devices promptly."
                ],
            },
            {
                "heading": "Security Incident Reporting",
                "paragraphs": [
                    "Employees should report suspected phishing, unauthorized "
                    "access, malware alerts, or accidental data disclosure "
                    "to IT Operations through the approved incident channel."
                ],
            },
        ],
    },

    {
        "filename": "07_Data_Management_Policy.pdf",
        "title": "Data Management Policy",
        "category": "Data Governance",
        "summary": (
            "Fictional guidance for data classification, storage, retention, "
            "sharing, and responsible information lifecycle management."
        ),
        "sections": [
            {
                "heading": "Data Management Principles",
                "paragraphs": [
                    "Information should be collected and used for legitimate "
                    "business purposes, stored in approved systems, and "
                    "accessed only by authorized individuals."
                ],
            },
            {
                "heading": "Illustrative Data Classification",
                "table": [
                    ["Classification", "Example", "Handling"],
                    ["Public", "Approved public brochure", "May be shared publicly"],
                    ["Internal", "Team process notes", "For authorized internal use"],
                    ["Confidential", "Customer or employee records", "Restricted access"],
                    ["Restricted", "Credentials and security secrets", "Strictly controlled"],
                ],
            },
            {
                "heading": "Storage and Sharing",
                "bullets": [
                    "Use organization-approved storage locations.",
                    "Check recipient permissions before sharing files.",
                    "Avoid public links for internal documents.",
                    "Do not place secrets in source code repositories.",
                    "Report accidental disclosure immediately."
                ],
            },
            {
                "heading": "Retention and Disposal",
                "paragraphs": [
                    "Records should be retained according to their "
                    "documented business and legal requirements. When "
                    "retention is no longer required, disposal should follow "
                    "an approved process."
                ],
            },
            {
                "heading": "Responsibilities",
                "paragraphs": [
                    "Data owners define appropriate access and handling "
                    "expectations. System owners maintain relevant controls. "
                    "Employees follow the classification and sharing "
                    "requirements applicable to the information they use."
                ],
            },
        ],
    },

    {
        "filename": "08_Incident_Response_Guide.pdf",
        "title": "IT Incident Response Guide",
        "category": "IT Operations",
        "summary": (
            "An illustrative incident-handling guide covering detection, "
            "reporting, triage, containment, recovery, and lessons learned."
        ),
        "sections": [
            {
                "heading": "What Is an Incident?",
                "paragraphs": [
                    "An incident is an event that may affect the "
                    "confidentiality, integrity, availability, or expected "
                    "operation of a company system or service."
                ],
            },
            {
                "heading": "Incident Examples",
                "bullets": [
                    "Unexpected account access.",
                    "Suspected phishing message.",
                    "Malware or endpoint security alert.",
                    "Unavailability of an internal application.",
                    "Accidental disclosure of confidential information."
                ],
            },
            {
                "heading": "Response Lifecycle",
                "table": [
                    ["Stage", "Action"],
                    ["Detect", "Identify unusual activity or service disruption"],
                    ["Report", "Notify the designated response channel"],
                    ["Triage", "Assess impact and urgency"],
                    ["Contain", "Limit further impact using approved actions"],
                    ["Recover", "Restore normal service safely"],
                    ["Review", "Record findings and preventive improvements"],
                ],
            },
            {
                "heading": "Information to Include in a Report",
                "bullets": [
                    "Date and approximate time of discovery.",
                    "Affected application, device, or service.",
                    "Description of observed behavior.",
                    "Relevant error messages or screenshots, if safe to share.",
                    "Actions already taken."
                ],
            },
            {
                "heading": "After-Action Review",
                "paragraphs": [
                    "Following resolution, the response owner records the "
                    "incident timeline, impact, root-cause findings where "
                    "known, recovery actions, and recommended preventive "
                    "measures."
                ],
            },
        ],
    },

    {
        "filename": "09_Software_Development_SOP.pdf",
        "title": "Software Development Standard Operating Procedure",
        "category": "Engineering",
        "summary": (
            "A fictional engineering workflow describing planning, "
            "implementation, code review, testing, release, and maintenance."
        ),
        "sections": [
            {
                "heading": "Development Workflow",
                "paragraphs": [
                    "Engineering work follows a documented lifecycle from "
                    "requirement clarification to implementation, review, "
                    "testing, release, and maintenance."
                ],
                "table": [
                    ["Stage", "Expected Output"],
                    ["Planning", "Scoped task and acceptance criteria"],
                    ["Design", "Technical approach and dependencies"],
                    ["Implementation", "Reviewed source code changes"],
                    ["Testing", "Recorded test results"],
                    ["Release", "Approved deployment"],
                    ["Maintenance", "Monitoring and defect resolution"],
                ],
            },
            {
                "heading": "Version Control Practices",
                "bullets": [
                    "Use the approved source control repository.",
                    "Create focused branches for changes.",
                    "Write meaningful commit messages.",
                    "Do not commit credentials or environment files.",
                    "Keep pull requests focused and reviewable."
                ],
            },
            {
                "heading": "Code Review",
                "paragraphs": [
                    "A code review should consider correctness, readability, "
                    "security, maintainability, test coverage, and consistency "
                    "with project conventions."
                ],
            },
            {
                "heading": "Testing Expectations",
                "bullets": [
                    "Run relevant unit tests.",
                    "Add regression tests for fixed defects.",
                    "Validate expected error handling.",
                    "Record known limitations.",
                    "Avoid deploying changes with unresolved critical failures."
                ],
            },
            {
                "heading": "Release and Maintenance",
                "paragraphs": [
                    "Releases should follow an approved deployment process. "
                    "The responsible team records the version, change "
                    "summary, validation results, and rollback considerations."
                ],
            },
        ],
    },

    {
        "filename": "10_API_Integration_Guide.pdf",
        "title": "API Integration Guide",
        "category": "Engineering Documentation",
        "summary": (
            "A fictional guide to OrbitDesk API concepts, authentication, "
            "request handling, common responses, and integration practices."
        ),
        "sections": [
            {
                "heading": "API Overview",
                "paragraphs": [
                    "The fictional OrbitDesk API allows approved client "
                    "applications to interact with workspace and task "
                    "resources. Integrations must use authorized credentials "
                    "and follow the documented access scope."
                ],
            },
            {
                "heading": "Example Resource Endpoints",
                "table": [
                    ["Method", "Example Path", "Purpose"],
                    ["GET", "/api/v1/tasks", "List accessible tasks"],
                    ["GET", "/api/v1/tasks/{id}", "Retrieve one task"],
                    ["POST", "/api/v1/tasks", "Create a task"],
                    ["PATCH", "/api/v1/tasks/{id}", "Update task fields"],
                    ["GET", "/api/v1/users/me", "Retrieve current user profile"],
                ],
            },
            {
                "heading": "Authentication",
                "paragraphs": [
                    "For this fictional example, API requests use a bearer "
                    "token in the Authorization header. Tokens must be "
                    "stored securely and must not be exposed in browser "
                    "code, logs, screenshots, or public repositories."
                ],
            },
            {
                "heading": "Illustrative Response Codes",
                "table": [
                    ["HTTP Status", "Meaning"],
                    ["200", "Request completed successfully"],
                    ["201", "Resource created"],
                    ["400", "Request validation failed"],
                    ["401", "Authentication is missing or invalid"],
                    ["403", "Authenticated caller lacks permission"],
                    ["404", "Requested resource was not found"],
                    ["500", "Unexpected server-side error"],
                ],
            },
            {
                "heading": "Integration Recommendations",
                "bullets": [
                    "Validate request parameters.",
                    "Handle error responses explicitly.",
                    "Use reasonable timeouts.",
                    "Avoid logging authorization tokens.",
                    "Implement retry logic carefully for transient failures.",
                    "Respect access permissions and data classification."
                ],
            },
        ],
    },

    {
        "filename": "11_Customer_Support_SOP.pdf",
        "title": "Customer Support Standard Operating Procedure",
        "category": "Customer Success",
        "summary": (
            "A fictional process for receiving customer queries, "
            "categorizing tickets, resolving issues, and escalating defects."
        ),
        "sections": [
            {
                "heading": "Support Hours",
                "paragraphs": [
                    "The illustrative OrbitDesk support window is Monday "
                    "through Friday, 9:00 AM to 6:00 PM IST, excluding "
                    "the fictional organization's listed public holidays."
                ],
            },
            {
                "heading": "Ticket Categories",
                "table": [
                    ["Category", "Example"],
                    ["Account", "Login or access assistance"],
                    ["How-to", "Questions about product features"],
                    ["Bug", "Unexpected product behavior"],
                    ["Service", "Availability or performance concern"],
                    ["Billing", "Subscription or invoice question"],
                ],
            },
            {
                "heading": "Ticket Handling Process",
                "bullets": [
                    "Record the customer's issue and contact details in the approved support system.",
                    "Assign a suitable category.",
                    "Review the issue and request missing information.",
                    "Provide documented guidance when available.",
                    "Escalate reproducible defects to Engineering.",
                    "Record the resolution and close the ticket after confirmation."
                ],
            },
            {
                "heading": "Engineering Escalation",
                "paragraphs": [
                    "A ticket should be escalated when the issue appears to "
                    "be a product defect, affects multiple users, or requires "
                    "technical investigation beyond the support team's "
                    "approved scope."
                ],
            },
            {
                "heading": "Customer Communication",
                "paragraphs": [
                    "Support responses should be clear, respectful, and "
                    "specific. Employees should avoid promising a resolution "
                    "date before the responsible team has confirmed one."
                ],
            },
        ],
    },

    {
        "filename": "12_Project_Management_Guide.pdf",
        "title": "Project Management Guide",
        "category": "Project Operations",
        "summary": (
            "A fictional guide to project initiation, planning, ownership, "
            "communication, progress tracking, and project closure."
        ),
        "sections": [
            {
                "heading": "Project Initiation",
                "paragraphs": [
                    "A project begins with a documented problem statement, "
                    "expected outcome, scope, stakeholders, assumptions, "
                    "and an accountable project owner."
                ],
            },
            {
                "heading": "Planning Essentials",
                "bullets": [
                    "Define measurable objectives.",
                    "Identify deliverables and milestones.",
                    "Assign owners to work items.",
                    "Record dependencies and risks.",
                    "Agree on communication and review cadence."
                ],
            },
            {
                "heading": "Illustrative Project Roles",
                "table": [
                    ["Role", "Responsibility"],
                    ["Project Sponsor", "Provides direction and oversight"],
                    ["Project Manager", "Coordinates scope, schedule, and risks"],
                    ["Technical Lead", "Guides technical decisions"],
                    ["Contributor", "Completes assigned deliverables"],
                    ["Reviewer", "Validates agreed outputs"],
                ],
            },
            {
                "heading": "Progress Tracking",
                "paragraphs": [
                    "Project progress is tracked through assigned tasks, "
                    "milestones, and regular status updates. Blockers should "
                    "be recorded with an owner and a proposed next action."
                ],
            },
            {
                "heading": "Risk and Change Management",
                "paragraphs": [
                    "Potential risks are recorded with their likely impact, "
                    "probability, owner, and mitigation plan. Changes to "
                    "agreed scope should be reviewed for schedule, resource, "
                    "and quality implications before approval."
                ],
            },
            {
                "heading": "Project Closure",
                "bullets": [
                    "Confirm deliverables against acceptance criteria.",
                    "Record outstanding issues and ownership.",
                    "Publish relevant project documentation.",
                    "Capture lessons learned.",
                    "Obtain closure confirmation from the responsible stakeholders."
                ],
            },
        ],
    },
]


# GENERATE ALL DOCUMENTS

def main():
    print("\nNEXORA - Synthetic PDF Dataset Generator")
    print("=" * 48)

    for document in DOCUMENTS:
        create_pdf(**document)

    generated = list(OUTPUT_DIR.glob("*.pdf"))

    print("\n" + "=" * 48)
    print(f"Generation complete: {len(generated)} PDFs")
    print(f"Output directory: {OUTPUT_DIR.resolve()}")

    if len(generated) != 12:
        raise RuntimeError(
            f"Expected 12 PDFs, but found {len(generated)}."
        )

    print("Dataset validation: PASSED")


if __name__ == "__main__":
    main()
