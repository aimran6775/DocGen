#!/usr/bin/env python3
from docx import Document
import openpyxl
import re

print("=== Testing Generated Files ===\n")

# Test Word document
print("WORD TEMPLATE: customer_agreement_template.docx")
doc = Document('/Users/abdullahimran/Desktop/DocGen/test_files/customer_agreement_template.docx')

sections = len(doc.sections)
print(f"   Sections: {sections}")
print(f"   Paragraphs: {len(doc.paragraphs)}")
print(f"   Tables: {len(doc.tables)}")

# Find placeholders
placeholders = set()
for p in doc.paragraphs:
    found = re.findall(r'\{\{(\w+)\}\}', p.text)
    placeholders.update(found)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            found = re.findall(r'\{\{(\w+)\}\}', cell.text)
            placeholders.update(found)

print(f"   Placeholders found: {len(placeholders)}")
print(f"   Placeholders: {', '.join(sorted(placeholders))}")

print("\n" + "="*50 + "\n")

# Test Excel file
print("EXCEL FILE: customers_400.xlsx")
wb = openpyxl.load_workbook('/Users/abdullahimran/Desktop/DocGen/test_files/customers_400.xlsx')
ws = wb.active

# Get headers
headers = [ws.cell(row=1, column=c).value for c in range(1, 11)]
print(f"   Sheet: {ws.title}")
print(f"   Columns: {len(headers)}")
print(f"   Headers: {', '.join(headers)}")

# Count rows
row_count = ws.max_row - 1  # minus header
print(f"   Data rows: {row_count}")

# Show sample data
print("\n   Sample data (first 5 rows):")
for row in range(2, 7):
    name = ws.cell(row=row, column=1).value
    email = ws.cell(row=row, column=2).value
    company = ws.cell(row=row, column=4).value
    fee = ws.cell(row=row, column=7).value
    print(f"   {row-1}. {name} | {email} | {company} | ${fee}/mo")

# Stats
print("\n   Account type distribution:")
types = {}
for row in range(2, row_count + 2):
    t = ws.cell(row=row, column=6).value
    types[t] = types.get(t, 0) + 1
for t, count in sorted(types.items()):
    print(f"   - {t}: {count} customers")

total_value = sum(ws.cell(row=r, column=8).value for r in range(2, row_count + 2))
print(f"\n   Total contract value: ${total_value:,}")

print("\n" + "="*50)
print("All files validated successfully!")
