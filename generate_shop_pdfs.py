#!/usr/bin/env python3
"""
Generate 50 Shop Report PDFs with charts.
Uses the shop_reports_data.xlsx to create professional multi-page reports.
"""
import os
import re
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from fpdf import FPDF
import openpyxl

print("=" * 60)
print("Generating 50 Shop Report PDFs")
print("=" * 60)

# Load Excel data
excel_path = 'test_files/shop_reports_data.xlsx'
output_dir = 'test_files/shop_pdfs'

os.makedirs(output_dir, exist_ok=True)

print("\nLoading Excel data...")
wb = openpyxl.load_workbook(excel_path)
ws = wb.active
headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]

# Get all rows
rows = []
for r in range(2, ws.max_row + 1):
    row_data = {}
    for c, header in enumerate(headers, 1):
        val = ws.cell(row=r, column=c).value
        row_data[header] = str(val) if val is not None else ""
    rows.append(row_data)

print(f"  Shops: {len(rows)}")


class ShopReportPDF(FPDF):
    def __init__(self, shop_name, report_date):
        super().__init__()
        self.shop_name = shop_name
        self.report_date = report_date
    
    def header(self):
        if self.page_no() > 1:
            self.set_font('Helvetica', 'B', 10)
            self.set_text_color(0, 102, 204)
            self.cell(0, 8, self.shop_name, 0, 0, 'L')
            self.cell(0, 8, 'Performance Report', 0, 1, 'R')
            self.set_draw_color(0, 102, 204)
            self.line(10, 15, 200, 15)
            self.ln(5)
    
    def footer(self):
        self.set_y(-20)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 5, f'{self.shop_name} | Report Date: {self.report_date} | Confidential', 0, 1, 'C')
        self.set_font('Helvetica', '', 9)
        self.cell(0, 5, f'Page {self.page_no()} of {{nb}}', 0, 0, 'C')
    
    def section_title(self, title):
        self.set_font('Helvetica', 'B', 16)
        self.set_text_color(0, 51, 102)
        self.cell(0, 12, title, 0, 1)
        self.set_text_color(0, 0, 0)
        self.ln(3)
    
    def sub_title(self, title):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(0, 102, 204)
        self.cell(0, 10, title, 0, 1)
        self.set_text_color(0, 0, 0)
    
    def add_kpi_box(self, label, value, change, x, y, w=45):
        self.set_xy(x, y)
        self.set_fill_color(240, 248, 255)
        self.set_draw_color(0, 102, 204)
        self.rect(x, y, w, 25, 'DF')
        self.set_xy(x + 2, y + 2)
        self.set_font('Helvetica', '', 8)
        self.set_text_color(100, 100, 100)
        self.cell(w - 4, 5, label, 0, 2)
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(0, 51, 102)
        self.cell(w - 4, 8, value, 0, 2)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(0, 150, 0)
        self.cell(w - 4, 5, change, 0, 0)
        self.set_text_color(0, 0, 0)
    
    def draw_bar_chart(self, x, y, data, labels, title, w=180, h=50):
        """Draw a simple bar chart."""
        self.set_xy(x, y)
        self.set_font('Helvetica', 'B', 10)
        self.cell(w, 8, title, 0, 1, 'C')
        
        if not data:
            return
        
        max_val = max(data) if data else 1
        bar_width = (w - 20) / len(data)
        
        for i, val in enumerate(data):
            bar_height = (val / max_val) * (h - 15)
            bar_x = x + 10 + i * bar_width
            bar_y = y + h - bar_height
            
            # Bar
            self.set_fill_color(66, 133, 244)
            self.rect(bar_x + 2, bar_y, bar_width - 4, bar_height, 'F')
            
            # Label
            self.set_xy(bar_x, y + h + 2)
            self.set_font('Helvetica', '', 6)
            self.cell(bar_width, 4, labels[i][:3], 0, 0, 'C')
    
    def draw_pie_chart_legend(self, x, y, data, labels, title, w=90):
        """Draw a pie chart legend (actual pie requires more complex drawing)."""
        self.set_xy(x, y)
        self.set_font('Helvetica', 'B', 10)
        self.cell(w, 8, title, 0, 1)
        
        colors = [(66, 133, 244), (234, 67, 53), (251, 188, 5), (52, 168, 83), (153, 102, 255)]
        
        for i, (label, val) in enumerate(zip(labels, data)):
            self.set_xy(x, y + 12 + i * 8)
            r, g, b = colors[i % len(colors)]
            self.set_fill_color(r, g, b)
            self.rect(x, y + 12 + i * 8, 5, 5, 'F')
            self.set_xy(x + 8, y + 11 + i * 8)
            self.set_font('Helvetica', '', 9)
            self.cell(w - 10, 6, f'{label}: {val}', 0, 0)


