#!/usr/bin/env python3
"""
PDF Field Dumper Utility

Extracts and displays all form fields from a PDF file.
Use this to discover the actual field names for mapping.
"""

import sys
from pypdf import PdfReader


def dump_pdf_fields(pdf_path: str, verbose: bool = False) -> None:
    """
    Print all PDF form field names for mapping/debugging.
    
    Args:
        pdf_path: Path to PDF file
        verbose: If True, show additional field metadata
    """
    try:
        reader = PdfReader(pdf_path)
        fields = reader.get_fields()

        if not fields:
            print("No fields found in PDF.")
            return

        print(f"\n{'=' * 80}")
        print(f"PDF FORM FIELDS: {pdf_path}")
        print(f"{'=' * 80}")
        print(f"Total Fields: {len(fields)}\n")

        for idx, (name, meta) in enumerate(fields.items(), start=1):
            field_type = meta.get("/FT", "Unknown")
            alt_name = meta.get("/TU", "")
            field_value = meta.get("/V", "")
            
            print(f"{idx}. {name}")
            print(f"   Type: {field_type}")
            
            if alt_name:
                print(f"   Label: {alt_name}")
            
            if verbose:
                if field_value:
                    print(f"   Current Value: {field_value}")
                
                # Show additional metadata for verbose mode
                if "/Ff" in meta:
                    print(f"   Flags: {meta['/Ff']}")
                
                # For choice fields, show options
                if "/Opt" in meta:
                    print(f"   Options: {meta['/Opt']}")
            
            print()

        print(f"{'=' * 80}")
        print(f"\nTo use these fields, update FIELD_MAPPING in fill_1003.py:")
        print("FIELD_MAPPING = {")
        print('    "CSVColumn": "pdf_field_name",')
        print("    ...")
        print("}")
        
    except FileNotFoundError:
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading PDF: {e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python dump_fields.py <pdf_file> [--verbose]")
        print("\nExample:")
        print("  python dump_fields.py URLA-2019-Borrower-doc1.pdf")
        print("  python dump_fields.py URLA-2019-Borrower-doc1.pdf --verbose")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    
    dump_pdf_fields(pdf_file, verbose)
