#!/usr/bin/env python3
"""
Test the complete DocuFlow workflow with PDF output.
Uses the 400-customer Excel and 9-page template.
"""
import os
import json
import time
import requests

os.chdir('/Users/abdullahimran/Desktop/DocGen')

BASE_URL = "http://localhost:8000/api/v1"

# Test with only 10 customers for faster testing
NUM_TEST_ROWS = 10

print("=" * 60)
print("DocuFlow AI - Complete Workflow Test (PDF Output)")
print("=" * 60)

# Step 1: Create Job
print("\n1. Creating new job...")
resp = requests.post(f"{BASE_URL}/jobs", json={"name": "PDF Test - 400 Customers"})
job = resp.json()
job_id = job["id"]
print(f"   ✅ Job created: {job_id}")

# Step 2: Upload Template
print("\n2. Uploading 9-page Word template...")
with open("test_files/customer_agreement_template.docx", "rb") as f:
    resp = requests.post(
        f"{BASE_URL}/upload/template/{job_id}",
        files={"file": ("customer_agreement_template.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    )
template = resp.json()
print(f"   ✅ Template uploaded: {template.get('filename')}")
print(f"   📝 Placeholders found: {template.get('placeholder_count', len(template.get('placeholders', [])))}")
if 'placeholders' in template:
    print(f"   📝 Placeholders: {template['placeholders'][:5]}... (showing first 5)")

# Step 3: Upload Excel (using test with first 10 rows for speed)
print(f"\n3. Uploading Excel file (testing with subset)...")
with open("test_files/customers_400.xlsx", "rb") as f:
    resp = requests.post(
        f"{BASE_URL}/upload/excel/{job_id}",
        files={"file": ("customers_400.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
    )
excel = resp.json()
print(f"   ✅ Excel uploaded: {excel.get('filename')}")
print(f"   📊 Rows: {excel.get('row_count')}, Columns: {excel.get('column_count')}")
if 'columns' in excel:
    col_names = [c['name'] if isinstance(c, dict) else c for c in excel['columns'][:5]]
    print(f"   📊 First columns: {col_names}...")

# Step 4: Generate Mapping
print("\n4. Generating AI column-to-placeholder mapping...")
resp = requests.post(f"{BASE_URL}/mapping/{job_id}/generate")
mapping = resp.json()
print(f"   ✅ Mapping generated: {mapping.get('mapped_count', 'N/A')} mappings")
if 'mapping' in mapping:
    for placeholder, match in list(mapping['mapping'].items())[:5]:
        col = match.get('column', 'UNMAPPED')
        conf = match.get('confidence', 0)
        print(f"      {placeholder} → {col} ({conf:.0%})")

# Step 5: Confirm Mapping
print("\n5. Confirming mapping...")
resp = requests.post(f"{BASE_URL}/mapping/{job_id}/confirm")
confirm = resp.json()
print(f"   ✅ Mapping confirmed")

# Step 6: Run Validation
print("\n6. Running structural validation...")
resp = requests.post(f"{BASE_URL}/validate/{job_id}")
validation = resp.json()
is_valid = validation.get('is_valid', False)
structural = validation.get('structural', {})
errors = structural.get('errors', [])
warnings = structural.get('warnings', [])
print(f"   {'✅' if is_valid else '❌'} Validation: {'PASSED' if is_valid else 'FAILED'}")
print(f"   Errors: {len(errors)}, Warnings: {len(warnings)}")
if errors:
    for e in errors[:3]:
        print(f"      ❌ {e.get('message')}")
if warnings:
    for w in warnings[:3]:
        print(f"      ⚠️  {w.get('message')}")

if not is_valid:
    print("\n   ❌ Validation failed. Exiting.")
    exit(1)

# Step 7: Generate Documents (PDF format)
print("\n7. Starting document generation (PDF format)...")
resp = requests.post(
    f"{BASE_URL}/generate/{job_id}",
    json={"output_format": "pdf"}
)
gen = resp.json()
print(f"   ✅ Generation started: {gen.get('message')}")

# Step 8: Poll for completion
print("\n8. Polling for completion...")
max_wait = 300  # 5 minutes max
waited = 0
while waited < max_wait:
    resp = requests.get(f"{BASE_URL}/jobs/{job_id}")
    status_data = resp.json()
    status = status_data.get('status', 'unknown')
    progress = status_data.get('progress_percent', 0)
    processed = status_data.get('processed_rows', 0)
    total = status_data.get('total_rows', 0)
    successful = status_data.get('successful_docs', 0)
    failed = status_data.get('failed_docs', 0)
    
    print(f"\r   Progress: {progress}% ({processed}/{total}) - Success: {successful}, Failed: {failed}", end="", flush=True)
    
    if status == 'completed':
        print(f"\n   ✅ COMPLETED! Generated {successful} documents")
        break
    elif status == 'failed':
        print(f"\n   ❌ FAILED: {status_data.get('error_message', 'Unknown error')}")
        break
    
    time.sleep(2)
    waited += 2
else:
    print(f"\n   ⏱️  Timeout after {max_wait}s - checking status...")

# Step 9: Check generated files
print("\n9. Checking generated files...")
import subprocess
result = subprocess.run(
    f"find backend/generated/{job_id}/documents -type f \\( -name '*.pdf' -o -name '*.docx' \\) 2>/dev/null | head -20",
    shell=True, capture_output=True, text=True
)
files = result.stdout.strip().split('\n') if result.stdout.strip() else []
print(f"   📁 Generated files: {len(files)}")

pdf_count = sum(1 for f in files if f.endswith('.pdf'))
docx_count = sum(1 for f in files if f.endswith('.docx'))
print(f"   📄 PDFs: {pdf_count}, DOCXs: {docx_count}")

if files:
    print("\n   Sample filenames:")
    for f in files[:5]:
        fname = os.path.basename(f)
        print(f"      - {fname}")

print("\n" + "=" * 60)
print("Test Complete!")
print("=" * 60)
