from transaction_validator import(
    find_duplicates,
    find_missing_fields,
    add_review_flags
)

from transaction_cleaner import clean_transactions
from transaction_validator import find_missing_fields
from transaction_parser import read_transactions
from transaction_parser import normalize_transactions

data = read_transactions("test_exchange.csv")

clean_data = normalize_transactions(data)

cleaned_data = clean_transactions(clean_data)

print("\nCleaned Transactions:")
print(cleaned_data)

for row in cleaned_data:
    print(row)

from transaction_validator import find_duplicates    
duplicates = find_duplicates(cleaned_data)

print("Duplicate Transactions:")

for row in duplicates:
    print(row)

incomplete = find_missing_fields(cleaned_data)
print("Incomplete Transactions:")
reviewed_data = add_review_flags(
    cleaned_data,
    duplicates,
    incomplete
)
print("Review flags:")
for row in reviewed_data:
    print(row ["transaction_id"],":" , row.get("review_flags", []))

duplicates_raws = {id(row) for row in duplicates}

incomplete_raws = {
    id(item["transaction"])
    for item in incomplete
}

valid_count = sum(
    1 for row in reviewed_data
    if id(row) not in duplicates_raws
    and id(row) not in incomplete_raws
)

print("Total Transactions:", len(reviewed_data))
print("Valid Transactions:", valid_count)
print("Duplicate Transactions:", len(duplicates))
print("Incomplete Transactions:", len(incomplete))

for item in incomplete:
    print(item)


test_data = [
    {
        "transaction_id": "TX100",
        "date": "2026-11-05",
        "type": "Buy",
        "asset": "BTC",
        "amount": "0.01"
    },
    {
        "transaction_id": "TX100",
        "date": "2026-11-06",
        "type": "Sell",
        "asset": "BTC",
        "amount": "0.02"
    },
    {
        "transaction_id": "TX100",
        "date": "2026-11-07",
        "type": "Buy",
        "asset": "ETH",
        "amount": "0.5"
    },
    {
        "transaction_id": None,
        "date": "2026-11-08",
        "type": "Deposit",
        "asset": "USDT",
        "amount": "50"
    }
]

test_duplicates = find_duplicates(test_data)

print("\nThird Test:")
print("Total:", len(test_data))
print("Duplicates:", len(test_duplicates))

for row in test_duplicates:
    print(row["transaction_id"], row["date"])


missing_test = {
    "transaction_id": "TX200",
    "date": None,
    "type": "",
    "asset": None,
    "amount": ""
}

test_incomplete = find_missing_fields([missing_test])

print("\nFourth Test:")
print(test_incomplete)

space_test = [
    {
        "transaction_id": "TX300",
        "date": "   ",
        "type": "Buy",
        "asset": "BTC",
        "amount": "   "
    }
]

cleaned_space_test = clean_transactions(space_test)

space_incomplete = find_missing_fields(cleaned_space_test)

print("\nFifth Test:")
print(cleaned_space_test)
print(space_incomplete)

empty_test = []

empty_duplicates = find_duplicates(empty_test)
empty_incomplete = find_missing_fields(empty_test)

empty_reviewed = add_review_flags(
    empty_test,
    empty_duplicates,
    empty_incomplete
)

print("\nSixth Test:")
print("Total:", len(empty_test))
print("Duplicates:", len(empty_duplicates))
print("Incomplete:", len(empty_incomplete))
print("Reviewed:", empty_reviewed)

id_test = [
    {"transaction_id": " TX400 "},
    {"transaction_id": "TX400"}
]

cleaned_id_test = clean_transactions(id_test)
id_duplicates = find_duplicates(cleaned_id_test)

print("\nSeventh Test:")
print("Cleaned IDs:", [
    row["transaction_id"] for row in cleaned_id_test
])
print("Duplicates:", len(id_duplicates))

unique_test = [
    {"transaction_id": "TX501"},
    {"transaction_id": "TX502"},
    {"transaction_id": "TX503"}
]

unique_duplicates = find_duplicates(unique_test)

print("\nEighth Test:")
print("Total:", len(unique_test))
print("Duplicates:", len(unique_duplicates))

zero_test = [
    {
        "transaction_id": "TX601",
        "date": "2026-11-10",
        "type": "Deposit",
        "asset": "USDT",
        "amount": "0",
        "fee": "0"
    }
]

zero_incomplete = find_missing_fields(zero_test)

print("\nNinth Test:")
print("Incomplete:", zero_incomplete)

combined_test = [
    {
        "transaction_id": "TX700",
        "date": "2026-11-10",
        "type": "Buy",
        "asset": "BTC",
        "amount": "0.01"
    },
    {
        "transaction_id": "TX700",
        "date": None,
        "type": "Sell",
        "asset": None,
        "amount": None
    }
]

combined_duplicates = find_duplicates(combined_test)
combined_incomplete = find_missing_fields(combined_test)

combined_reviewed = add_review_flags(
    combined_test,
    combined_duplicates,
    combined_incomplete
)

print("\nTenth Test:")

for row in combined_reviewed:
    print(row["transaction_id"], ":", row["review_flags"])


test_headers = [
    {
        "Created At": "2026-11-01",
        "Transaction Type": "Buy",
        "Coin": "BTC",
        "Executed Qty": "0.005",
        "Commission": "0.0001",
        "TX ID": "TX900"
    }
]

print(normalize_transactions(test_headers))

duplicate_header_test = [
    {
        "Date": "2026-11-01",
        "Timestamp": "2026-11-02",
        "Type": "Buy",
        "Asset": "BTC",
        "Amount": "0.005"
    }
]

print(normalize_transactions(duplicate_header_test))

from transaction_parser import find_column_conflicts

conflict_test = [
    {
        "Date": "2026-11-01",
        "Timestamp": "2026-11-02",
        "Type": "Buy",
        "Asset": "BTC",
        "Amount": "0.005"
    }
]


conflicts = find_column_conflicts(conflict_test)

print("\nColumn Conflicts:")
print(conflicts)


from transaction_validator import is_valid_numeric
numeric_tests = [
    "0.005",
    "1000",
    "1,000.50",
    "0",
    "0.005s",
    "abc",
    "NaN",
    "Infinity"
]

print("\nNumeric Validation Test:")

for value in numeric_tests:
    print(value, ":", is_valid_numeric(value))


from transaction_validator import find_invalid_numeric_values
numeric_transaction_test = [
    {
        "transaction_id": "TX801",
        "amount": "0.005",
        "fee": "0.0001"
    },
    {
        "transaction_id": "TX802",
        "amount": "0.005s",
        "fee": "abc"
    },
    {
        "transaction_id": "TX803",
        "amount": "1000",
        "fee": "0"
    }
]

invalid_values = find_invalid_numeric_values(
    numeric_transaction_test
)

print("\nInvalid Numeric Values:")
print(invalid_values)
