#!/usr/bin/env python3
"""Parse Envision Florida Mathematics G4 PDF - extract table of contents and topics."""
import fitz  # PyMuPDF
import os
import re
import json

PDF_PATH = "/home/ubuntu/Math/Envision_G4.pdf"
OUTPUT = "/home/ubuntu/Math/knowledge_base.md"
JSON_OUTPUT = "/home/ubuntu/Math/knowledge_base.json"

doc = fitz.open(PDF_PATH)
print(f"PDF pages: {doc.page_count}")

# Strategy: Extract text from first 10 pages to find TOC structure
print("\n=== FIRST 10 PAGES ===")
for i in range(min(10, doc.page_count)):
    text = doc[i].get_text()
    # Show first 200 chars of each page
    lines = text.strip().split('\n')
    print(f"\n--- Page {i+1} ---")
    for line in lines[:15]:
        print(f"  {line.strip()[:120]}")

# Check the overall text content of a middle page
print(f"\n=== MIDDLE PAGES (around page {doc.page_count // 2}) ===")
for i in range(doc.page_count // 2 - 2, doc.page_count // 2 + 3):
    if 0 <= i < doc.page_count:
        text = doc[i].get_text()
        lines = text.strip().split('\n')
        print(f"\n--- Page {i+1} ---")
        for line in lines[:8]:
            print(f"  {line.strip()[:120]}")

doc.close()
