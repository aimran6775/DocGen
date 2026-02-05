#!/usr/bin/env python3
"""
Generate matching test files for DocuFlow AI:
- Excel with all columns matching template placeholders
- Word template with placeholders matching Excel columns
"""
import os
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import random
from datetime import datetime, timedelta

# Output directory
output_dir = 'test_files'
os.makedirs(output_dir, exist_ok=True)

# ========== Define all fields that match between template and Excel ==========
FIELDS = [
    'full_name',       # Will be used for PDF filename
    'email',
    'phone',
    'company_name',
    'department',
    'job_title',
    'address',
    'city',
    'account_type',
    'monthly_fee',
    'annual_fee',
    'contract_value',
    'start_date',
    'end_date',
    'signature_date',
    'user_seats',
    'storage_gb',
    'api_limit',
    'monthly_limit',
    'contract_id',
]

# Sample data generators
first_names = ['John', 'Sarah', 'Michael', 'Emma', 'David', 'Lisa', 'James', 'Jennifer', 'Robert', 'Maria',
               'William', 'Linda', 'Richard', 'Barbara', 'Joseph', 'Susan', 'Thomas', 'Jessica', 'Charles', 'Nancy']
last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
              'Anderson', 'Taylor', 'Thomas', 'Moore', 'Jackson', 'Martin', 'Lee', 'Thompson', 'White', 'Harris']
companies = ['Acme Corp', 'TechVision Inc', 'Global Solutions', 'Innovation Labs', 'DataDrive LLC', 
             'CloudFirst Systems', 'NextGen Tech', 'FuturePath Corp', 'SmartWare Solutions', 'Digital Dynamics']
departments = ['Engineering', 'Marketing', 'Sales', 'HR', 'Finance', 'Operations', 'IT', 'Legal', 'Product', 'Support']
job_titles = ['Manager', 'Director', 'VP', 'Engineer', 'Analyst', 'Coordinator', 'Specialist', 'Lead', 'Executive', 'Consultant']
cities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'Austin']
account_types = ['Basic', 'Professional', 'Enterprise', 'Premium']
account_pricing = {'Basic': (99, 1188), 'Professional': (199, 2388), 'Enterprise': (499, 5988), 'Premium': (999, 11988)}


def generate_customer_data(index: int) -> dict:
    """Generate a single customer's data."""
    first = random.choice(first_names)
    last = random.choice(last_names)
    full_name = f"{first} {last}"
    company = random.choice(companies)
    account = random.choice(account_types)
    monthly, annual = account_pricing[account]
    
    start = datetime.now() - timedelta(days=random.randint(1, 365))
    end = start + timedelta(days=365)
    signature = start - timedelta(days=random.randint(1, 30))
    
    return {
        'full_name': full_name,
        'email': f"{first.lower()}.{last.lower()}{random.randint(1,999)}@{company.lower().replace(' ', '')}.com",
        'phone': f"+1-{random.randint(200,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}",
        'company_name': company,
        'department': random.choice(departments),
        'job_title': random.choice(job_titles),
        'address': f"{random.randint(100,9999)} {random.choice(['Main', 'Oak', 'Pine', 'Elm', 'Maple'])} Street",
        'city': random.choice(cities),
        'account_type': account,
        'monthly_fee': f"${monthly}",
        'annual_fee': f"${annual}",
        'contract_value': f"${random.randint(10000, 100000):,}",
        'start_date': start.strftime('%Y-%m-%d'),
        'end_date': end.strftime('%Y-%m-%d'),
        'signature_date': signature.strftime('%Y-%m-%d'),
        'user_seats': random.randint(5, 100),
        'storage_gb': random.choice([50, 100, 250, 500, 1000]),
        'api_limit': random.choice([1000, 5000, 10000, 50000, 100000]),
        'monthly_limit': random.choice([10000, 50000, 100000, 500000]),
        'contract_id': f"CTR-{datetime.now().year}-{random.randint(10000, 99999)}",
    }


# ========== Generate Excel file ==========
print("Creating Excel file with 400 customers...")
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Customers"

# Header styling
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=11)
thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# Write headers
for col, field in enumerate(FIELDS, 1):
    cell = ws.cell(row=1, column=col, value=field)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center')
    cell.border = thin_border

# Write 400 rows of data
random.seed(42)
for row_idx in range(2, 402):  # 400 customers
    data = generate_customer_data(row_idx - 1)
    for col, field in enumerate(FIELDS, 1):
        cell = ws.cell(row=row_idx, column=col, value=data[field])
        cell.border = thin_border

# Auto-adjust column widths
for col in range(1, len(FIELDS) + 1):
    max_len = max(len(str(ws.cell(row=r, column=col).value or '')) for r in range(1, min(50, 402)))
    ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = min(max_len + 2, 30)

