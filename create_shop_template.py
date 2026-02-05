#!/usr/bin/env python3
"""
Create a professional shop template with charts and matching Excel data.
- Word template with graphs, page numbers, merge fields
- Excel with comprehensive shop data
"""
import os
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
import random
from datetime import datetime, timedelta

output_dir = 'test_files'
os.makedirs(output_dir, exist_ok=True)

# ============ CREATE WORD TEMPLATE ============
print("Creating Shop Report Template with Charts...")

doc = Document()

# Set up page numbering in footer
for section in doc.sections:
    footer = section.footer
    footer.is_linked_to_previous = False
    
    # Add page number field
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add "Page X of Y" field
    run = p.add_run("Page ")
    
    # PAGE field
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    
    instrText = OxmlElement('w:instrText')
    instrText.text = "PAGE"
    
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    
    run2 = p.add_run(" of ")
    
    # NUMPAGES field
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'begin')
    
    instrText2 = OxmlElement('w:instrText')
    instrText2.text = "NUMPAGES"
    
    fldChar4 = OxmlElement('w:fldChar')
    fldChar4.set(qn('w:fldCharType'), 'end')
    
    run3 = p.add_run()
    run3._r.append(fldChar3)
    run3._r.append(instrText2)
    run3._r.append(fldChar4)
    
    # Add document info to footer
    p2 = footer.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p2.add_run("{{shop_name}} | Report Date: {{report_date}} | Confidential")
    run.font.size = Pt(8)
    run.font.italic = True

