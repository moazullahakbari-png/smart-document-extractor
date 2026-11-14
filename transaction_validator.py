import re
from  decimal import Decimal , InvalidOperation

def is_valid_numeric(value):
    if value is None or not str(value).strip():
        return True

    value = str(value).strip()

    # Allow correctly formatted thousands separators
    if "," in value:
        if not re.fullmatch(
            r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?",
            value
        ):
            return False

        value = value.replace(",", "")

    try:
        number = Decimal(value)
        return number.is_finite()

    except InvalidOperation:
        return False



def find_invalid_numeric_values(transactions):
    invalid_rows = []

    numeric_fields = ["amount", "fee"]

    for row_number, row in enumerate(transactions, start=1):
        invalid_fields = {}

        for field in numeric_fields:
            value = row.get(field)

            # Empty values are handled by Missing Fields
            if value is None or not str(value).strip():
                continue

            if not is_valid_numeric(value):
                invalid_fields[field] = value

        if invalid_fields:
            invalid_rows.append({
                "row": row_number,
                "transaction": row,
                "invalid_fields": invalid_fields
            })

    return invalid_rows



def find_duplicates(transactions):

    id_counts = {}

# count how many times each transaction ID appears 
    for row in transactions:

        transaction_id = row.get("transaction_id")

        if not transaction_id:
            continue

        id_counts[transaction_id] = id_counts.get(transaction_id, 0) + 1

# find duplicates based on transaction ID
    duplicates = []
    for row in transactions:
        transaction_id = row.get("transaction_id")

        if not transaction_id:
            continue
        if id_counts[transaction_id] > 1:
            duplicates.append(row)

    return duplicates

def find_missing_fields(transactions):

    required_fields = ["date", "type", "asset", "amount"]

    incomplete = []

    for row in transactions:

        missing = []

        for field in required_fields:
            if not row.get(field) or not str(row[field]).strip():
                missing.append(field)

        if missing:
            incomplete.append({
                "transaction": row,
                "missing_fields": missing
            })

    return incomplete

def add_review_flags(
    transactions,
    duplicates,
    incomplete,
    invalid_numeric=None
):
    duplicate_ids = {id(row) for row in duplicates}

    missing_by_id = {
        id(item["transaction"]): item["missing_fields"]
        for item in incomplete
    }

    invalid_by_id = {}

    if invalid_numeric:
        invalid_by_id = {
            id(item["transaction"]): item["invalid_fields"]
            for item in invalid_numeric
        }

    for row in transactions:
        flags = []

        if id(row) in duplicate_ids:
            flags.append("Duplicate transaction")

        missing = missing_by_id.get(id(row), [])

        for field in missing:
            flags.append(f"Missing {field}")

        invalid_fields = invalid_by_id.get(id(row), {})

        for field in invalid_fields:
            flags.append(f"Invalid {field}")

        row["review_flags"] = "; ".join(flags) if flags else "OK"

    return transactions
