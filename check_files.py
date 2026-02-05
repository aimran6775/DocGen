#!/usr/bin/env python3
import os
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from docx import Document
import openpyxl
import re

# Check the 9-page template
print('=== 9-Page Template Placeholders ===')
doc = Document('test_files/customer_agreement_template.docx')
placeholders = set()
for p in doc.paragraphs:
    found = re.findall(r'\{\{(\w+)\}\}', p.text)
    placeholders.update(found)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            found = re.findall(r'\{\{(\w+)\}\}', cell.text)
            placeholders.update(found)
print(f'Placeholders: {sorted(placeholders)}')

print()
print('=== 400-Customer Excel Columns ===')
wb = openpyxl.load_workbook('test_files/customers_400.xlsx')
ws = wb.active
headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
print(f'Columns: {headers}')
print(f'First 3 rows sample:')
for r in range(1, 4):
    row_data = [ws.cell(row=r, column=c).value for c in range(1, 4)]
    print(f'  Row {r}: {row_data}')
