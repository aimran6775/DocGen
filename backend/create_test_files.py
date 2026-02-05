"""Create sample test files for DocuFlow AI."""
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import pandas as pd
import os

# Create test_files directory
os.makedirs("../test_files", exist_ok=True)

# Create sample Excel file
print("Creating sample Excel file...")
data = {
    'First Name': ['John', 'Jane', 'Robert', 'Emily', 'Michael'],
    'Last Name': ['Doe', 'Smith', 'Johnson', 'Williams', 'Brown'],
    'Email': ['john@example.com', 'jane@example.com', 'robert@example.com', 'emily@example.com', 'michael@example.com'],
    'Amount': [1500.00, 2350.50, 890.25, 4200.00, 1875.75],
    'Date': ['2026-01-15', '2026-01-20', '2026-02-01', '2026-02-10', '2026-02-04'],
    'Department': ['Sales', 'Engineering', 'Marketing', 'Engineering', 'Sales']
}
df = pd.DataFrame(data)
df.to_excel('../test_files/sample_data.xlsx', index=False)
print("✓ Created: test_files/sample_data.xlsx")

# Create sample Word template
print("Creating sample Word template...")
doc = Document()

# Add title
title = doc.add_heading('Employee Payment Confirmation', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Add date
date_para = doc.add_paragraph()
date_para.add_run('Date: {{Date}}')
date_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT

# Add body
doc.add_paragraph('')
doc.add_paragraph('Dear {{First Name}} {{Last Name}},')
doc.add_paragraph('')
doc.add_paragraph('This letter confirms that your payment has been processed successfully.')
doc.add_paragraph('')

# Add details
doc.add_paragraph('Payment Details:')
table = doc.add_table(rows=4, cols=2)
table.style = 'Table Grid'

rows = table.rows
rows[0].cells[0].text = 'Full Name'
rows[0].cells[1].text = '{{First Name}} {{Last Name}}'
rows[1].cells[0].text = 'Email'
rows[1].cells[1].text = '{{Email}}'
rows[2].cells[0].text = 'Department'
rows[2].cells[1].text = '{{Department}}'
rows[3].cells[0].text = 'Amount'
rows[3].cells[1].text = '${{Amount}}'

doc.add_paragraph('')
doc.add_paragraph('Thank you for your continued dedication to our organization.')
doc.add_paragraph('')
doc.add_paragraph('Best regards,')
doc.add_paragraph('Human Resources Department')

doc.save('../test_files/sample_template.docx')
print("✓ Created: test_files/sample_template.docx")

print("\n✅ Test files created successfully!")
print("You can now use these files in the DocuFlow AI application.")
