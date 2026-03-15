#!/usr/bin/env python3
"""
Generate N sample borrower records using Faker and write to CSV.
Usage:
    python generate_csv.py          # generates 10 records (default)
    python generate_csv.py 50       # generates 50 records
    python generate_csv.py 100 my_borrowers.csv  # custom output file
"""

import csv
import random
import sys
from faker import Faker

fake = Faker("en_US")

# ============================================================================
# VALID VALUES (must match PDF export values in fill_1003.py)
# ============================================================================

CITIZENSHIPS    = ["U.S. Citizen", "Permanent Resident Alien", "Non-Permanent Resident Alien"]
MARITAL_STATUSES = ["Married", "Unmarried", "Separated"]
CREDIT_TYPES    = ["Individual", "Joint"]
LOAN_PURPOSES   = ["Purchase", "Refinance"]
OCCUPANCY_TYPES = ["Primary", "Secondary", "Investment"]
MIDDLE_NAMES    = ["James", "Marie", "Lee", "Ann", "Michael", "Lynn", "David", "Grace", ""]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def fake_phone() -> str:
    """Generate a 10-digit phone number string."""
    return fake.numerify("##########")

def fake_optional_phone() -> str:
    """50% chance of generating a phone number."""
    return fake_phone() if random.random() > 0.5 else ""

def fake_optional_unit() -> str:
    """40% chance of generating a unit number."""
    if random.random() > 0.6:
        return random.choice(["Apt", "Unit", "Suite"]) + " " + fake.bothify("##?")
    return ""

def fake_income() -> dict:
    """Generate realistic income breakdown."""
    base        = random.randrange(3000, 15000, 500)
    overtime    = random.choice([0, 0, 0, random.randrange(200, 2000, 100)])
    bonus       = random.choice([0, 0, random.randrange(100, 1500, 100)])
    commission  = random.choice([0, 0, random.randrange(100, 2000, 100)])
    total       = base + overtime + bonus + commission
    return {
        "BaseIncome":         str(base),
        "OvertimeIncome":     str(overtime),
        "BonusIncome":        str(bonus),
        "CommissionIncome":   str(commission),
        "MonthlyIncomeTotal": str(total),
    }

def generate_row() -> dict:
    """Generate one borrower row with all CSV columns."""
    first  = fake.first_name()
    last   = fake.last_name()
    middle = random.choice(MIDDLE_NAMES)
    full   = f"{first} {middle} {last}".replace("  ", " ").strip()

    ssn = fake.ssn().replace("-", "")

    dob = fake.date_of_birth(minimum_age=21, maximum_age=70).strftime("%m/%d/%Y")

    income = fake_income()

    emp_start = fake.date_between(start_date="-20y", end_date="-1y").strftime("%m/%d/%Y")

    loan_amount  = random.randrange(100000, 950000, 5000)
    total_assets = random.randrange(50000, 500000, 10000)

    row = {
        # -- Identity --
        "FirstName":    first,
        "LastName":     last,
        "FullName":     full,
        "SSN":          ssn,
        "Email":        fake.email(),
        "CellPhone":    fake_phone(),
        "HomePhone":    fake_optional_phone(),
        "WorkPhone":    fake_optional_phone(),
        "DateOfBirth":  dob,

        # -- Loan/Credit --
        "Citizenship":   random.choice(CITIZENSHIPS),
        "MaritalStatus": random.choice(MARITAL_STATUSES),
        "TypeOfCredit":  random.choice(CREDIT_TYPES),
        "LenderLoanNo":  fake.bothify("LN-########"),
        "AgencyCaseNo":  fake.bothify("###-#######-###"),

        # -- Current Address --
        "CurrentStreet":  fake.street_address(),
        "CurrentUnit":    fake_optional_unit(),
        "CurrentCity":    fake.city(),
        "CurrentState":   fake.state_abbr(),
        "CurrentZIP":     fake.zipcode(),
        "CurrentCountry": "US",

        # -- Employment --
        "EmployerName":        fake.company(),
        "EmployerTitle":       fake.job(),
        "EmployerPhone":       fake_phone(),
        "EmployerStreet":      fake.street_address(),
        "EmployerUnit":        fake_optional_unit(),
        "EmployerCity":        fake.city(),
        "EmployerState":       fake.state_abbr(),
        "EmployerZIP":         fake.zipcode(),
        "EmployerCountry":     "US",
        "EmploymentStartDate": emp_start,

        # -- Income --
        **income,

        # -- Assets & Loan --
        "TotalAssets": str(total_assets),
        "LoanAmount":  str(loan_amount),

        # -- Property --
        "PropertyAddress": fake.street_address(),
        "PropertyCity":    fake.city(),
        "PropertyState":   fake.state_abbr(),
        "PropertyZIP":     fake.zipcode(),
        "LoanPurpose":     random.choice(LOAN_PURPOSES),
        "OccupancyType":   random.choice(OCCUPANCY_TYPES),
    }
    return row

# ============================================================================
# MAIN
# ============================================================================

def main():
    n           = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    output_file = sys.argv[2] if len(sys.argv) > 2 else "sample_borrowers.csv"

    columns = [
        "FirstName", "LastName", "FullName", "SSN", "Email",
        "CellPhone", "HomePhone", "WorkPhone", "DateOfBirth",
        "Citizenship", "MaritalStatus", "TypeOfCredit",
        "CurrentStreet", "CurrentUnit", "CurrentCity", "CurrentState", "CurrentZIP", "CurrentCountry",
        "EmployerName", "EmployerTitle", "EmployerPhone",
        "EmployerStreet", "EmployerUnit", "EmployerCity", "EmployerState", "EmployerZIP", "EmployerCountry",
        "EmploymentStartDate",
        "MonthlyIncomeTotal", "BaseIncome", "OvertimeIncome", "BonusIncome", "CommissionIncome",
        "TotalAssets", "LoanAmount",
        "PropertyAddress", "PropertyCity", "PropertyState", "PropertyZIP",
        "LoanPurpose", "OccupancyType",
        "LenderLoanNo", "AgencyCaseNo",
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for _ in range(n):
            writer.writerow(generate_row())

    print(f"✓ Generated {n} borrower records → {output_file}")


if __name__ == "__main__":
    main()
