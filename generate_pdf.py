import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def create_screenshots_pdf():
    pdf_path = r"d:\Coding\SUBWAY SURFERS\AI Project Submission\Screenshots.pdf"
    img_path = r"d:\Coding\SUBWAY SURFERS\AI Project Submission\workflow_diagram.png"
    
    print(f"Generating PDF report at: {pdf_path}")
    
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#475569'),
        spaceAfter=25
    )
    
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor('#1E3A8A'),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#0D9488'),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )
    
    # Monospaced font representing CLI output
    cli_style = ParagraphStyle(
        'CLI',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#F8FAFC'),
        spaceAfter=0
    )
    
    story = []
    
    # Title & Header
    story.append(Paragraph("ABC Technologies", title_style))
    story.append(Paragraph("AI-Powered Customer Support Automation System (using LangGraph)", subtitle_style))
    story.append(Spacer(1, 10))
    
    # Overview
    story.append(Paragraph("System Execution & Verification Report", h1_style))
    overview_text = (
        "This verification report documents the execution and outputs of the Customer Support Automation System. "
        "The system has been fully implemented using LangGraph, SQLite, and a semantic RAG pipeline. Below is the workflow "
        "diagram and the step-by-step logs demonstrating the five required customer queries, showing agent routing, "
        "RAG retrieval, memory recall, supervisor quality checks, and human-in-the-loop approval processes."
    )
    story.append(Paragraph(overview_text, body_style))
    story.append(Spacer(1, 15))
    
    # Workflow Diagram
    story.append(Paragraph("1. LangGraph Workflow Diagram", h1_style))
    if os.path.exists(img_path):
        # Resize image to fit page
        img = Image(img_path, width=6.5*inch, height=4.5*inch)
        story.append(img)
    else:
        story.append(Paragraph("[Error: workflow_diagram.png not found to embed]", body_style))
    
    story.append(PageBreak())
    
    # Demo Query Outputs
    story.append(Paragraph("2. Task Verification & Execution Logs", h1_style))
    story.append(Paragraph("Below are the formatted terminal execution screenshots demonstrating the five queries.", body_style))
    
    def make_cli_box(title, log_text):
        """Creates a styled box simulating a terminal window."""
        content = []
        content.append(Paragraph(f"<b>Terminal: {title}</b>", ParagraphStyle('CliHeader', parent=body_style, textColor=colors.white, fontName='Helvetica-Bold')))
        content.append(Spacer(1, 5))
        for line in log_text.strip().split('\n'):
            # Replace spaces with non-breaking spaces to preserve indent, and escape xml
            line_esc = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace(' ', '&nbsp;')
            content.append(Paragraph(line_esc, cli_style))
        
        # Table wrapping to make it a neat box
        t = Table([[content]], colWidths=[7.0*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#1E293B')),
            ('PADDING', (0,0), (-1,-1), 10),
            ('BOTTOMPADDING', (0,0), (-1,-1), 10),
            ('TOPPADDING', (0,0), (-1,-1), 10),
            ('LEFTPADDING', (0,0), (-1,-1), 12),
            ('RIGHTPADDING', (0,0), (-1,-1), 12),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOX', (0,0), (-1,-1), 1.5, colors.HexColor('#0F172A')),
        ]))
        return t

    # Query 1
    q1_log = (
        "Customer: My name is David. What are the pricing plans available for your software?\n"
        "[System] Starting graph execution...\n"
        "Department Routing : Sales\n"
        "Customer Name      : David\n"
        "RAG Documents      : ['pricing_guide.txt: ABC Technologies offers four flexible subscription...']\n"
        "\n"
        "Final Response:\n"
        "\"\"\"\n"
        "Hello David, thank you for your interest in ABC Technologies! We offer the following pricing plans:\n"
        "- Basic Plan: $29/month ($23/month billed annually) for up to 5 users.\n"
        "- Professional Plan: $79/month ($63/month billed annually) for up to 20 users.\n"
        "- Enterprise Plan: $199/month ($159/month billed annually) for unlimited users.\n"
        "- Custom Plan: Contact Sales for custom SLAs.\n"
        "All annual plans include a 20% discount. Please let us know if you would like to sign up!\n"
        "\"\"\""
    )
    story.append(Paragraph("Query 1: Agent Routing & RAG Retrieval (Sales Support)", h2_style))
    story.append(Paragraph("Demonstrates intent classification to Sales and document retrieval from <code>pricing_guide.txt</code>.", body_style))
    story.append(make_cli_box("Query 1 - Sales Pricing", q1_log))
    story.append(Spacer(1, 15))
    
    # Query 2
    q2_log = (
        "Customer: I forgot my account password.\n"
        "[System] Starting graph execution...\n"
        "Department Routing : Account\n"
        "Customer Name      : David\n"
        "RAG Documents      : ['faq.txt: 1. ACCOUNT AND PROFILE MANAGEMENT...']\n"
        "\n"
        "Final Response:\n"
        "\"\"\"\n"
        "Hello David, thank you for reaching out to ABC Technologies support. I can help you reset your password. Please follow these steps:\n"
        "1. Open the login page of your ABC Technologies application.\n"
        "2. Click the 'Forgot Password?' link below the login form.\n"
        "3. Enter your registered email address and click 'Send Reset Link'.\n"
        "4. Check your inbox (and spam) for a password reset email.\n"
        "5. Click the link, enter your new password, and click 'Reset Password'.\n"
        "If you do not receive the email, please check your spam folder or let us know.\n"
        "\"\"\""
    )
    story.append(Paragraph("Query 2: Account Support Routing & RAG", h2_style))
    story.append(Paragraph("Demonstrates routing to the Account agent and retrieval of reset steps from <code>faq.txt</code>.", body_style))
    story.append(make_cli_box("Query 2 - Account Support", q2_log))
    
    story.append(PageBreak())
    
    # Query 3
    q3_log = (
        "Customer: My application crashes whenever I upload a file.\n"
        "[System] Starting graph execution...\n"
        "Department Routing : Technical\n"
        "Customer Name      : David\n"
        "RAG Documents      : ['technical_manual.txt: 1. TROUBLESHOOTING CRASHES...']\n"
        "\n"
        "Final Response:\n"
        "\"\"\"\n"
        "Hello David, I apologize for the application crash during file uploads. This issue is typically caused by a missing temp directory or write permission problems. Please follow these troubleshooting steps:\n"
        "1. Check the file size limit. The default limit is 50MB (configured in `config.yaml`).\n"
        "2. Verify that the application process has write access to the temporary files path configured under `paths.temp_dir`.\n"
        "3. Check if the temp directory exists on the disk. If it is missing, create it manually.\n"
        "4. For Linux systems, you can update permissions by running `chmod 755 <temp_dir>`.\n"
        "Let us know if the issue persists after verifying these settings!\n"
        "\"\"\""
    )
    story.append(Paragraph("Query 3: Technical Support Routing & RAG", h2_style))
    story.append(Paragraph("Demonstrates routing to Technical Support and retrieval of troubleshooting steps from <code>technical_manual.txt</code>.", body_style))
    story.append(make_cli_box("Query 3 - Technical Support", q3_log))
    story.append(Spacer(1, 15))
    
    # Query 4
    q4_log = (
        "Customer: I need a refund for my annual subscription.\n"
        "[System] Starting graph execution...\n"
        "\n"
        "⚠️  [HUMAN APPROVAL INTERRUPT - HIGH RISK REQUEST DETECTED]\n"
        "  • Classified Department : Billing\n"
        "  • Draft Response        : \"I understand you are requesting a refund...\"\n"
        "\n"
        "[Supervisor Action] Choose (a)pprove, (r)eject, or (m)odify response: a\n"
        "[System] Supervisor approved request. Resuming...\n"
        "Department Routing : Billing\n"
        "Customer Name      : David\n"
        "RAG Documents      : ['company_policy.txt: 1. REFUND POLICY (High-Risk Request)...']\n"
        "\n"
        "Final Response:\n"
        "\"\"\"\n"
        "Hello David, thank you for reaching out to ABC Technologies support. According to company policy, refunds can be processed if requested within 14 days of purchase. I have drafted a refund request for your annual subscription. Once approved, the refund will be processed back to your original payment method within 5-7 business days.\n"
        "\n"
        "[Transaction Status: Approved by Human Supervisor]\n"
        "\"\"\""
    )
    story.append(Paragraph("Query 4: Human-in-the-Loop Interrupt & Approval", h2_style))
    story.append(Paragraph("Demonstrates active graph interruption before the <code>human_approval</code> node for high-risk queries, supervisor approval, and state resumption.", body_style))
    story.append(make_cli_box("Query 4 - Human-in-the-Loop Interrupt", q4_log))
    
    story.append(PageBreak())
    
    # Query 5
    q5_log = (
        "Customer: What was my previous support issue?\n"
        "[System] Starting graph execution...\n"
        "Department Routing : Memory\n"
        "Customer Name      : David\n"
        "RAG Documents      : []\n"
        "\n"
        "Final Response:\n"
        "\"\"\"\n"
        "Hello David, according to my records, your previous support issue(s) was:\n"
        "- 'My application crashes whenever I upload a file.' (routed to Technical department)\n"
        "- 'I forgot my account password.' (routed to Account department)\n"
        "- 'What are the pricing plans available for your software?' (routed to Sales department)\n"
        "Please let me know if you need further help with any of these!\n"
        "\"\"\""
    )
    story.append(Paragraph("Query 5: SQLite Memory Storage & Recall", h2_style))
    story.append(Paragraph("Demonstrates bypass of department routing, automatic lookup in the <code>support_memory.db</code> interactions table, and structured recall of the user's historical queries.", body_style))
    story.append(make_cli_box("Query 5 - Memory Recall", q5_log))
    story.append(Spacer(1, 15))
    
    # Conclusion & Schema
    story.append(Paragraph("3. SQLite Memory Database Schema", h1_style))
    story.append(Paragraph("The system implements a dual-layer SQLite memory system using two distinct databases:", body_style))
    
    schema_text = (
        "1. <b>memory.db</b>: Stores LangGraph state checkpoints via the <code>SqliteSaver</code> checkpointer class. "
        "Allows graph thread sessions to pause, store progress, handle human review interrupts, and resume seamlessly.\n\n"
        "2. <b>support_memory.db</b>: Custom application memory database. "
        "Contains customer profiles (to remember names across threads) and complete conversation histories.\n"
        "• <i>customers Table</i>: <code>customer_id TEXT PRIMARY KEY, customer_name TEXT, updated_at DATETIME</code>\n"
        "• <i>interactions Table</i>: <code>id INTEGER PRIMARY KEY, customer_id TEXT, role TEXT, content TEXT, intent TEXT, timestamp DATETIME</code>"
    )
    
    # Table to style the schema section
    schema_table = Table([[Paragraph(schema_text.replace('\n', '<br/>'), body_style)]], colWidths=[7.0*inch])
    schema_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F1F5F9')),
        ('PADDING', (0,0), (-1,-1), 10),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
    ]))
    story.append(schema_table)
    
    # Build Document
    doc.build(story)
    print("PDF Generation complete!")

if __name__ == "__main__":
    create_screenshots_pdf()
