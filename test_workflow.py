#!/usr/bin/env python3
"""Test the full DocuFlow workflow via API."""
import requests
import time
import json

BASE = "http://localhost:8000/api/v1"

print("=== Full DocuFlow API Test ===\n")

# 1. Create job
print("1. Creating job...")
job_resp = requests.post(f"{BASE}/jobs", json={"name": "API Test Job", "description": "Testing generation"})
job = job_resp.json()
job_id = job["id"]
print(f"   Job created: {job_id}")

# 2. Upload Excel file
print("\n2. Uploading Excel file...")
with open("test_files/sample_data.xlsx", "rb") as f:
    files = {"file": ("sample_data.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
    excel_resp = requests.post(f"{BASE}/upload/excel/{job_id}", files=files)
excel = excel_resp.json()
print(f"   Excel uploaded: {excel.get('row_count', 'N/A')} rows, {excel.get('column_count', 'N/A')} columns")

# 3. Upload Word template
print("\n3. Uploading Word template...")
with open("test_files/sample_template.docx", "rb") as f:
    files = {"file": ("sample_template.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    template_resp = requests.post(f"{BASE}/upload/template/{job_id}", files=files)
template = template_resp.json()
print(f"   Template uploaded: {len(template.get('placeholders', []))} placeholders")
print(f"   Placeholders: {template.get('placeholders', [])}")

# 4. Generate mapping (correct endpoint)
print("\n4. Generating AI mapping...")
mapping_resp = requests.post(f"{BASE}/mapping/{job_id}/generate")
mapping = mapping_resp.json()
print(f"   Response: {mapping_resp.status_code}")
print(f"   Mapping generated: {len(mapping.get('mapping_json', {}))} mappings")
for placeholder, info in mapping.get("mapping_json", {}).items():
    print(f"   - {placeholder} -> {info.get('column', 'N/A')}")

# 5. Confirm mapping
print("\n5. Confirming mapping...")
confirm_resp = requests.post(f"{BASE}/mapping/{job_id}/confirm")
print(f"   Status: {confirm_resp.status_code}")

# 6. Run validation (correct endpoint)
print("\n6. Running validation...")
valid_resp = requests.post(f"{BASE}/validate/{job_id}")
validation = valid_resp.json()
print(f"   Validation: is_valid={validation.get('is_valid')}")
if "structural" in validation:
    print(f"   - structural: valid={validation['structural'].get('is_valid')}, errors={len(validation['structural'].get('errors', []))}")

# 7. Start generation
print("\n7. Starting document generation...")
gen_resp = requests.post(f"{BASE}/generate/{job_id}")
gen = gen_resp.json()
print(f"   Generation started: {gen}")

# 8. Poll for completion
print("\n8. Waiting for completion...")
for i in range(30):
    time.sleep(1)
    status_resp = requests.get(f"{BASE}/jobs/{job_id}")
    status = status_resp.json()
    print(f"   Progress: {status.get('progress_percent', 0)}% - {status.get('status')} - {status.get('processed_rows', 0)}/{status.get('total_rows', 0)}")
    if status.get("status") in ["completed", "failed"]:
        break

# 9. Check result
print("\n9. Final status:")
final = requests.get(f"{BASE}/jobs/{job_id}").json()
print(json.dumps(final, indent=2))

if final.get("status") == "completed":
    print("\n✅ SUCCESS! Document generation completed!")
else:
    print(f"\n❌ Generation failed: {final.get('error_message', 'Unknown error')}")