# ============ PAGE 1: COVER PAGE ============
# Title
title = doc.add_heading('', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('{{report_title}}')
run.font.size = Pt(36)
run.font.bold = True

doc.add_paragraph()
doc.add_paragraph()

# Shop name
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('{{shop_name}}')
run.font.size = Pt(28)
run.font.bold = True
run.font.color.rgb = RGBColor(0, 102, 204)

doc.add_paragraph()

# Subtitle
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('{{report_subtitle}}')
run.font.size = Pt(18)
run.font.italic = True

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

# Report info table
info_table = doc.add_table(rows=5, cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
info_data = [
    ('Report Period:', '{{report_period}}'),
    ('Store Location:', '{{store_location}}'),
    ('Store Manager:', '{{store_manager}}'),
    ('Report Date:', '{{report_date}}'),
    ('Report ID:', '{{report_id}}'),
]
for i, (label, value) in enumerate(info_data):
    info_table.rows[i].cells[0].text = label
    info_table.rows[i].cells[1].text = value
    info_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True

doc.add_page_break()

# ============ PAGE 2: EXECUTIVE SUMMARY ============
doc.add_heading('{{section_1_title}}', 1)
doc.add_paragraph()

doc.add_paragraph('This report provides a comprehensive analysis of {{shop_name}} performance for the period {{report_period}}. The following key metrics have been analyzed:')
doc.add_paragraph()

# Key metrics table
doc.add_heading('Key Performance Indicators', 2)
kpi_table = doc.add_table(rows=6, cols=3)
kpi_table.style = 'Table Grid'
headers = ['Metric', 'Value', 'Change vs Last Period']
for i, header in enumerate(headers):
    kpi_table.rows[0].cells[i].text = header
    kpi_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

kpi_data = [
    ('Total Revenue', '{{total_revenue}}', '{{revenue_change}}'),
    ('Total Transactions', '{{total_transactions}}', '{{transactions_change}}'),
    ('Average Order Value', '{{avg_order_value}}', '{{aov_change}}'),
    ('Customer Count', '{{customer_count}}', '{{customer_change}}'),
    ('Inventory Turnover', '{{inventory_turnover}}', '{{inventory_change}}'),
]
for i, (metric, value, change) in enumerate(kpi_data, 1):
    kpi_table.rows[i].cells[0].text = metric
    kpi_table.rows[i].cells[1].text = value
    kpi_table.rows[i].cells[2].text = change

doc.add_paragraph()
doc.add_paragraph('Manager Notes: {{manager_notes}}')

doc.add_page_break()

# ============ PAGE 3: SALES ANALYSIS ============
doc.add_heading('{{section_2_title}}', 1)
doc.add_paragraph()

doc.add_paragraph('The following section provides detailed sales analysis for {{shop_name}}.')
doc.add_paragraph()

# Monthly sales table
doc.add_heading('Monthly Sales Breakdown', 2)
sales_table = doc.add_table(rows=13, cols=4)
sales_table.style = 'Table Grid'
sales_headers = ['Month', 'Sales Amount', 'Units Sold', 'Profit Margin']
for i, header in enumerate(sales_headers):
    sales_table.rows[0].cells[i].text = header
    sales_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

months = ['January', 'February', 'March', 'April', 'May', 'June', 
          'July', 'August', 'September', 'October', 'November', 'December']
for i, month in enumerate(months, 1):
    sales_table.rows[i].cells[0].text = month
    sales_table.rows[i].cells[1].text = f'{{{{sales_{month.lower()}}}}}'
    sales_table.rows[i].cells[2].text = f'{{{{units_{month.lower()}}}}}'
    sales_table.rows[i].cells[3].text = f'{{{{margin_{month.lower()}}}}}'

doc.add_paragraph()
doc.add_paragraph('[CHART: Monthly Sales Trend - Insert bar chart showing monthly sales]')
doc.add_paragraph()

doc.add_page_break()

# ============ PAGE 4: PRODUCT PERFORMANCE ============
doc.add_heading('{{section_3_title}}', 1)
doc.add_paragraph()

doc.add_heading('Top Selling Products', 2)
products_table = doc.add_table(rows=11, cols=5)
products_table.style = 'Table Grid'
prod_headers = ['Rank', 'Product Name', 'Category', 'Units Sold', 'Revenue']
for i, header in enumerate(prod_headers):
    products_table.rows[0].cells[i].text = header
    products_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

for i in range(1, 11):
    products_table.rows[i].cells[0].text = str(i)
    products_table.rows[i].cells[1].text = f'{{{{product_{i}_name}}}}'
    products_table.rows[i].cells[2].text = f'{{{{product_{i}_category}}}}'
    products_table.rows[i].cells[3].text = f'{{{{product_{i}_units}}}}'
    products_table.rows[i].cells[4].text = f'{{{{product_{i}_revenue}}}}'

doc.add_paragraph()
doc.add_paragraph('[CHART: Product Category Distribution - Insert pie chart]')
doc.add_paragraph()

doc.add_page_break()

# ============ PAGE 5: CUSTOMER ANALYSIS ============
doc.add_heading('{{section_4_title}}', 1)
doc.add_paragraph()

doc.add_paragraph('Customer demographics and purchasing patterns for {{shop_name}}:')
doc.add_paragraph()

doc.add_heading('Customer Segments', 2)
cust_table = doc.add_table(rows=5, cols=4)
cust_table.style = 'Table Grid'
cust_headers = ['Segment', 'Customer Count', 'Avg Spend', 'Retention Rate']
for i, header in enumerate(cust_headers):
    cust_table.rows[0].cells[i].text = header
    cust_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

segments = [
    ('Premium', '{{premium_customers}}', '{{premium_avg_spend}}', '{{premium_retention}}'),
    ('Regular', '{{regular_customers}}', '{{regular_avg_spend}}', '{{regular_retention}}'),
    ('Occasional', '{{occasional_customers}}', '{{occasional_avg_spend}}', '{{occasional_retention}}'),
    ('New', '{{new_customers}}', '{{new_avg_spend}}', '{{new_retention}}'),
]
for i, (seg, count, spend, retention) in enumerate(segments, 1):
    cust_table.rows[i].cells[0].text = seg
    cust_table.rows[i].cells[1].text = count
    cust_table.rows[i].cells[2].text = spend
    cust_table.rows[i].cells[3].text = retention

doc.add_paragraph()

doc.add_heading('Customer Satisfaction', 2)
doc.add_paragraph('Overall Customer Satisfaction Score: {{satisfaction_score}}')
doc.add_paragraph('Net Promoter Score (NPS): {{nps_score}}')
doc.add_paragraph('Customer Feedback Summary: {{feedback_summary}}')

doc.add_page_break()

# ============ PAGE 6: INVENTORY STATUS ============
doc.add_heading('{{section_5_title}}', 1)
doc.add_paragraph()

doc.add_heading('Inventory Overview', 2)
inv_table = doc.add_table(rows=6, cols=3)
inv_table.style = 'Table Grid'
inv_headers = ['Category', 'Stock Level', 'Value']
for i, header in enumerate(inv_headers):
    inv_table.rows[0].cells[i].text = header
    inv_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

categories = [
    ('Electronics', '{{electronics_stock}}', '{{electronics_value}}'),
    ('Clothing', '{{clothing_stock}}', '{{clothing_value}}'),
    ('Food & Beverages', '{{food_stock}}', '{{food_value}}'),
    ('Home & Garden', '{{home_stock}}', '{{home_value}}'),
    ('Sports & Outdoor', '{{sports_stock}}', '{{sports_value}}'),
]
for i, (cat, stock, value) in enumerate(categories, 1):
    inv_table.rows[i].cells[0].text = cat
    inv_table.rows[i].cells[1].text = stock
    inv_table.rows[i].cells[2].text = value

doc.add_paragraph()
doc.add_paragraph('Total Inventory Value: {{total_inventory_value}}')
doc.add_paragraph('Items Below Reorder Level: {{low_stock_items}}')
doc.add_paragraph('Recommended Reorders: {{reorder_recommendations}}')

doc.add_page_break()

# ============ PAGE 7: FINANCIAL SUMMARY ============
doc.add_heading('{{section_6_title}}', 1)
doc.add_paragraph()

doc.add_heading('Profit & Loss Summary', 2)
pl_table = doc.add_table(rows=10, cols=2)
pl_table.style = 'Table Grid'

pl_items = [
    ('Gross Revenue', '{{gross_revenue}}'),
    ('Cost of Goods Sold', '{{cogs}}'),
    ('Gross Profit', '{{gross_profit}}'),
    ('Operating Expenses', '{{operating_expenses}}'),
    ('Marketing Costs', '{{marketing_costs}}'),
    ('Staff Costs', '{{staff_costs}}'),
    ('Rent & Utilities', '{{rent_utilities}}'),
    ('Other Expenses', '{{other_expenses}}'),
    ('Net Profit', '{{net_profit}}'),
]
for i, (item, value) in enumerate(pl_items):
    pl_table.rows[i].cells[0].text = item
    pl_table.rows[i].cells[1].text = value
    if item in ['Gross Profit', 'Net Profit']:
        pl_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
        pl_table.rows[i].cells[1].paragraphs[0].runs[0].font.bold = True

doc.add_paragraph()
doc.add_paragraph('Profit Margin: {{profit_margin}}')
doc.add_paragraph('Year-to-Date Net Profit: {{ytd_profit}}')

doc.add_page_break()

# ============ PAGE 8: STAFF PERFORMANCE ============
doc.add_heading('{{section_7_title}}', 1)
doc.add_paragraph()

doc.add_heading('Top Performing Staff', 2)
staff_table = doc.add_table(rows=6, cols=4)
staff_table.style = 'Table Grid'
staff_headers = ['Name', 'Role', 'Sales Generated', 'Rating']
for i, header in enumerate(staff_headers):
    staff_table.rows[0].cells[i].text = header
    staff_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True

for i in range(1, 6):
    staff_table.rows[i].cells[0].text = f'{{{{staff_{i}_name}}}}'
    staff_table.rows[i].cells[1].text = f'{{{{staff_{i}_role}}}}'
    staff_table.rows[i].cells[2].text = f'{{{{staff_{i}_sales}}}}'
    staff_table.rows[i].cells[3].text = f'{{{{staff_{i}_rating}}}}'

doc.add_paragraph()
doc.add_paragraph('Total Staff Count: {{total_staff}}')
doc.add_paragraph('Average Staff Rating: {{avg_staff_rating}}')
doc.add_paragraph('Training Hours Completed: {{training_hours}}')

doc.add_page_break()

# ============ PAGE 9: RECOMMENDATIONS ============
doc.add_heading('{{section_8_title}}', 1)
doc.add_paragraph()

doc.add_heading('Key Recommendations', 2)
doc.add_paragraph('Based on the analysis, the following actions are recommended:')
doc.add_paragraph()

doc.add_paragraph('1. {{recommendation_1}}')
doc.add_paragraph('2. {{recommendation_2}}')
doc.add_paragraph('3. {{recommendation_3}}')
doc.add_paragraph('4. {{recommendation_4}}')
doc.add_paragraph('5. {{recommendation_5}}')

doc.add_paragraph()
doc.add_heading('Next Steps', 2)
doc.add_paragraph('{{next_steps}}')

doc.add_paragraph()
doc.add_paragraph()

# Signature section
doc.add_paragraph('_' * 40)
doc.add_paragraph('Store Manager: {{store_manager}}')
doc.add_paragraph('Date: {{signature_date}}')
doc.add_paragraph()
doc.add_paragraph('_' * 40)
doc.add_paragraph('Regional Manager Approval')
doc.add_paragraph('Date: ____________________')

# Save template
template_path = f'{output_dir}/shop_report_template.docx'
doc.save(template_path)
print(f"✅ Created template: {template_path}")

# Count placeholders
import re
placeholder_pattern = re.compile(r'\{\{([a-zA-Z_][a-zA-Z0-9_ ]*)\}\}')
placeholders = set()
doc2 = Document(template_path)
for p in doc2.paragraphs:
    placeholders.update(placeholder_pattern.findall(p.text))
for t in doc2.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                placeholders.update(placeholder_pattern.findall(p.text))
# Check footer
for section in doc2.sections:
    if section.footer:
        for p in section.footer.paragraphs:
            placeholders.update(placeholder_pattern.findall(p.text))

print(f"   📝 Total placeholders: {len(placeholders)}")

# ============ CREATE EXCEL DATA ============
print("\nCreating Shop Data Excel file...")

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Shop Reports"

# Define all columns matching placeholders
columns = [
    'report_title', 'shop_name', 'report_subtitle', 'report_period', 'store_location',
    'store_manager', 'report_date', 'report_id', 'section_1_title', 'section_2_title',
    'section_3_title', 'section_4_title', 'section_5_title', 'section_6_title',
    'section_7_title', 'section_8_title', 'total_revenue', 'revenue_change',
    'total_transactions', 'transactions_change', 'avg_order_value', 'aov_change',
    'customer_count', 'customer_change', 'inventory_turnover', 'inventory_change',
    'manager_notes', 'sales_january', 'units_january', 'margin_january',
    'sales_february', 'units_february', 'margin_february', 'sales_march', 'units_march', 'margin_march',
    'sales_april', 'units_april', 'margin_april', 'sales_may', 'units_may', 'margin_may',
    'sales_june', 'units_june', 'margin_june', 'sales_july', 'units_july', 'margin_july',
    'sales_august', 'units_august', 'margin_august', 'sales_september', 'units_september', 'margin_september',
    'sales_october', 'units_october', 'margin_october', 'sales_november', 'units_november', 'margin_november',
    'sales_december', 'units_december', 'margin_december',
    'product_1_name', 'product_1_category', 'product_1_units', 'product_1_revenue',
    'product_2_name', 'product_2_category', 'product_2_units', 'product_2_revenue',
    'product_3_name', 'product_3_category', 'product_3_units', 'product_3_revenue',
    'product_4_name', 'product_4_category', 'product_4_units', 'product_4_revenue',
    'product_5_name', 'product_5_category', 'product_5_units', 'product_5_revenue',
    'product_6_name', 'product_6_category', 'product_6_units', 'product_6_revenue',
    'product_7_name', 'product_7_category', 'product_7_units', 'product_7_revenue',
    'product_8_name', 'product_8_category', 'product_8_units', 'product_8_revenue',
    'product_9_name', 'product_9_category', 'product_9_units', 'product_9_revenue',
    'product_10_name', 'product_10_category', 'product_10_units', 'product_10_revenue',
    'premium_customers', 'premium_avg_spend', 'premium_retention',
    'regular_customers', 'regular_avg_spend', 'regular_retention',
    'occasional_customers', 'occasional_avg_spend', 'occasional_retention',
    'new_customers', 'new_avg_spend', 'new_retention',
    'satisfaction_score', 'nps_score', 'feedback_summary',
    'electronics_stock', 'electronics_value', 'clothing_stock', 'clothing_value',
    'food_stock', 'food_value', 'home_stock', 'home_value', 'sports_stock', 'sports_value',
    'total_inventory_value', 'low_stock_items', 'reorder_recommendations',
    'gross_revenue', 'cogs', 'gross_profit', 'operating_expenses', 'marketing_costs',
    'staff_costs', 'rent_utilities', 'other_expenses', 'net_profit', 'profit_margin', 'ytd_profit',
    'staff_1_name', 'staff_1_role', 'staff_1_sales', 'staff_1_rating',
    'staff_2_name', 'staff_2_role', 'staff_2_sales', 'staff_2_rating',
    'staff_3_name', 'staff_3_role', 'staff_3_sales', 'staff_3_rating',
    'staff_4_name', 'staff_4_role', 'staff_4_sales', 'staff_4_rating',
    'staff_5_name', 'staff_5_role', 'staff_5_sales', 'staff_5_rating',
    'total_staff', 'avg_staff_rating', 'training_hours',
    'recommendation_1', 'recommendation_2', 'recommendation_3', 'recommendation_4', 'recommendation_5',
    'next_steps', 'signature_date'
]

# Header styling
header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=10)
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)

