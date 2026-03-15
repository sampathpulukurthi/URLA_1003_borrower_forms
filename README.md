# URLA_1003_filled_form

A Python tool to automatically fill Uniform Residential Loan Application (URLA Form 1003) PDFs from CSV data. Supports text fields, dropdowns, and radio buttons. Generates one filled PDF per borrower.

## Project Structure

```
fill_1003_forms/
├── fill_1003.py                 # Main script — reads CSV, fills and outputs PDFs
├── generate_csv.py              # Generate N sample borrower records using Faker
├── find_fields.py               # Search PDF fields by label/type
├── dump_fields.py               # Dump all PDF fields for inspection
├── sample_borrowers.csv         # Sample input CSV
├── URLA-2019-Borrower-doc1.pdf  # Template PDF form
├── requirements.txt             # Python dependencies
└── .gitignore
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

**Generate sample CSV data (N records):**
```bash
python generate_csv.py 10               # generates 10 rows → sample_borrowers.csv
python generate_csv.py 50 my_data.csv   # custom output file
```

**Fill PDFs from CSV:**
```bash
python fill_1003.py
```
Outputs one PDF per borrower to `filled_1003_batch/` named `LastName_FirstName_1003.pdf`.

**Discover PDF field names:**
```bash
python find_fields.py              # list all fields
python find_fields.py employer     # filter by keyword
python dump_fields.py              # full field dump
```

## Adding New Fields

1. Run `python find_fields.py <keyword>` to find the PDF field name
2. Add `"CSVColumn": "pdf_field_name"` to `FIELD_MAPPING` in `fill_1003.py`
3. For radio buttons, check export values and add to `RADIO_MAPPINGS`
4. Add the column to your CSV

## CSV Columns

| Section | Columns |
|---------|---------|
| Identity | `FirstName`, `LastName`, `FullName`, `SSN`, `Email`, `DateOfBirth` |
| Phone | `CellPhone`, `HomePhone`, `WorkPhone` |
| Citizenship & Marital | `Citizenship`, `MaritalStatus`, `TypeOfCredit` |
| Current Address | `CurrentStreet`, `CurrentUnit`, `CurrentCity`, `CurrentState`, `CurrentZIP`, `CurrentCountry` |
| Employment | `EmployerName`, `EmployerTitle`, `EmployerPhone`, `EmployerStreet`, `EmployerUnit`, `EmployerCity`, `EmployerState`, `EmployerZIP`, `EmployerCountry`, `EmploymentStartDate` |
| Income | `BaseIncome`, `OvertimeIncome`, `BonusIncome`, `CommissionIncome`, `MonthlyIncomeTotal` |
| Assets & Loan | `TotalAssets`, `LoanAmount`, `LoanPurpose`, `OccupancyType` |
| Property | `PropertyAddress`, `PropertyCity`, `PropertyState`, `PropertyZIP` |
| Identifiers | `LenderLoanNo`, `AgencyCaseNo` |
