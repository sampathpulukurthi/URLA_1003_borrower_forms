# URLA_1003_filled_form

A production-ready Python tool for automatically filling Uniform Residential Loan Application (Form 1003 / URLA) PDF forms from Excel data.

## Features

- ✅ **Bulk Processing**: Fill 10-15+ forms from a single Excel file
- ✅ **Smart Field Mapping**: Configurable Excel-to-PDF field mapping
- ✅ **Complete Field Support**: Text fields, dates, currency, phone numbers, radio buttons, checkboxes
- ✅ **Data Validation**: Comprehensive validation for SSN, phone, email, dates, ZIP codes
- ✅ **Error Handling**: Graceful error handling with detailed logging
- ✅ **Dry Run Mode**: Validate data and mappings without generating PDFs
- ✅ **Field Discovery**: Built-in tools to inspect PDF form fields
- ✅ **Extensible**: Easy to adapt for other PDF forms

## Project Structure

```
fill_1003_forms/
├── main.py                      # Main orchestration script
├── config.py                    # Configuration and field mappings
├── field_extractor.py           # PDF field inspection tool
├── field_mapper.py              # Excel-to-PDF data mapping
├── pdf_filler.py                # PDF manipulation and filling
├── validators.py                # Data validation
├── utils.py                     # Helper functions
├── requirements.txt             # Python dependencies
├── sample_borrowers.csv         # Sample input data
├── URLA-2019-Borrower-doc1.pdf  # Template PDF form
└── README.md                    # This file
```

## Installation

### 1. Create Virtual Environment

```bash
cd /Users/sampathpulukurthi/aiprojects/fill_1003_forms

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Verify Installation

```bash
python -c "import pypdf, pandas; print('Dependencies installed successfully')"
```

## Quick Start

### Step 1: Inspect PDF Form Fields

Before filling forms, you need to discover the actual PDF field names:

```bash
python field_extractor.py URLA-2019-Borrower-doc1.pdf --verbose
```

This will display all form fields with their types and properties.

**Export field information:**

```bash
# Export to CSV
python field_extractor.py URLA-2019-Borrower-doc1.pdf --csv fields.csv

# Export to JSON
python field_extractor.py URLA-2019-Borrower-doc1.pdf --json fields.json

# Generate config template
python field_extractor.py URLA-2019-Borrower-doc1.pdf --generate-config
```

### Step 2: Update Field Mappings

Edit `config.py` to map your Excel columns to the actual PDF field names discovered in Step 1.

**Example:**

```python
TEXT_FIELD_MAPPING = {
    "FirstName": "(1)",      # Replace with actual PDF field name
    "LastName": "(2)",       # Replace with actual PDF field name
    "Email": "(5)",          # Replace with actual PDF field name
    # ... add more mappings
}
```

### Step 3: Prepare Excel Data

Create an Excel file with borrower data. See `sample_borrowers.csv` for the expected format.

**Required columns:**
- `FirstName`
- `LastName`

**Optional columns:**
- `FullName`, `SSN`, `Email`, `DateOfBirth`
- `CellPhone`, `HomePhone`, `WorkPhone`
- `CurrentStreet`, `CurrentCity`, `CurrentState`, `CurrentZIP`
- `PropertyAddress`, `PropertyCity`, `PropertyState`, `PropertyZIP`
- `MonthlyIncomeTotal`, `BaseIncome`, `LoanAmount`
- `MaritalStatus`, `LoanPurpose`, `OccupancyType`

### Step 4: Fill Forms

**Dry run (validate without generating PDFs):**

```bash
python main.py sample_borrowers.xlsx --dry-run
```

**Generate PDFs:**

```bash
python main.py sample_borrowers.xlsx
```

**With custom options:**

```bash
python main.py borrowers.xlsx \
    --template URLA-2019-Borrower-doc1.pdf \
    --output filled_forms \
    --verbose \
    --log-file processing.log
```

## Usage Guide

### Command-Line Options

```
python main.py <excel_file> [options]

Required:
  excel_file              Path to Excel file with borrower data