# Freeze header row
ws.freeze_panes = 'A2'

excel_path = f'{output_dir}/customers_400.xlsx'
wb.save(excel_path)
print(f"✅ Created {excel_path} with {len(FIELDS)} columns, 400 rows")


# ========== Generate 9-page Word template ==========
print("Creating 9-page Word template with matching placeholders...")
doc = Document()

# Page 1: Cover/Title Page
title = doc.add_heading('CUSTOMER SERVICE AGREEMENT', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('AGREEMENT BETWEEN')
run.bold = True
run.font.size = Pt(14)
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('{{company_name}}')
run.bold = True
run.font.size = Pt(18)
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('AND')
run.font.size = Pt(12)
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('{{full_name}}')
run.bold = True
run.font.size = Pt(18)
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph(f'Contract ID: {{{{contract_id}}}}')
doc.add_paragraph(f'Effective Date: {{{{start_date}}}}')
doc.add_paragraph(f'Expiration Date: {{{{end_date}}}}')
doc.add_page_break()

# Page 2: Customer Information
doc.add_heading('1. CUSTOMER INFORMATION', 1)
doc.add_paragraph()
table = doc.add_table(rows=8, cols=2)
table.style = 'Table Grid'
info_fields = [
    ('Full Name', '{{full_name}}'),
    ('Email', '{{email}}'),
    ('Phone', '{{phone}}'),
    ('Company', '{{company_name}}'),
    ('Department', '{{department}}'),
    ('Job Title', '{{job_title}}'),
    ('Address', '{{address}}'),
    ('City', '{{city}}'),
]
for i, (label, value) in enumerate(info_fields):
    table.rows[i].cells[0].text = label
    table.rows[i].cells[1].text = value
doc.add_paragraph()
doc.add_paragraph('The above information has been verified and confirmed by both parties.')
doc.add_page_break()

# Page 3: Service Level Agreement
doc.add_heading('2. SERVICE LEVEL AGREEMENT', 1)
doc.add_paragraph()
doc.add_paragraph(f'This Service Level Agreement ("SLA") is entered into by {{{{company_name}}}} '
                  f'on behalf of {{{{full_name}}}}, holding the position of {{{{job_title}}}} '
                  f'in the {{{{department}}}} department.')
doc.add_paragraph()
doc.add_heading('Account Details', 2)
table = doc.add_table(rows=5, cols=2)
table.style = 'Table Grid'
account_info = [
    ('Account Type', '{{account_type}}'),
    ('Monthly Fee', '{{monthly_fee}}'),
    ('Annual Fee', '{{annual_fee}}'),
    ('Contract Value', '{{contract_value}}'),
    ('Contract ID', '{{contract_id}}'),
]
for i, (label, value) in enumerate(account_info):
    table.rows[i].cells[0].text = label
    table.rows[i].cells[1].text = value
doc.add_paragraph()
doc.add_paragraph('Payment is due within 30 days of invoice date. Late payments may incur additional fees.')
doc.add_page_break()

# Page 4: Resource Allocation
doc.add_heading('3. RESOURCE ALLOCATION', 1)
doc.add_paragraph()
doc.add_paragraph(f'The following resources are allocated to {{{{full_name}}}} under this agreement:')
doc.add_paragraph()
table = doc.add_table(rows=4, cols=2)
table.style = 'Table Grid'
resource_info = [
    ('User Seats', '{{user_seats}}'),
    ('Storage (GB)', '{{storage_gb}}'),
    ('API Rate Limit', '{{api_limit}}'),
    ('Monthly Transaction Limit', '{{monthly_limit}}'),
]
for i, (label, value) in enumerate(resource_info):
    table.rows[i].cells[0].text = label
    table.rows[i].cells[1].text = value
doc.add_paragraph()
doc.add_paragraph('Resources may be adjusted with written notice and may affect pricing.')
doc.add_page_break()

# Page 5: Terms and Conditions
doc.add_heading('4. TERMS AND CONDITIONS', 1)
doc.add_paragraph()
for i in range(1, 11):
    doc.add_paragraph(f'4.{i} This is term number {i} of the agreement between {{{{company_name}}}} and {{{{full_name}}}}. '
                      f'These terms apply to the {{{{account_type}}}} account holder located in {{{{city}}}}.')
doc.add_paragraph()
doc.add_paragraph(f'All communications regarding this agreement should be directed to {{{{email}}}} or {{{{phone}}}}.')
doc.add_page_break()

# Page 6: Legal Terms
doc.add_heading('5. LEGAL PROVISIONS', 1)
doc.add_paragraph()
doc.add_paragraph(f'5.1 INDEMNIFICATION: {{{{full_name}}}} agrees to indemnify {{{{company_name}}}} against any claims '
                  f'arising from the use of services under contract {{{{contract_id}}}}.')
doc.add_paragraph()
doc.add_paragraph(f'5.2 LIABILITY: The total liability under this agreement shall not exceed the {{{{contract_value}}}} '
                  f'paid by the customer for services during the term period from {{{{start_date}}}} to {{{{end_date}}}}.')
doc.add_paragraph()
doc.add_paragraph(f'5.3 GOVERNING LAW: This agreement shall be governed by the laws of the state where {{{{city}}}} is located.')
doc.add_paragraph()
for i in range(4, 10):
    doc.add_paragraph(f'5.{i} Additional legal clause number {i} applies to {{{{full_name}}}} as the {{{{job_title}}}} of the {{{{department}}}} department.')
doc.add_page_break()

# Page 7: Support and Maintenance
doc.add_heading('6. SUPPORT AND MAINTENANCE', 1)
doc.add_paragraph()
doc.add_paragraph(f'Support for {{{{account_type}}}} account holders includes:')
doc.add_paragraph()
doc.add_paragraph('• 24/7 Email Support at: {{email}}')
doc.add_paragraph('• Phone Support at: {{phone}}')
doc.add_paragraph('• Up to {{user_seats}} authorized support contacts')
doc.add_paragraph('• {{storage_gb}} GB of backup storage')
doc.add_paragraph('• {{api_limit}} API calls for support automation')
doc.add_paragraph()
doc.add_paragraph(f'{{{{full_name}}}} located at {{{{address}}}}, {{{{city}}}} can contact support via email or phone.')
doc.add_paragraph()
doc.add_paragraph('Response times vary based on account type and issue severity.')
doc.add_page_break()

# Page 8: Financial Terms
doc.add_heading('7. FINANCIAL TERMS', 1)
doc.add_paragraph()
doc.add_paragraph(f'This section outlines the financial obligations of {{{{full_name}}}} representing {{{{company_name}}}}:')
doc.add_paragraph()
table = doc.add_table(rows=7, cols=2)
table.style = 'Table Grid'
financial_info = [
    ('Customer', '{{full_name}}'),
    ('Company', '{{company_name}}'),
    ('Account Type', '{{account_type}}'),
    ('Monthly Payment', '{{monthly_fee}}'),
    ('Annual Payment', '{{annual_fee}}'),
    ('Total Contract Value', '{{contract_value}}'),
    ('Contract Period', '{{start_date}} to {{end_date}}'),
]
for i, (label, value) in enumerate(financial_info):
    table.rows[i].cells[0].text = label
    table.rows[i].cells[1].text = value
doc.add_paragraph()
doc.add_paragraph(f'Invoices will be sent to {{{{email}}}} on the 1st of each month.')
doc.add_paragraph(f'For billing inquiries, please contact {{{{phone}}}}.')
doc.add_page_break()

# Page 9: Signature Page
doc.add_heading('8. SIGNATURES', 1)
doc.add_paragraph()
doc.add_paragraph(f'This agreement is entered into by the undersigned parties on {{{{signature_date}}}}.')
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph('CLIENT:')
doc.add_paragraph()
doc.add_paragraph('_' * 50)
doc.add_paragraph('Name: {{full_name}}')
doc.add_paragraph('Title: {{job_title}}')
doc.add_paragraph('Company: {{company_name}}')
doc.add_paragraph('Department: {{department}}')
doc.add_paragraph('Date: {{signature_date}}')
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph('SERVICE PROVIDER:')
doc.add_paragraph()
doc.add_paragraph('_' * 50)
doc.add_paragraph('Name: ____________________')
doc.add_paragraph('Title: ____________________')
doc.add_paragraph('Date: ____________________')
doc.add_paragraph()
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run(f'Contract ID: {{{{contract_id}}}}')
run.bold = True
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('This document contains confidential information.')
run.italic = True

template_path = f'{output_dir}/customer_agreement_template.docx'
doc.save(template_path)

# Count placeholders
import re
placeholder_set = set()
for p in doc.paragraphs:
    placeholder_set.update(re.findall(r'\{\{(\w+)\}\}', p.text))
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            placeholder_set.update(re.findall(r'\{\{(\w+)\}\}', cell.text))

print(f"✅ Created {template_path} with 9 pages and {len(placeholder_set)} unique placeholders")
print(f"   Placeholders: {sorted(placeholder_set)}")

# Verify all placeholders match Excel columns
missing = placeholder_set - set(FIELDS)
extra = set(FIELDS) - placeholder_set
if missing:
    print(f"⚠️  Placeholders not in Excel: {missing}")
if extra:
    print(f"ℹ️  Excel columns not in template: {extra}")
if not missing and not extra:
    print("✅ All placeholders match Excel columns perfectly!")