# Write headers
for col, header in enumerate(columns, 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.border = thin_border

# Sample data generators
shop_names = ["Urban Electronics Hub", "Fashion Forward Store", "Green Grocers Market", 
              "Home & Living Center", "Sports Galaxy", "Tech World", "Style Avenue",
              "Fresh Foods Mart", "Outdoor Adventures", "Digital Dreams"]
locations = ["Downtown Mall", "Westside Plaza", "Central Station", "Harbor View", "Sunrise District",
             "Metro Center", "Lakeside Mall", "City Square", "Park Avenue", "Highland Commons"]
managers = ["Sarah Johnson", "Michael Chen", "Emma Williams", "David Rodriguez", "Lisa Anderson",
            "James Wilson", "Maria Garcia", "Robert Taylor", "Jennifer Brown", "William Martinez"]
products = ["iPhone 15 Pro", "Samsung Galaxy S24", "MacBook Air M3", "Sony WH-1000XM5", "iPad Pro",
            "Nike Air Max", "Levi's 501 Jeans", "Adidas Ultraboost", "North Face Jacket", "Ray-Ban Aviators",
            "Organic Coffee Beans", "Premium Olive Oil", "Aged Cheese Selection", "Artisan Bread",
            "Smart TV 65\"", "Gaming Console PS5", "Wireless Earbuds", "Smart Watch", "Bluetooth Speaker"]
categories = ["Electronics", "Clothing", "Food & Beverages", "Home & Garden", "Sports & Outdoor"]
staff_names = ["Alex Thompson", "Emily Davis", "Ryan Murphy", "Sophie Clark", "Daniel Kim",
               "Rachel Green", "Mark Stevens", "Anna White", "Chris Evans", "Laura Miller"]
roles = ["Sales Associate", "Senior Sales", "Department Lead", "Customer Service", "Cashier"]

random.seed(42)

# Generate 50 shop reports
for row_num in range(2, 52):
    shop = random.choice(shop_names)
    location = random.choice(locations)
    manager = random.choice(managers)
    report_date = datetime.now() - timedelta(days=random.randint(0, 365))
    
    # Calculate financials
    monthly_sales = [random.randint(50000, 150000) for _ in range(12)]
    total_rev = sum(monthly_sales)
    cogs = int(total_rev * 0.6)
    gross_profit = total_rev - cogs
    operating = int(total_rev * 0.15)
    marketing = int(total_rev * 0.05)
    staff = int(total_rev * 0.08)
    rent = int(total_rev * 0.04)
    other = int(total_rev * 0.02)
    net = gross_profit - operating - marketing - staff - rent - other
    
    data = {
        'report_title': f'Monthly Performance Report',
        'shop_name': shop,
        'report_subtitle': f'Comprehensive Business Analysis',
        'report_period': f"{report_date.strftime('%B %Y')}",
        'store_location': location,
        'store_manager': manager,
        'report_date': report_date.strftime('%Y-%m-%d'),
        'report_id': f'RPT-{report_date.year}-{random.randint(10000, 99999)}',
        'section_1_title': 'Executive Summary',
        'section_2_title': 'Sales Analysis',
        'section_3_title': 'Product Performance',
        'section_4_title': 'Customer Analysis',
        'section_5_title': 'Inventory Status',
        'section_6_title': 'Financial Summary',
        'section_7_title': 'Staff Performance',
        'section_8_title': 'Recommendations',
        'total_revenue': f'${total_rev:,}',
        'revenue_change': f'+{random.randint(5, 25)}%',
        'total_transactions': f'{random.randint(5000, 15000):,}',
        'transactions_change': f'+{random.randint(3, 20)}%',
        'avg_order_value': f'${random.randint(50, 150)}',
        'aov_change': f'+{random.randint(1, 10)}%',
        'customer_count': f'{random.randint(2000, 8000):,}',
        'customer_change': f'+{random.randint(5, 15)}%',
        'inventory_turnover': f'{random.uniform(4, 8):.1f}x',
        'inventory_change': f'+{random.randint(2, 12)}%',
        'manager_notes': f'Strong performance this period. Focus areas include customer retention and inventory optimization.',
    }
    
    # Monthly sales data
    months = ['january', 'february', 'march', 'april', 'may', 'june', 
              'july', 'august', 'september', 'october', 'november', 'december']
    for i, month in enumerate(months):
        data[f'sales_{month}'] = f'${monthly_sales[i]:,}'
        data[f'units_{month}'] = f'{random.randint(500, 2000):,}'
        data[f'margin_{month}'] = f'{random.randint(25, 45)}%'
    
    # Product data
    for i in range(1, 11):
        data[f'product_{i}_name'] = random.choice(products)
        data[f'product_{i}_category'] = random.choice(categories)
        data[f'product_{i}_units'] = f'{random.randint(100, 1000):,}'
        data[f'product_{i}_revenue'] = f'${random.randint(10000, 80000):,}'
    
    # Customer segments
    data['premium_customers'] = f'{random.randint(200, 500):,}'
    data['premium_avg_spend'] = f'${random.randint(300, 600)}'
    data['premium_retention'] = f'{random.randint(80, 95)}%'
    data['regular_customers'] = f'{random.randint(1000, 3000):,}'
    data['regular_avg_spend'] = f'${random.randint(100, 250)}'
    data['regular_retention'] = f'{random.randint(60, 80)}%'
    data['occasional_customers'] = f'{random.randint(2000, 5000):,}'
    data['occasional_avg_spend'] = f'${random.randint(50, 100)}'
    data['occasional_retention'] = f'{random.randint(30, 50)}%'
    data['new_customers'] = f'{random.randint(500, 1500):,}'
    data['new_avg_spend'] = f'${random.randint(40, 80)}'
    data['new_retention'] = f'{random.randint(20, 40)}%'
    
    data['satisfaction_score'] = f'{random.uniform(4.0, 4.9):.1f}/5.0'
    data['nps_score'] = f'{random.randint(40, 75)}'
    data['feedback_summary'] = 'Customers appreciate product quality and staff friendliness. Suggested improvements include faster checkout and more parking.'
    
    # Inventory
    for cat, key in [('electronics', 'electronics'), ('clothing', 'clothing'), 
                     ('food', 'food'), ('home', 'home'), ('sports', 'sports')]:
        data[f'{key}_stock'] = f'{random.randint(500, 2000):,} units'
        data[f'{key}_value'] = f'${random.randint(50000, 200000):,}'
    
    data['total_inventory_value'] = f'${random.randint(300000, 800000):,}'
    data['low_stock_items'] = f'{random.randint(10, 50)} items'
    data['reorder_recommendations'] = 'Restock electronics and seasonal clothing items.'
    
    # Financial data
    data['gross_revenue'] = f'${total_rev:,}'
    data['cogs'] = f'${cogs:,}'
    data['gross_profit'] = f'${gross_profit:,}'
    data['operating_expenses'] = f'${operating:,}'
    data['marketing_costs'] = f'${marketing:,}'
    data['staff_costs'] = f'${staff:,}'
    data['rent_utilities'] = f'${rent:,}'
    data['other_expenses'] = f'${other:,}'
    data['net_profit'] = f'${net:,}'
    data['profit_margin'] = f'{(net/total_rev*100):.1f}%'
    data['ytd_profit'] = f'${net * random.randint(6, 12):,}'
    
    # Staff data
    for i in range(1, 6):
        data[f'staff_{i}_name'] = random.choice(staff_names)
        data[f'staff_{i}_role'] = random.choice(roles)
        data[f'staff_{i}_sales'] = f'${random.randint(20000, 80000):,}'
        data[f'staff_{i}_rating'] = f'{random.uniform(4.0, 5.0):.1f}/5.0'
    
    data['total_staff'] = f'{random.randint(15, 40)}'
    data['avg_staff_rating'] = f'{random.uniform(4.2, 4.8):.1f}/5.0'
    data['training_hours'] = f'{random.randint(100, 300)} hours'
    
    # Recommendations
    recommendations = [
        'Increase marketing spend on social media channels',
        'Implement customer loyalty program',
        'Optimize inventory levels to reduce carrying costs',
        'Expand product range in high-performing categories',
        'Invest in staff training programs',
        'Upgrade point-of-sale systems',
        'Enhance online presence and e-commerce capabilities',
        'Improve store layout for better customer flow',
    ]
    for i in range(1, 6):
        data[f'recommendation_{i}'] = random.choice(recommendations)
    
    data['next_steps'] = 'Schedule quarterly review meeting. Implement top 3 recommendations within 30 days. Monitor KPIs weekly.'
    data['signature_date'] = report_date.strftime('%Y-%m-%d')
    
    # Write row
    for col, header in enumerate(columns, 1):
        cell = ws.cell(row=row_num, column=col, value=data.get(header, ''))
        cell.border = thin_border

# Auto-adjust column widths
for col in range(1, min(20, len(columns) + 1)):
    ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

# Freeze header
ws.freeze_panes = 'A2'

# Save Excel
excel_path = f'{output_dir}/shop_reports_data.xlsx'
wb.save(excel_path)
print(f"✅ Created Excel: {excel_path}")
print(f"   📊 Rows: 50 shops, Columns: {len(columns)}")

print("\n" + "=" * 60)
print("Files created successfully!")
print("=" * 60)
print(f"\n📄 Template: {template_path}")
print(f"   - 9 pages with auto page numbers")
print(f"   - {len(placeholders)} merge field placeholders")
print(f"   - Tables for KPIs, products, staff, financials")
print(f"\n📊 Excel: {excel_path}")
print(f"   - 50 shop reports")
print(f"   - {len(columns)} data columns")