def create_shop_report(data: dict, output_path: str):
    """Create a comprehensive shop report PDF."""
    pdf = ShopReportPDF(data.get('shop_name', ''), data.get('report_date', ''))
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=25)
    
    # ============ PAGE 1: COVER ============
    pdf.add_page()
    pdf.ln(30)
    
    # Main title
    pdf.set_font('Helvetica', 'B', 32)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 15, data.get('report_title', 'Performance Report'), 0, 1, 'C')
    
    pdf.ln(10)
    
    # Shop name
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 15, data.get('shop_name', ''), 0, 1, 'C')
    
    pdf.ln(5)
    
    # Subtitle
    pdf.set_font('Helvetica', 'I', 16)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, data.get('report_subtitle', ''), 0, 1, 'C')
    
    pdf.ln(20)
    
    # Info box
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 11)
    
    info_items = [
        ('Report Period', data.get('report_period', '')),
        ('Store Location', data.get('store_location', '')),
        ('Store Manager', data.get('store_manager', '')),
        ('Report Date', data.get('report_date', '')),
        ('Report ID', data.get('report_id', '')),
    ]
    
    box_x = 50
    box_y = pdf.get_y()
    pdf.set_fill_color(248, 249, 250)
    pdf.rect(box_x, box_y, 110, 60, 'F')
    
    for i, (label, value) in enumerate(info_items):
        pdf.set_xy(box_x + 5, box_y + 5 + i * 10)
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(45, 8, f'{label}:', 0, 0)
        pdf.set_font('Helvetica', '', 10)
        pdf.cell(55, 8, value, 0, 0)
    
    # ============ PAGE 2: EXECUTIVE SUMMARY ============
    pdf.add_page()
    pdf.section_title(data.get('section_1_title', 'Executive Summary'))
    
    pdf.set_font('Helvetica', '', 11)
    pdf.multi_cell(0, 6, f"This report provides a comprehensive analysis of {data.get('shop_name', '')} performance for the period {data.get('report_period', '')}.")
    pdf.ln(8)
    
    # KPI boxes
    kpis = [
        ('Total Revenue', data.get('total_revenue', ''), data.get('revenue_change', '')),
        ('Transactions', data.get('total_transactions', ''), data.get('transactions_change', '')),
        ('Avg Order Value', data.get('avg_order_value', ''), data.get('aov_change', '')),
        ('Customer Count', data.get('customer_count', ''), data.get('customer_change', '')),
    ]
    
    start_y = pdf.get_y()
    for i, (label, value, change) in enumerate(kpis):
        pdf.add_kpi_box(label, value, change, 10 + i * 48, start_y)
    
    pdf.set_y(start_y + 35)
    
    pdf.sub_title('Key Performance Indicators')
    
    # KPI table
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(70, 8, 'Metric', 1, 0, 'C', True)
    pdf.cell(50, 8, 'Value', 1, 0, 'C', True)
    pdf.cell(50, 8, 'Change', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 9)
    
    metrics = [
        ('Total Revenue', data.get('total_revenue', ''), data.get('revenue_change', '')),
        ('Total Transactions', data.get('total_transactions', ''), data.get('transactions_change', '')),
        ('Average Order Value', data.get('avg_order_value', ''), data.get('aov_change', '')),
        ('Customer Count', data.get('customer_count', ''), data.get('customer_change', '')),
        ('Inventory Turnover', data.get('inventory_turnover', ''), data.get('inventory_change', '')),
    ]
    
    for i, (metric, value, change) in enumerate(metrics):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(245, 245, 245)
        pdf.cell(70, 7, metric, 1, 0, 'L', fill)
        pdf.cell(50, 7, value, 1, 0, 'C', fill)
        pdf.cell(50, 7, change, 1, 1, 'C', fill)
    
    pdf.ln(8)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(0, 6, 'Manager Notes:', 0, 1)
    pdf.set_font('Helvetica', '', 10)
    pdf.multi_cell(0, 5, data.get('manager_notes', ''))
    
    # ============ PAGE 3: SALES ANALYSIS ============
    pdf.add_page()
    pdf.section_title(data.get('section_2_title', 'Sales Analysis'))
    
    # Monthly sales chart
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    full_months = ['january', 'february', 'march', 'april', 'may', 'june', 
                   'july', 'august', 'september', 'october', 'november', 'december']
    
    # Parse sales values
    sales_values = []
    for m in full_months:
        val = data.get(f'sales_{m}', '$0')
        try:
            num = int(val.replace('$', '').replace(',', ''))
        except:
            num = 0
        sales_values.append(num)
    
    pdf.draw_bar_chart(10, pdf.get_y(), sales_values, months, 'Monthly Sales Trend', 190, 45)
    pdf.ln(55)
    
    pdf.sub_title('Monthly Sales Breakdown')
    
    # Monthly table
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(35, 7, 'Month', 1, 0, 'C', True)
    pdf.cell(45, 7, 'Sales Amount', 1, 0, 'C', True)
    pdf.cell(35, 7, 'Units Sold', 1, 0, 'C', True)
    pdf.cell(35, 7, 'Profit Margin', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 8)
    
    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    
    for i, (month, m_key) in enumerate(zip(month_names, full_months)):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(245, 245, 245)
        pdf.cell(35, 6, month, 1, 0, 'L', fill)
        pdf.cell(45, 6, data.get(f'sales_{m_key}', ''), 1, 0, 'R', fill)
        pdf.cell(35, 6, data.get(f'units_{m_key}', ''), 1, 0, 'R', fill)
        pdf.cell(35, 6, data.get(f'margin_{m_key}', ''), 1, 1, 'R', fill)
    
    # ============ PAGE 4: PRODUCT PERFORMANCE ============
    pdf.add_page()
    pdf.section_title(data.get('section_3_title', 'Product Performance'))
    
    pdf.sub_title('Top 10 Selling Products')
    
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(10, 7, '#', 1, 0, 'C', True)
    pdf.cell(55, 7, 'Product Name', 1, 0, 'C', True)
    pdf.cell(40, 7, 'Category', 1, 0, 'C', True)
    pdf.cell(35, 7, 'Units Sold', 1, 0, 'C', True)
    pdf.cell(40, 7, 'Revenue', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 8)
    
    for i in range(1, 11):
        fill = i % 2 == 1
        if fill:
            pdf.set_fill_color(245, 245, 245)
        pdf.cell(10, 6, str(i), 1, 0, 'C', fill)
        pdf.cell(55, 6, data.get(f'product_{i}_name', '')[:25], 1, 0, 'L', fill)
        pdf.cell(40, 6, data.get(f'product_{i}_category', ''), 1, 0, 'C', fill)
        pdf.cell(35, 6, data.get(f'product_{i}_units', ''), 1, 0, 'R', fill)
        pdf.cell(40, 6, data.get(f'product_{i}_revenue', ''), 1, 1, 'R', fill)
    
    pdf.ln(10)
    
    # Category distribution legend
    categories = ['Electronics', 'Clothing', 'Food & Bev', 'Home', 'Sports']
    cat_values = [25, 22, 20, 18, 15]  # Sample percentages
    pdf.draw_pie_chart_legend(10, pdf.get_y(), cat_values, categories, 'Product Category Distribution')
    
    # ============ PAGE 5: CUSTOMER ANALYSIS ============
    pdf.add_page()
    pdf.section_title(data.get('section_4_title', 'Customer Analysis'))
    
    pdf.sub_title('Customer Segments')
    
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 8, 'Segment', 1, 0, 'C', True)
    pdf.cell(40, 8, 'Count', 1, 0, 'C', True)
    pdf.cell(40, 8, 'Avg Spend', 1, 0, 'C', True)
    pdf.cell(40, 8, 'Retention', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 9)
    
    segments = [
        ('Premium', 'premium'),
        ('Regular', 'regular'),
        ('Occasional', 'occasional'),
        ('New', 'new'),
    ]
    
    for i, (seg_name, seg_key) in enumerate(segments):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(245, 245, 245)
        pdf.cell(40, 7, seg_name, 1, 0, 'L', fill)
        pdf.cell(40, 7, data.get(f'{seg_key}_customers', ''), 1, 0, 'R', fill)
        pdf.cell(40, 7, data.get(f'{seg_key}_avg_spend', ''), 1, 0, 'R', fill)
        pdf.cell(40, 7, data.get(f'{seg_key}_retention', ''), 1, 1, 'R', fill)
    
    pdf.ln(10)
    
    pdf.sub_title('Customer Satisfaction')
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, f"Overall Satisfaction Score: {data.get('satisfaction_score', '')}", 0, 1)
    pdf.cell(0, 8, f"Net Promoter Score (NPS): {data.get('nps_score', '')}", 0, 1)
    pdf.ln(3)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(0, 6, 'Customer Feedback Summary:', 0, 1)
    pdf.set_font('Helvetica', '', 10)
    pdf.multi_cell(0, 5, data.get('feedback_summary', ''))
    
    # ============ PAGE 6: INVENTORY STATUS ============
    pdf.add_page()
    pdf.section_title(data.get('section_5_title', 'Inventory Status'))
    
    pdf.sub_title('Inventory by Category')
    
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(60, 8, 'Category', 1, 0, 'C', True)
    pdf.cell(50, 8, 'Stock Level', 1, 0, 'C', True)
    pdf.cell(50, 8, 'Value', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 9)
    
    inv_cats = [
        ('Electronics', 'electronics'),
        ('Clothing', 'clothing'),
        ('Food & Beverages', 'food'),
        ('Home & Garden', 'home'),
        ('Sports & Outdoor', 'sports'),
    ]
    
    for i, (cat_name, cat_key) in enumerate(inv_cats):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(245, 245, 245)
        pdf.cell(60, 7, cat_name, 1, 0, 'L', fill)
        pdf.cell(50, 7, data.get(f'{cat_key}_stock', ''), 1, 0, 'R', fill)
        pdf.cell(50, 7, data.get(f'{cat_key}_value', ''), 1, 1, 'R', fill)
    
    pdf.ln(10)
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, f"Total Inventory Value: {data.get('total_inventory_value', '')}", 0, 1)
    pdf.cell(0, 8, f"Items Below Reorder Level: {data.get('low_stock_items', '')}", 0, 1)
    pdf.cell(0, 8, f"Recommendations: {data.get('reorder_recommendations', '')}", 0, 1)
    
    # ============ PAGE 7: FINANCIAL SUMMARY ============
    pdf.add_page()
    pdf.section_title(data.get('section_6_title', 'Financial Summary'))
    
    pdf.sub_title('Profit & Loss Statement')
    
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(100, 8, 'Item', 1, 0, 'C', True)
    pdf.cell(60, 8, 'Amount', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    
    pl_items = [
        ('Gross Revenue', 'gross_revenue', False),
        ('Cost of Goods Sold', 'cogs', False),
        ('Gross Profit', 'gross_profit', True),
        ('Operating Expenses', 'operating_expenses', False),
        ('Marketing Costs', 'marketing_costs', False),
        ('Staff Costs', 'staff_costs', False),
        ('Rent & Utilities', 'rent_utilities', False),
        ('Other Expenses', 'other_expenses', False),
        ('Net Profit', 'net_profit', True),
    ]
    
    for i, (item, key, bold) in enumerate(pl_items):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(245, 245, 245)
        if bold:
            pdf.set_fill_color(230, 240, 250)
            pdf.set_font('Helvetica', 'B', 9)
        else:
            pdf.set_font('Helvetica', '', 9)
        pdf.cell(100, 7, item, 1, 0, 'L', True if bold else fill)
        pdf.cell(60, 7, data.get(key, ''), 1, 1, 'R', True if bold else fill)
    
    pdf.ln(10)
    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(0, 8, f"Profit Margin: {data.get('profit_margin', '')}", 0, 1)
    pdf.cell(0, 8, f"Year-to-Date Net Profit: {data.get('ytd_profit', '')}", 0, 1)
    
    # ============ PAGE 8: STAFF PERFORMANCE ============
    pdf.add_page()
    pdf.section_title(data.get('section_7_title', 'Staff Performance'))
    
    pdf.sub_title('Top Performing Staff')
    
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_fill_color(0, 102, 204)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(50, 8, 'Name', 1, 0, 'C', True)
    pdf.cell(40, 8, 'Role', 1, 0, 'C', True)
    pdf.cell(40, 8, 'Sales Generated', 1, 0, 'C', True)
    pdf.cell(30, 8, 'Rating', 1, 1, 'C', True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 9)
    
    for i in range(1, 6):
        fill = i % 2 == 1
        if fill:
            pdf.set_fill_color(245, 245, 245)
        pdf.cell(50, 7, data.get(f'staff_{i}_name', ''), 1, 0, 'L', fill)
        pdf.cell(40, 7, data.get(f'staff_{i}_role', ''), 1, 0, 'C', fill)
        pdf.cell(40, 7, data.get(f'staff_{i}_sales', ''), 1, 0, 'R', fill)
        pdf.cell(30, 7, data.get(f'staff_{i}_rating', ''), 1, 1, 'C', fill)
    
    pdf.ln(10)
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, f"Total Staff Count: {data.get('total_staff', '')}", 0, 1)
    pdf.cell(0, 8, f"Average Staff Rating: {data.get('avg_staff_rating', '')}", 0, 1)
    pdf.cell(0, 8, f"Training Hours Completed: {data.get('training_hours', '')}", 0, 1)
    
    # ============ PAGE 9: RECOMMENDATIONS ============
    pdf.add_page()
    pdf.section_title(data.get('section_8_title', 'Recommendations'))
    
    pdf.sub_title('Key Recommendations')
    pdf.set_font('Helvetica', '', 11)
    pdf.multi_cell(0, 6, 'Based on the analysis, the following actions are recommended:')
    pdf.ln(5)
    
    for i in range(1, 6):
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(8, 7, f'{i}.', 0, 0)
        pdf.set_font('Helvetica', '', 10)
        pdf.multi_cell(0, 6, data.get(f'recommendation_{i}', ''))
        pdf.ln(2)
    
    pdf.ln(10)
    pdf.sub_title('Next Steps')
    pdf.set_font('Helvetica', '', 11)
    pdf.multi_cell(0, 6, data.get('next_steps', ''))
    
    pdf.ln(20)
    
    # Signature section
    pdf.line(10, pdf.get_y(), 90, pdf.get_y())
    pdf.ln(3)
    pdf.set_font('Helvetica', '', 10)
    pdf.cell(0, 6, f"Store Manager: {data.get('store_manager', '')}", 0, 1)
    pdf.cell(0, 6, f"Date: {data.get('signature_date', '')}", 0, 1)
    
    pdf.ln(10)
    pdf.line(10, pdf.get_y(), 90, pdf.get_y())
    pdf.ln(3)
    pdf.cell(0, 6, 'Regional Manager Approval', 0, 1)
    pdf.cell(0, 6, 'Date: ____________________', 0, 1)
    
    # Save
    pdf.output(output_path)


# Generate PDFs
print(f"\nGenerating {len(rows)} Shop Report PDFs...")

for i, row_data in enumerate(rows):
    shop_name = row_data.get('shop_name', f'Shop_{i+1}')
    safe_name = re.sub(r'[^\w\s-]', '', shop_name).strip()
    safe_name = re.sub(r'[\s]+', '_', safe_name)
    
    filename = f"{safe_name}_{i+1}.pdf"
    output_path = os.path.join(output_dir, filename)
    
    create_shop_report(row_data, output_path)
    
    if (i + 1) % 10 == 0 or i == 0:
        print(f"  Generated {i+1}/{len(rows)}: {filename}")

print(f"\n✅ Done! Generated {len(rows)} Shop Report PDFs")
print(f"📁 Location: {os.path.abspath(output_dir)}")

# List files
files = sorted(os.listdir(output_dir))
print(f"\nGenerated files:")
for f in files[:5]:
    size = os.path.getsize(os.path.join(output_dir, f))
    print(f"  - {f} ({size:,} bytes)")
if len(files) > 5:
    print(f"  ... and {len(files) - 5} more")
