#!/usr/bin/env python3
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
import random
from datetime import datetime

# Create Word document with 9 pages
doc = Document()

# Page 1: Cover Page
title = doc.add_heading('CUSTOMER SERVICE AGREEMENT', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
doc.add_paragraph('DocuFlow AI Corporation', style='Title').alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
doc.add_paragraph('Contract Reference: {{contract_id}}', style='Heading 2').alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
doc.add_paragraph('Prepared for:', style='Heading 3').alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('{{full_name}}', style='Title').alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('{{company_name}}', style='Subtitle').alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
doc.add_paragraph('Document Generated: {{generation_date}}').alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_page_break()

# Page 2: Customer Information
doc.add_heading('1. CUSTOMER INFORMATION', 1)
doc.add_paragraph()
table1 = doc.add_table(rows=8, cols=2)
table1.style = 'Table Grid'
data1 = [('Full Name:', '{{full_name}}'), ('Email:', '{{email}}'), ('Phone:', '{{phone}}'),
         ('Company:', '{{company_name}}'), ('Department:', '{{department}}'), ('Address:', '{{address}}'),
         ('City:', '{{city}}'), ('Account Type:', '{{account_type}}')]
for i, (label, value) in enumerate(data1):
    table1.rows[i].cells[0].text = label
    table1.rows[i].cells[1].text = value
doc.add_paragraph()
doc.add_paragraph('The customer identified above agrees to the terms and conditions set forth in this agreement.')
doc.add_page_break()

# Page 3: Service Terms
doc.add_heading('2. SERVICE TERMS AND CONDITIONS', 1)
doc.add_heading('2.1 Scope of Services', 2)
doc.add_paragraph('DocuFlow AI Corporation agrees to provide services to {{full_name}} of {{company_name}}:')
for item in ['Document automation and generation services', 'AI-powered data mapping and validation',
             'Template management and customization', 'Batch processing of up to {{monthly_limit}} documents per month']:
    doc.add_paragraph(item, style='List Bullet')
doc.add_heading('2.2 Service Level Agreement', 2)
doc.add_paragraph('Provider guarantees 99.9% uptime for all services.')
doc.add_heading('2.3 Data Security', 2)
doc.add_paragraph('All customer data is encrypted using AES-256 encryption. Provider maintains SOC 2 Type II compliance.')
doc.add_page_break()

# Page 4: Pricing
doc.add_heading('3. PRICING AND PAYMENT TERMS', 1)
doc.add_heading('3.1 Subscription Fee', 2)
table2 = doc.add_table(rows=4, cols=2)
table2.style = 'Table Grid'
for i, (l, v) in enumerate([('Plan:', '{{account_type}}'), ('Monthly Fee:', '${{monthly_fee}}'),
                            ('Annual Fee:', '${{annual_fee}}'), ('Contract Value:', '${{contract_value}}')]):
    table2.rows[i].cells[0].text = l
    table2.rows[i].cells[1].text = v
doc.add_heading('3.2 Payment Terms', 2)
doc.add_paragraph('Payment is due within 30 days. Late payments subject to 1.5% monthly interest.')
doc.add_page_break()

# Page 5: Usage
doc.add_heading('4. USAGE RIGHTS AND LIMITATIONS', 1)
doc.add_heading('4.1 License Grant', 2)
doc.add_paragraph('Provider grants Customer a non-exclusive license to use the DocuFlow AI platform.')
doc.add_heading('4.2 Usage Limits', 2)
table3 = doc.add_table(rows=4, cols=2)
table3.style = 'Table Grid'
for i, (l, v) in enumerate([('Documents/Month:', '{{monthly_limit}}'), ('Storage:', '{{storage_gb}} GB'),
                            ('API Calls/Day:', '{{api_limit}}'), ('User Seats:', '{{user_seats}}')]):
    table3.rows[i].cells[0].text = l
    table3.rows[i].cells[1].text = v
doc.add_heading('4.3 Prohibited Uses', 2)
doc.add_paragraph('Customer shall not resell services, reverse engineer the platform, or use for illegal purposes.')
doc.add_page_break()

# Page 6: Term
doc.add_heading('5. TERM AND TERMINATION', 1)
doc.add_heading('5.1 Contract Term', 2)
doc.add_paragraph('This agreement is effective from {{start_date}} for 12 months until {{end_date}}.')
doc.add_heading('5.2 Renewal', 2)
doc.add_paragraph('Agreement auto-renews unless 30 days notice is provided.')
doc.add_heading('5.3 Termination for Cause', 2)
doc.add_paragraph('Either party may terminate upon material breach not cured within 30 days.')
doc.add_heading('5.4 Effect of Termination', 2)
doc.add_paragraph('Customer data retained 30 days after termination, then permanently deleted.')
doc.add_page_break()

# Page 7: Confidentiality
doc.add_heading('6. CONFIDENTIALITY AND INTELLECTUAL PROPERTY', 1)
doc.add_heading('6.1 Confidential Information', 2)
doc.add_paragraph('Both parties agree to maintain confidentiality of proprietary information including business plans, customer lists, and technical specifications.')
doc.add_heading('6.2 Intellectual Property Rights', 2)
doc.add_paragraph('Provider retains all IP rights in the platform. Customer retains rights to their data.')
doc.add_heading('6.3 Feedback', 2)
doc.add_paragraph('Feedback provided by Customer becomes property of Provider.')
doc.add_page_break()

# Page 8: Liability
doc.add_heading('7. LIABILITY AND INDEMNIFICATION', 1)
doc.add_heading('7.1 Limitation of Liability', 2)
doc.add_paragraph('NEITHER PARTY SHALL BE LIABLE FOR INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES.')
doc.add_paragraph("Provider's total liability shall not exceed fees paid in the preceding 12 months.")
doc.add_heading('7.2 Indemnification', 2)
doc.add_paragraph('Each party agrees to indemnify the other from claims arising from:')
for item in ['Breach of agreement', 'Violation of laws', 'IP infringement', 'Negligence']:
    doc.add_paragraph(item, style='List Bullet')
doc.add_page_break()

# Page 9: Signatures
doc.add_heading('8. SIGNATURES AND ACCEPTANCE', 1)
doc.add_paragraph('By signing below, both parties agree to all terms of this Customer Service Agreement.')
doc.add_paragraph()
doc.add_heading('CUSTOMER:', 2)
doc.add_paragraph('Name: {{full_name}}')
doc.add_paragraph('Title: {{job_title}}')
doc.add_paragraph('Company: {{company_name}}')
doc.add_paragraph('Email: {{email}}')
doc.add_paragraph()
doc.add_paragraph('Signature: _________________________________')
doc.add_paragraph('Date: {{signature_date}}')
doc.add_paragraph()
doc.add_heading('DOCUFLOW AI CORPORATION:', 2)
doc.add_paragraph('Name: Sarah Mitchell')
doc.add_paragraph('Title: Vice President of Sales')
doc.add_paragraph()
doc.add_paragraph('Signature: _________________________________')
doc.add_paragraph('Date: {{signature_date}}')
doc.add_paragraph()
doc.add_paragraph('Contract ID: {{contract_id}}', style='Intense Quote')

doc.save('test_files/customer_agreement_template.docx')
print("✅ Word template created: customer_agreement_template.docx (9 pages)")

# Create Excel with 400 customers
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Customer Data"
headers = ['full_name', 'email', 'phone', 'company_name', 'department', 'account_type', 'monthly_fee', 'contract_value', 'start_date', 'city']
header_fill = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid')
header_font = Font(color='FFFFFF', bold=True)
for col, h in enumerate(headers, 1):
    c = ws.cell(row=1, column=col, value=h)
    c.fill = header_fill
    c.font = header_font
    c.alignment = Alignment(horizontal='center')

first_names = ['James','Mary','Robert','Patricia','John','Jennifer','Michael','Linda','David','Elizabeth','William','Barbara','Richard','Susan','Joseph','Jessica','Thomas','Sarah','Charles','Karen','Christopher','Lisa','Daniel','Nancy','Matthew','Betty','Anthony','Margaret','Mark','Sandra','Donald','Ashley','Steven','Kimberly','Paul','Emily','Andrew','Donna','Joshua','Michelle']
last_names = ['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis','Rodriguez','Martinez','Hernandez','Lopez','Gonzalez','Wilson','Anderson','Thomas','Taylor','Moore','Jackson','Martin','Lee','Perez','Thompson','White','Harris','Sanchez','Clark','Ramirez','Lewis','Robinson','Walker','Young','Allen','King','Wright','Scott','Torres','Nguyen','Hill','Flores']
companies = ['Acme Corp','GlobalTech Inc','Innovate Solutions','Premier Systems','NextGen Industries','Summit Enterprises','Apex Consulting','Velocity Partners','Fusion Analytics','Quantum Dynamics','Stellar Services','Pinnacle Group','Horizon Technologies','Atlas Industries','Vanguard Solutions','Eclipse Software','Momentum Labs','Synergy Corp','Catalyst Ventures','Paradigm Shift Inc']
departments = ['Sales','Marketing','Engineering','Finance','Operations','HR','Legal','IT','Customer Success','Product']
account_types = ['Basic','Professional','Enterprise','Premium']
cities = ['New York','Los Angeles','Chicago','Houston','Phoenix','Philadelphia','San Antonio','San Diego','Dallas','San Jose','Austin','Jacksonville','Fort Worth','Columbus','Charlotte','Seattle','Denver','Boston','Nashville','Portland','Miami','Atlanta','Las Vegas','Minneapolis']

for row in range(2, 402):
    first = random.choice(first_names)
    last = random.choice(last_names)
    acc_type = random.choice(account_types)
    monthly = {'Basic':99,'Professional':299,'Enterprise':799,'Premium':1499}[acc_type]
    ws.cell(row=row, column=1, value=f"{first} {last}")
    ws.cell(row=row, column=2, value=f"{first.lower()}.{last.lower()}{random.randint(1,999)}@{random.choice(['gmail.com','yahoo.com','outlook.com','company.com'])}")
    ws.cell(row=row, column=3, value=f"+1-{random.randint(200,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}")
    ws.cell(row=row, column=4, value=random.choice(companies))
    ws.cell(row=row, column=5, value=random.choice(departments))
    ws.cell(row=row, column=6, value=acc_type)
    ws.cell(row=row, column=7, value=monthly)
    ws.cell(row=row, column=8, value=monthly*12)
    ws.cell(row=row, column=9, value=datetime(2025, random.randint(1,12), random.randint(1,28)).strftime('%Y-%m-%d'))
    ws.cell(row=row, column=10, value=random.choice(cities))

for i, w in enumerate([20,35,18,25,18,15,12,15,12,15], 1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

wb.save('test_files/customers_400.xlsx')
print("✅ Excel file created: customers_400.xlsx (400 customers, 10 columns)")
print("\n📊 Columns: full_name, email, phone, company_name, department, account_type, monthly_fee, contract_value, start_date, city")