Options:
  --template PATH         Path to template PDF (default: URLA-2019-Borrower-doc1.pdf)
  --output DIR            Output directory (default: output_pdfs)
  --dry-run               Validate data without generating PDFs
  --verbose               Enable verbose logging
  --log-file PATH         Path to log file (default: pdf_filling.log)
```

### Excel Data Format

Your Excel file should have one row per borrower with these columns:

| Column | Type | Required | Example | Notes |
|--------|------|----------|---------|-------|
| FirstName | Text | Yes | John | |
| LastName | Text | Yes | Doe | |
| SSN | Text | No | 123-45-6789 | 9 digits or formatted |
| Email | Text | No | john@example.com | |
| CellPhone | Text | No | 555-123-4567 | 10 digits or formatted |
| DateOfBirth | Date | No | 01/15/1980 | Any standard date format |
| MonthlyIncomeTotal | Number | No | 8500 | Will be formatted with commas |
| LoanAmount | Number | No | 350000 | Will be formatted with commas |

See `sample_borrowers.csv` for a complete example.

### Output Files

Generated PDFs are named using the template in `config.py`:

```python
OUTPUT_FILENAME_TEMPLATE = "{LastName}_{FirstName}_1003.pdf"
```

Example outputs:
- `Doe_John_1003.pdf`
- `Smith_Jane_1003.pdf`

## Configuration

### Field Mapping Types

#### 1. Text Fields

Simple one-to-one mapping:

```python
TEXT_FIELD_MAPPING = {
    "FirstName": "(1)",
    "LastName": "(2)",
    "Email": "(5)",
}
```

#### 2. Date Fields

Automatically formatted to MM/DD/YYYY:

```python
DATE_COLUMNS = ["DateOfBirth"]
```

#### 3. Currency Fields

Automatically formatted with commas and 2 decimals:

```python
CURRENCY_COLUMNS = ["MonthlyIncomeTotal", "LoanAmount"]
```

#### 4. Phone Number Fields

Split into area code, prefix, and line number:

```python
PHONE_FIELD_MAPPING = {
    "CellPhone": {
        "area": "(CellAreaCode)",
        "prefix": "(CellPrefix)",
        "line": "(CellLineNumber)",
    }
}
```

#### 5. Radio Buttons

Map Excel values to PDF export values:

```python
RADIO_FIELD_MAPPING = {
    "MaritalStatus": {
        "field_name": "Group1",
        "values": {
            "Married": "Married",      # Excel value -> PDF export value
            "Unmarried": "Unmarried",
            "Separated": "Separated",
        }
    }
}
```

#### 6. Checkboxes

Map boolean columns to checkboxes:

```python
CHECKBOX_FIELD_MAPPING = {
    "IsVeteran": {
        "field_name": "(VeteranCheckbox)",
        "checked_value": "Yes",  # PDF export value when checked
    }
}
```

## Understanding PDF Form Fields

### AcroForm Field Types

1. **Text Fields** (`/Tx`): Simple text input
2. **Button Fields** (`/Btn`): Radio buttons and checkboxes
3. **Signature Fields** (`/Sig`): Digital signatures

### Radio Buttons vs Checkboxes

**Radio Buttons:**
- Multiple options, only one can be selected
- Field flag bit 15 (32768) is set
- Each option has an export value (e.g., "Purchase", "Refinance")

**Checkboxes:**
- Independent yes/no options
- Field flag bit 15 is NOT set
- Export value when checked (e.g., "Yes", "On", "1")
- Export value when unchecked is always "/Off"

### Discovering Export Values

Use the field extractor to find valid export values:

```bash
python field_extractor.py URLA-2019-Borrower-doc1.pdf --verbose
```

Look for the "Valid Options" column in the output.

## Data Validation

The tool validates:

- **SSN**: 9 digits or formatted (123-45-6789)
- **Phone**: 10 digits or formatted (555-123-4567)
- **Email**: Basic email format validation
- **ZIP**: 5 or 9 digits
- **Dates**: Valid date formats
- **Currency**: Numeric values
- **Radio values**: Must match configured options

Validation errors are logged but don't stop processing of other borrowers.

## Troubleshooting

### Issue: "Field not found in PDF"

**Cause:** Field name in `config.py` doesn't match actual PDF field name.

**Solution:**
1. Run `python field_extractor.py URLA-2019-Borrower-doc1.pdf --verbose`
2. Find the correct field name
3. Update `config.py` with the exact field name

### Issue: "Invalid radio value"

**Cause:** Excel value doesn't match any configured PDF export value.

**Solution:**
1. Run field extractor to see valid export values
2. Update `RADIO_FIELD_MAPPING` in `config.py` with correct export values
3. Or update Excel data to use valid values

### Issue: "Checkbox not checking"

**Cause:** Incorrect export value for checked state.

**Solution:**
1. Run field extractor with `--verbose` to see checkbox export values
2. Update `checked_value` in `CHECKBOX_FIELD_MAPPING`

### Issue: "PDF fields appear blank"

**Possible causes:**
1. Field names don't match
2. Data not being mapped correctly
3. PDF viewer not showing filled fields

**Solutions:**
1. Verify field names with field extractor
2. Run with `--verbose` to see mapping details
3. Try opening PDF in different viewer (Adobe Acrobat, Preview, Chrome)
4. Check if `/NeedAppearances` is set (done automatically by the tool)

### Issue: "Phone number not splitting correctly"

**Cause:** Phone number format not recognized.

**Solution:**
Ensure phone numbers in Excel are:
- 10 digits: `5551234567`
- Or formatted: `555-123-4567` or `(555) 123-4567`

## Advanced Usage

### Custom Field Mapping

To map a field not in the default config:

1. Add Excel column to your spreadsheet
2. Find PDF field name using field extractor
3. Add mapping to `config.py`:

```python
TEXT_FIELD_MAPPING = {
    # ... existing mappings
    "MyCustomField": "(ActualPDFFieldName)",
}
```

### Batch Processing Large Files

For processing 100+ borrowers:

```bash
# Use verbose logging to track progress
python main.py large_file.xlsx --verbose --log-file batch_processing.log
```

Monitor the log file in real-time:

```bash
tail -f batch_processing.log
```

### Extending to Other PDF Forms

To adapt this tool for other PDF forms:

1. Replace template PDF
2. Run field extractor on new PDF
3. Update `config.py` with new field mappings
4. Update `REQUIRED_COLUMNS` for new form requirements
5. Test with dry run: `python main.py data.xlsx --dry-run`

## Best Practices

1. **Always run dry-run first** to validate data and mappings
2. **Keep backups** of your template PDF
3. **Test with 1-2 borrowers** before processing large batches
4. **Review generated PDFs** to ensure fields are filled correctly
5. **Use version control** for `config.py` to track mapping changes
6. **Document custom mappings** in comments

## File Size Considerations

- Template PDF: ~265 KB
- Filled PDF: ~265-270 KB (minimal size increase)
- 100 filled PDFs: ~26-27 MB

## Security Notes

- **Never commit sensitive data** (SSNs, personal information) to version control
- **Add `*.xlsx`, `*.csv`, `output_pdfs/`, `*.log`** to `.gitignore`
- **Encrypt Excel files** containing borrower data
- **Securely delete** temporary files after processing
- **Follow HIPAA/compliance** requirements for your organization

## Logging

Logs include:
- Processing start/end times
- Validation errors and warnings
- Field mapping details (verbose mode)
- Success/failure for each borrower
- Summary statistics

Log files are created in the project directory by default.

## Performance

- **Processing speed**: ~1-2 seconds per PDF
- **Memory usage**: ~50-100 MB for typical batches
- **Recommended batch size**: 100-500 borrowers per run

## Support and Maintenance

### Common Maintenance Tasks

**Update field mappings:**
```bash
# Re-inspect PDF if form changes
python field_extractor.py new_template.pdf --generate-config
```

**Validate configuration:**
```bash
# Dry run catches config errors
python main.py test_data.xlsx --dry-run
```

**Export field documentation:**
```bash
# Create reference documentation
python field_extractor.py URLA-2019-Borrower-doc1.pdf --csv field_reference.csv
```

## License

Internal tool for authorized use only.

## Version History

- **v1.0** (2026-03-06): Initial release
  - Text field filling
  - Radio button and checkbox support
  - Data validation
  - Field extraction tool
  - Comprehensive logging

## Contact

For questions or issues, contact your development team.
