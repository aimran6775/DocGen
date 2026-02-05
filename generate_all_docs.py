#!/usr/bin/env python3
"""
Generate 400 customer documents (DOCX) directly to test_files folder.
No API, no permissions needed - pure Python.
"""
import os
import re
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from docx import Document
import openpyxl

print("=" * 60)
print("Generating 400 Customer Documents")
print("=" * 60)

# Load template and Excel
template_path = 'test_files/customer_agreement_template.docx'
excel_path = 'test_files/customers_400.xlsx'
output_dir = 'test_files/generated_docs'

os.makedirs(output_dir, exist_ok=True)

# Read Excel data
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
        row_data[header] = ws.cell(row=r, column=c).value
    rows.append(row_data)

print(f"  Rows: {len(rows)}")

# Generate documents
print(f"\nGenerating {len(rows)} documents to {output_dir}/...")

for i, row_data in enumerate(rows):
    # Get filename from first column (full_name)
    name_val = str(row_data.get('full_name', f'document_{i+1}'))
    safe_name = re.sub(r'[^\w\s-]', '', name_val).strip()
    safe_name = re.sub(r'[\s]+', '_', safe_name)
    
    filename = f"{safe_name}_{i+1}.docx"
    output_path = os.path.join(output_dir, filename)
    
    # Load fresh template
    doc = Document(template_path)
    
    # Replace placeholders in paragraphs
    for para in doc.paragraphs:
        text = para.text
        for key, value in row_data.items():
            placeholder = f"{{{{{key}}}}}"
            if placeholder in text:
                text = text.replace(placeholder, str(value) if value else '')
        if text != para.text:
            if para.runs:
                para.runs[0].text = text
                for run in para.runs[1:]:
                    run.text = ''
    
    # Replace in tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    text = para.text
                    for key, value in row_data.items():
                        placeholder = f"{{{{{key}}}}}"
                        if placeholder in text:
                            text = text.replace(placeholder, str(value) if value else '')
                    if text != para.text:
                        if para.runs:
                            para.runs[0].text = text
                            for run in para.runs[1:]:
                                run.text = ''
    
    # Save document
    doc.save(output_path)
    
    if (i + 1) % 50 == 0 or i == 0:
        print(f"  Generated {i+1}/{len(rows)}: {filename}")

print(f"\n✅ Done! Generated {len(rows)} documents")
print(f"📁 Location: {os.path.abspath(output_dir)}")

# List first few files
files = os.listdir(output_dir)
print(f"\nSample files:")
for f in sorted(files)[:10]:
    size = os.path.getsize(os.path.join(output_dir, f))
    print(f"  - {f} ({size:,} bytes)")
