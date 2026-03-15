#!/usr/bin/env python3
"""
1003 URLA PDF Form Filler

Reads borrower data from CSV and generates filled 1003 PDFs.
Uses pypdf to preserve AcroForm structure and fill text fields.
"""

import csv
import os
from typing import Dict, Any, Tuple
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject

# ============================================================================
# CONFIGURATION
# ============================================================================

TEMPLATE_PDF = "URLA-2019-Borrower-doc1.pdf"
INPUT_CSV = "sample_borrowers.csv"
OUTPUT_DIR = "filled_1003_batch"

# Map CSV columns -> PDF internal field names
# All field names verified from PDF dump
FIELD_MAPPING = {
    # -- Loan Identifiers (top of form) --
    "LenderLoanNo": "1",                                          # Lender Loan No./Universal Loan Identifier
    "AgencyCaseNo": "2",                                          # Lender, Agency Case Number

    # -- Borrower Identity --
    "FullName":     "3",                                          # Name (First, Middle, Last, Suffix)
    "Email":        "topmostSubform[0].Page1[0]._1a_Email[0]",

    # -- Current Address --
    "CurrentStreet":  "topmostSubform[0].Page1[0]._1a_Address_St[0]",
    "CurrentUnit":    "topmostSubform[0].Page1[0]._1a_Address_Unit[0]",
    "CurrentCity":    "topmostSubform[0].Page1[0]._1a_Address_City[0]",
    "CurrentState":   "topmostSubform[0].Page1[0]._1a_Address_State[0]",
    "CurrentZIP":     "topmostSubform[0].Page1[0]._1a_Address_Zip[0]",
    "CurrentCountry": "topmostSubform[0].Page1[0]._1a_Address_Country[0]",

    # -- Employment (Section 1b) --
    "EmployerName":    "topmostSubform[0].Page1[0]._1b_Employer[0]",
    "EmployerTitle":   "topmostSubform[0].Page1[0]._1b_Position[0]",
    "EmployerStreet":  "topmostSubform[0].Page1[0]._1b_Address[0]",
    "EmployerUnit":    "topmostSubform[0].Page1[0]._1b_Unit[0]",
    "EmployerCity":    "topmostSubform[0].Page1[0]._1b_City[0]",
    "EmployerState":   "topmostSubform[0].Page1[0]._1b_State[0]",
    "EmployerZIP":     "topmostSubform[0].Page1[0]._1b_Zip[0]",
    "EmployerCountry": "topmostSubform[0].Page1[0]._1b_Country[0]",

    # -- Income (Page 1) --
    "BaseIncome":       "topmostSubform[0].Page1[0]._1b_Base[0]",
    "OvertimeIncome":   "topmostSubform[0].Page1[0]._1b_Overtime[0]",
    "BonusIncome":      "topmostSubform[0].Page1[0]._1b_Bonus[0]",
    "CommissionIncome": "topmostSubform[0].Page1[0]._1b_Commission[0]",
    "MonthlyIncomeTotal": "topmostSubform[0].Page1[0]._1b_IncomeTotal[0]",

    # -- Assets --
    "TotalAssets": "topmostSubform[0].Page3[0].Table2a[0].TR6[0]._2a_Total_Cash[0]",

    # -- Loan Info (Page 5) --
    "LoanAmount":    "topmostSubform[0].Page5[0]._4a_Loan_Amount[0]",
    "PropertyAddress": "topmostSubform[0].Page5[0]._4a_Address_St[0]",
    "PropertyCity":    "topmostSubform[0].Page5[0]._4a_Address_City[0]",
    "PropertyState":   "topmostSubform[0].Page5[0]._4a_Address_State[0]",
    "PropertyZIP":     "topmostSubform[0].Page5[0]._4a_Address_Zip[0]",
}

