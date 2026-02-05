#!/usr/bin/env python3
"""
Generate 400 customer documents as PDFs directly to test_files folder.
Uses fpdf2 for pure Python PDF generation - no permissions needed.
"""
import os
import re
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from fpdf import FPDF
import openpyxl

print("=" * 60)
print("Generating 400 Customer PDFs")
print("=" * 60)

# Load Excel data
excel_path = 'test_files/customers_400.xlsx'
output_dir = 'test_files/generated_pdfs'

os.makedirs(output_dir, exist_ok=True)

print("\nLoading Excel data...")
wb = openpyxl.load_workbook(excel_path)
ws = wb.active
headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
print(f"  Columns: {headers}")

# Get all rows
rows = []
for r in range(2, ws.max_row + 1):
    row_data = {}
    for c, header in enumerate(headers, 1):
        val = ws.cell(row=r, column=c).value
        row_data[header] = str(val) if val is not None else ""
    rows.append(row_data)

print(f"  Rows: {len(rows)}")


class CustomerPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 12)
        self.cell(0, 10, 'CUSTOMER SERVICE AGREEMENT', 0, 1, 'C')
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}} | Confidential', 0, 0, 'C')


def create_pdf(data: dict, output_path: str):
    """Create a multi-page PDF for a customer."""
    pdf = CustomerPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Page 1: Cover
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 24)
    pdf.ln(30)
    pdf.cell(0, 15, 'SERVICE AGREEMENT', 0, 1, 'C')
    pdf.ln(10)
    pdf.set_font('Helvetica', '', 14)
    pdf.cell(0, 10, 'BETWEEN', 0, 1, 'C')
    pdf.ln(5)
    pdf.set_font('Helvetica', 'B', 18)
    pdf.cell(0, 12, data.get('company_name', ''), 0, 1, 'C')
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 14)
    pdf.cell(0, 10, 'AND', 0, 1, 'C')
    pdf.ln(5)
    pdf.set_font('Helvetica', 'B', 18)
    pdf.cell(0, 12, data.get('full_name', ''), 0, 1, 'C')
    pdf.ln(20)
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, f"Contract ID: {data.get('contract_id', '')}", 0, 1, 'C')
    pdf.cell(0, 8, f"Effective: {data.get('start_date', '')} to {data.get('end_date', '')}", 0, 1, 'C')
    
    # Page 2: Customer Information
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 12, '1. CUSTOMER INFORMATION', 0, 1)
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 11)
    
    info_fields = [
        ('Full Name', 'full_name'),
        ('Email', 'email'),
        ('Phone', 'phone'),
        ('Company', 'company_name'),
        ('Department', 'department'),
        ('Job Title', 'job_title'),
        ('Address', 'address'),
        ('City', 'city'),
    ]
    
    for label, key in info_fields:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.cell(50, 8, f"{label}:", 0, 0)
        pdf.set_font('Helvetica', '', 11)
        pdf.cell(0, 8, data.get(key, ''), 0, 1)
    
    pdf.ln(10)
    pdf.set_font('Helvetica', '', 10)
    pdf.multi_cell(0, 6, 'The above information has been verified and confirmed by both parties as accurate and complete.')
    
    # Page 3: Account Details
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 12, '2. ACCOUNT DETAILS', 0, 1)
    pdf.ln(5)
    
    account_fields = [
        ('Account Type', 'account_type'),
        ('Monthly Fee', 'monthly_fee'),
        ('Annual Fee', 'annual_fee'),
        ('Contract Value', 'contract_value'),
        ('User Seats', 'user_seats'),
        ('Storage (GB)', 'storage_gb'),
        ('API Limit', 'api_limit'),
        ('Monthly Limit', 'monthly_limit'),
    ]
    
    for label, key in account_fields:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.cell(50, 8, f"{label}:", 0, 0)
        pdf.set_font('Helvetica', '', 11)
        pdf.cell(0, 8, str(data.get(key, '')), 0, 1)
    
    # Page 4-6: Terms and Conditions
    for page_num in range(3):
        pdf.add_page()
        pdf.set_font('Helvetica', 'B', 16)
        pdf.cell(0, 12, f'{3 + page_num}. TERMS AND CONDITIONS - SECTION {page_num + 1}', 0, 1)
        pdf.ln(5)
        pdf.set_font('Helvetica', '', 10)
        
        for i in range(1, 8):
            clause = f"{3 + page_num}.{i} This clause applies to {data.get('full_name', 'Customer')} "
            clause += f"representing {data.get('company_name', 'Company')} as {data.get('job_title', 'Employee')} "
            clause += f"of the {data.get('department', 'Department')} department. "
            clause += f"The {data.get('account_type', 'Standard')} account holder located in {data.get('city', 'City')} "
            clause += "agrees to comply with all terms set forth in this agreement. "
            clause += "Failure to comply may result in termination of services and forfeiture of prepaid fees."
            pdf.multi_cell(0, 5, clause)
            pdf.ln(3)
    
    # Page 7: Legal Provisions
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 12, '6. LEGAL PROVISIONS', 0, 1)
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 10)
    
    legal_text = f"""
INDEMNIFICATION: {data.get('full_name', '')} agrees to indemnify {data.get('company_name', '')} against any claims arising from the use of services under contract {data.get('contract_id', '')}.

LIABILITY: The total liability under this agreement shall not exceed the {data.get('contract_value', '')} paid by the customer for services during the contract period from {data.get('start_date', '')} to {data.get('end_date', '')}.

GOVERNING LAW: This agreement shall be governed by the laws of the jurisdiction where {data.get('city', '')} is located.

DISPUTE RESOLUTION: Any disputes shall first be subject to mediation before arbitration proceedings may be initiated.

CONFIDENTIALITY: All information exchanged under this agreement shall be treated as confidential and shall not be disclosed to third parties without written consent.

DATA PROTECTION: Customer data will be handled in accordance with applicable data protection regulations and the company's privacy policy.
    """
    pdf.multi_cell(0, 5, legal_text.strip())
    
    # Page 8: Financial Summary
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 12, '7. FINANCIAL SUMMARY', 0, 1)
    pdf.ln(5)
    
    # Table header
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_fill_color(66, 133, 244)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(80, 10, 'Description', 1, 0, 'C', True)
    pdf.cell(80, 10, 'Value', 1, 1, 'C', True)
    
    # Table rows
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 10)
    
    table_data = [
        ('Customer Name', data.get('full_name', '')),
        ('Company', data.get('company_name', '')),
        ('Account Type', data.get('account_type', '')),
        ('Monthly Payment', data.get('monthly_fee', '')),
        ('Annual Payment', data.get('annual_fee', '')),
        ('Total Contract Value', data.get('contract_value', '')),
        ('Contract Start', data.get('start_date', '')),
        ('Contract End', data.get('end_date', '')),
    ]
    
    for i, (desc, val) in enumerate(table_data):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(240, 240, 240)
        pdf.cell(80, 8, desc, 1, 0, 'L', fill)
        pdf.cell(80, 8, str(val), 1, 1, 'L', fill)
    
    pdf.ln(10)
    pdf.set_font('Helvetica', '', 10)
    pdf.cell(0, 8, f"Invoices will be sent to: {data.get('email', '')}", 0, 1)
    pdf.cell(0, 8, f"For billing inquiries, contact: {data.get('phone', '')}", 0, 1)
    
    # Page 9: Signature Page
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 12, '8. SIGNATURES', 0, 1)
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 11)
    pdf.multi_cell(0, 6, f"This agreement is entered into by the undersigned parties on {data.get('signature_date', '')}.")
    pdf.ln(15)
    
    # Client signature
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 8, 'CLIENT:', 0, 1)
    pdf.ln(15)
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, '_' * 50, 0, 1)
    pdf.cell(0, 8, f"Name: {data.get('full_name', '')}", 0, 1)
    pdf.cell(0, 8, f"Title: {data.get('job_title', '')}", 0, 1)
    pdf.cell(0, 8, f"Company: {data.get('company_name', '')}", 0, 1)
    pdf.cell(0, 8, f"Date: {data.get('signature_date', '')}", 0, 1)
    
    pdf.ln(15)
    
    # Provider signature
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 8, 'SERVICE PROVIDER:', 0, 1)
    pdf.ln(15)
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, '_' * 50, 0, 1)
    pdf.cell(0, 8, 'Name: ____________________', 0, 1)
    pdf.cell(0, 8, 'Title: ____________________', 0, 1)
    pdf.cell(0, 8, 'Date: ____________________', 0, 1)
    
    pdf.ln(20)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(0, 8, f"Contract ID: {data.get('contract_id', '')}", 0, 1, 'C')
    pdf.set_font('Helvetica', 'I', 9)
    pdf.cell(0, 8, 'This document contains confidential information.', 0, 1, 'C')
    
    # Save
    pdf.output(output_path)


# Generate PDFs
print(f"\nGenerating {len(rows)} PDFs to {output_dir}/...")

for i, row_data in enumerate(rows):
    # Get filename from first column (full_name)
    name_val = row_data.get('full_name', f'document_{i+1}')
    safe_name = re.sub(r'[^\w\s-]', '', name_val).strip()
    safe_name = re.sub(r'[\s]+', '_', safe_name)
    
    filename = f"{safe_name}_{i+1}.pdf"
    output_path = os.path.join(output_dir, filename)
    
    create_pdf(row_data, output_path)
    
    if (i + 1) % 50 == 0 or i == 0:
        print(f"  Generated {i+1}/{len(rows)}: {filename}")

print(f"\n✅ Done! Generated {len(rows)} PDFs")
print(f"📁 Location: {os.path.abspath(output_dir)}")

# List first few files
files = sorted(os.listdir(output_dir))
print(f"\nSample files:")
for f in files[:10]:
    size = os.path.getsize(os.path.join(output_dir, f))
    print(f"  - {f} ({size:,} bytes)")
