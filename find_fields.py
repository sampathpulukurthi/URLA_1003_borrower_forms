#!/usr/bin/env python3
"""
Find exact field names by searching field labels.
Prints field name and label for text, dropdown, and radio button fields.
"""
from pypdf import PdfReader
import sys

TEMPLATE_PDF = "URLA-2019-Borrower-doc1.pdf"

reader = PdfReader(TEMPLATE_PDF)
fields = reader.get_fields()

# Check if user wants to filter
filter_term = sys.argv[1].lower() if len(sys.argv) > 1 else None

print(f"{'FIELD NAME':<80} {'TYPE':<6} {'LABEL'}")
print("-" * 160)

for name, meta in fields.items():
    field_type = meta.get("/FT", "")
    label = meta.get("/TU", "")
    
    # Filter if search term provided
    if filter_term and filter_term not in name.lower() and filter_term not in label.lower():
        continue
    
    if field_type in ("/Tx", "/Ch"):  # Text and dropdown/choice fields
        print(f"{name:<80} {field_type:<6} {label}")
    elif field_type == "/Btn":  # Radio buttons
        parent = meta.get("/Parent", {})
        group_name = parent.get("/T", name) if parent else name
        print(f"{name:<80} /Btn   {label} (Group: {group_name})")