# Radio button mappings: CSV value -> PDF export value
RADIO_MAPPINGS = {
    "Citizenship": {
        "U.S. Citizen": "/U.S. Citizen",
        "Permanent Resident Alien": "/Permanent Resident Alien",
        "Non-Permanent Resident Alien": "/Non-Permanent Resident Alien"
    },
    "MaritalStatus": {
        "Married": "/Married",
        "Unmarried": "/Unmarried", 
        "Separated": "/Separated"
    },
    "TypeOfCredit": {
        "Individual": "/I am applying for individual credit.",
        "Joint": "/I am applying for joint credit"
    }
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def clean_value(value: Any) -> str:
    """
    Convert None/blank values safely to PDF-friendly strings.
    
    Args:
        value: Any value from CSV
        
    Returns:
        Clean string safe for PDF field
    """
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in {"none", "nan", ""}:
        return ""
    return text


def phone_parts(phone: str) -> Tuple[str, str, str]:
    """
    Split a 10-digit phone number into 3 parts (area, prefix, line).
    
    Args:
        phone: Phone number string (any format)
        
    Returns:
        Tuple of (area_code, prefix, line_number)
    """
    digits = "".join(ch for ch in clean_value(phone) if ch.isdigit())
    if len(digits) == 10:
        return digits[:3], digits[3:6], digits[6:]
    return "", "", ""


def build_field_values(row: Dict[str, Any]) -> Dict[str, str]:
    """
    Build the PDF field dictionary from one CSV row.
    
    Args:
        row: Dictionary from CSV DictReader
        
    Returns:
        Dictionary mapping PDF field names to values
    """
    field_values: Dict[str, str] = {}

    # Map all configured fields
    for csv_col, pdf_field in FIELD_MAPPING.items():
        field_values[pdf_field] = clean_value(row.get(csv_col, ""))

    # -- SSN: split into 3 parts (fields 5, 6, 7) --
    ssn = clean_value(row.get("SSN", ""))
    if ssn:
        ssn_digits = "".join(ch for ch in ssn if ch.isdigit())
        if len(ssn_digits) == 9:
            field_values["5"] = ssn_digits[:3]
            field_values["6"] = ssn_digits[3:5]
            field_values["7"] = ssn_digits[5:]

    # -- Date of Birth: split into mm, dd, yyyy --
    dob = clean_value(row.get("DateOfBirth", ""))
    if dob:
        parts = dob.replace("-", "/").split("/")
        if len(parts) == 3:
            mm, dd, yyyy = parts[0].zfill(2), parts[1].zfill(2), parts[2]
            if len(yyyy) == 2:  # handle 2-digit year
                yyyy = "19" + yyyy if int(yyyy) >= 24 else "20" + yyyy
            field_values["topmostSubform[0].Page1[0]._1a_Birth_1[0]"] = mm
            field_values["topmostSubform[0].Page1[0]._1a_Birth_2[0]"] = dd
            field_values["topmostSubform[0].Page1[0]._1a_Birth_3[0]"] = yyyy

    # -- Cell Phone: split into area, prefix, line --
    cell = clean_value(row.get("CellPhone", ""))
    if cell:
        a, p, l = phone_parts(cell)
        field_values["topmostSubform[0].Page1[0]._1a_PhoneC1[0]"] = a
        field_values["topmostSubform[0].Page1[0]._1a_PhoneC2[0]"] = p
        field_values["topmostSubform[0].Page1[0]._1a_PhoneC3[0]"] = l

    # -- Home Phone: split into area, prefix, line --
    home = clean_value(row.get("HomePhone", ""))
    if home:
        a, p, l = phone_parts(home)
        field_values["topmostSubform[0].Page1[0]._1a_PhoneH1[0]"] = a
        field_values["topmostSubform[0].Page1[0]._1a_PhoneH2[0]"] = p
        field_values["topmostSubform[0].Page1[0]._1a_PhoneH3[0]"] = l

    # -- Work Phone: split into area, prefix, line --
    work = clean_value(row.get("WorkPhone", ""))
    if work:
        a, p, l = phone_parts(work)
        field_values["topmostSubform[0].Page1[0]._1a_PhoneW1[0]"] = a
        field_values["topmostSubform[0].Page1[0]._1a_PhoneW2[0]"] = p
        field_values["topmostSubform[0].Page1[0]._1a_PhoneW3[0]"] = l

    # -- Employer Phone: split into area, prefix, line --
    emp_phone = clean_value(row.get("EmployerPhone", ""))
    if emp_phone:
        a, p, l = phone_parts(emp_phone)
        field_values["topmostSubform[0].Page1[0]._1b_PhoneE1[0]"] = a
        field_values["topmostSubform[0].Page1[0]._1b_PhoneE2[0]"] = p
        field_values["topmostSubform[0].Page1[0]._1b_PhoneE3[0]"] = l

    # -- Employment Start Date: split into mm, dd, yyyy --
    emp_start = clean_value(row.get("EmploymentStartDate", ""))
    if emp_start:
        parts = emp_start.replace("-", "/").split("/")
        if len(parts) == 3:
            mm, dd, yyyy = parts[0].zfill(2), parts[1].zfill(2), parts[2]
            if len(yyyy) == 2:
                yyyy = "19" + yyyy if int(yyyy) >= 24 else "20" + yyyy
            field_values["topmostSubform[0].Page1[0]._1b_Employment_Start_Month[0]"] = mm
            field_values["topmostSubform[0].Page1[0]._1b_Employment_Start_Day[0]"] = dd
            field_values["topmostSubform[0].Page1[0]._1b_Employment_Start_Year[0]"] = yyyy

    # -- Radio Button Handling --
    # Citizenship (Group1)
    citizenship = clean_value(row.get("Citizenship", ""))
    if citizenship and citizenship in RADIO_MAPPINGS["Citizenship"]:
        # Set the radio button export value
        field_values["Group1"] = RADIO_MAPPINGS["Citizenship"][citizenship]

    # Marital Status (Group3) 
    marital_status = clean_value(row.get("MaritalStatus", ""))
    if marital_status and marital_status in RADIO_MAPPINGS["MaritalStatus"]:
        field_values["Group3"] = RADIO_MAPPINGS["MaritalStatus"][marital_status]

    # Type of Credit (Group2)
    type_of_credit = clean_value(row.get("TypeOfCredit", ""))
    if type_of_credit and type_of_credit in RADIO_MAPPINGS["TypeOfCredit"]:
        field_values["Group2"] = RADIO_MAPPINGS["TypeOfCredit"][type_of_credit]

    return field_values


def fill_pdf(template_path: str, output_path: str, field_values: Dict[str, str]) -> None:
    """
    Fill one PDF using mapped field values.
    
    Args:
        template_path: Path to template PDF
        output_path: Path for output PDF
        field_values: Dictionary of field_name -> value
    """
    reader = PdfReader(template_path)
    writer = PdfWriter()

    # Clone the entire document including AcroForm
    writer.clone_document_from_reader(reader)

    # Enable appearance refresh so fields display correctly
    writer.set_need_appearances_writer(True)

    # Update fields on all pages
    for page in writer.pages:
        writer.update_page_form_field_values(page, field_values)
    
    # Manually update radio button appearance states
    # This is needed because set_need_appearances_writer doesn't always work for radio buttons
    if "/AcroForm" in writer._root_object and "/Fields" in writer._root_object["/AcroForm"]:
        for field in writer._root_object["/AcroForm"]["/Fields"]:
            field_obj = field.get_object()
            field_name = field_obj.get("/T", "")
            
            # Check if this is a radio button field we're trying to set
            if field_name in field_values and field_obj.get("/FT") == "/Btn":
                value = field_values[field_name]
                # Set the value (convert to NameObject)
                field_obj[NameObject("/V")] = NameObject(value)
                
                # Update appearance state for each widget (kid)
                if "/Kids" in field_obj:
                    for kid in field_obj["/Kids"]:
                        kid_obj = kid.get_object()
                        # Set appearance state to the value if it matches, otherwise "Off"
                        if "/AP" in kid_obj and "/N" in kid_obj["/AP"]:
                            if value in kid_obj["/AP"]["/N"]:
                                kid_obj[NameObject("/AS")] = NameObject(value)
                            else:
                                kid_obj[NameObject("/AS")] = NameObject("/Off")

    # Write output PDF
    with open(output_path, "wb") as f:
        writer.write(f)


def process_csv(csv_path: str, template_path: str, output_dir: str) -> None:
    """
    Read borrowers from CSV and generate one filled PDF per row.
    
    Args:
        csv_path: Path to input CSV file
        template_path: Path to template PDF
        output_dir: Directory for output PDFs
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Read CSV and process each borrower
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for idx, row in enumerate(reader, start=1):
            # Get borrower name for filename
            first_name = clean_value(row.get("FirstName", "")) or "Borrower"
            last_name = clean_value(row.get("LastName", "")) or str(idx)

            # Build output filename
            output_name = f"{last_name}_{first_name}_1003.pdf"
            output_path = os.path.join(output_dir, output_name)

            # Build field values and fill PDF
            field_values = build_field_values(row)
            fill_pdf(template_path, output_path, field_values)

            print(f"✓ Created: {output_path}")

    print(f"\nDone. Generated {idx} PDFs in {output_dir}/")


def dump_pdf_fields(pdf_path: str) -> None:
    """
    Print all PDF form field names for mapping/debugging.
    
    Args:
        pdf_path: Path to PDF file
    """
    reader = PdfReader(pdf_path)
    fields = reader.get_fields()

    if not fields:
        print("No fields found in PDF.")
        return

    print(f"\nFound {len(fields)} fields in {pdf_path}:\n")
    print("=" * 80)

    for name, meta in fields.items():
        alt_name = meta.get("/TU", "")
        field_type = meta.get("/FT", "")
        field_value = meta.get("/V", "")
        
        print(f"Field Name: {name}")
        print(f"  Type: {field_type}")
        if alt_name:
            print(f"  Label: {alt_name}")
        if field_value:
            print(f"  Current Value: {field_value}")
        print("-" * 80)


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    # If --dump flag is provided, dump field names and exit
    if len(sys.argv) > 1 and sys.argv[1] == "--dump":
        dump_pdf_fields(TEMPLATE_PDF)
        sys.exit(0)
    
    # Otherwise, process CSV and generate PDFs
    print("=" * 80)
    print("1003 URLA PDF FORM FILLER")
    print("=" * 80)
    print(f"Template: {TEMPLATE_PDF}")
    print(f"Input CSV: {INPUT_CSV}")
    print(f"Output Directory: {OUTPUT_DIR}")
    print("=" * 80)
    print()
    
    process_csv(INPUT_CSV, TEMPLATE_PDF, OUTPUT_DIR)
