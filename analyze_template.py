#!/usr/bin/env python3
"""Analyze sample_template.docx for placeholder issues."""
import os
os.chdir('/Users/abdullahimran/Desktop/DocGen')

from docx import Document
import re

doc = Document('test_files/sample_template.docx')
print('=== sample_template.docx ===')

# NEW pattern that handles spaces
PLACEHOLDER_PATTERN = re.compile(r'\{\{([a-zA-Z_][a-zA-Z0-9_ ]*)\}\}')

print('\nAll paragraph text:')
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f'  P{i}: {repr(p.text[:80])}')

print('\n\nPlaceholders found (with space support):')
placeholders = set()
for p in doc.paragraphs:
    found = PLACEHOLDER_PATTERN.findall(p.text)
    for f in found:
        placeholders.add(f.strip())
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                found = PLACEHOLDER_PATTERN.findall(p.text)
                for f in found:
                    placeholders.add(f.strip())

print(f'Found {len(placeholders)} placeholders: {sorted(placeholders)}')
