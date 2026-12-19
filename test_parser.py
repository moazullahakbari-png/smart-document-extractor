from transaction_validator import (
    find_duplicates,
    find_missing_fields,
    add_review_flags,
    is_valid_numeric,
    find_invalid_numeric_values
)

from transaction_cleaner import clean_transactions

from transaction_parser import (
    read_transactions,
    normalize_transactions,
    find_column_conflicts
)

data = read_transactions("tests/sample_inputs/test_exchange.csv")

clean_data = normalize_transactions(data)

cleaned_data = clean_transactions(clean_data)

print("\nCleaned Transactions:")
print(cleaned_data)

for row in cleaned_data:
    print(row)


duplicates = find_duplicates(cleaned_data)

print("Duplicate Transactions:")



incomplete = find_missing_fields(cleaned_data)
assert len(cleaned_data) == 4
assert len(duplicates) == 2
assert len(incomplete) == 1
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
assert valid_count == 2

assert reviewed_data[1]["review_flags"] == "OK"
assert reviewed_data[2]["review_flags"] == "OK"

print("Duplicate Transactions:", len(duplicates))
print("Incomplete Transactions:", len(incomplete))

for item in incomplete:
    print(item)

assert len(incomplete) == 1
assert incomplete[0]["missing_fields"] == ["amount"]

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

assert len(test_duplicates) == 3
assert all(
    row["transaction_id"] == "TX100"
    for row in test_duplicates
)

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

assert combined_reviewed[0]["review_flags"] == "Duplicate transaction"

assert combined_reviewed[1]["review_flags"] == "Duplicate transaction; Missing date; Missing asset; Missing amount"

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

normalized_headers = normalize_transactions(test_headers)

assert normalized_headers[0]["date"] == "2026-11-01"
assert normalized_headers[0]["type"] == "Buy"
assert normalized_headers[0]["asset"] == "BTC"
assert normalized_headers[0]["amount"] == "0.005"
assert normalized_headers[0]["fee"] == "0.0001"
assert normalized_headers[0]["transaction_id"] == "TX900"

print(normalized_headers)

alias_conflict_test  = [
    {
        "Date": "2026-11-01",
        "Timestamp": "2026-11-02",
        "Type": "Buy",
        "Asset": "BTC",
        "Amount": "0.005"
    }
]


alias_conflict_result = normalize_transactions(alias_conflict_test)

assert alias_conflict_result[0]["date"] == "2026-11-01"

print("Alias Conflict Normalization Result:", alias_conflict_result)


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
assert len(conflicts) == 1
assert conflicts[0]["field"] == "date"
print("\nColumn Conflicts:")
print(conflicts)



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

    assert is_valid_numeric(value) == (
        value in ["0.005", "1000", "1,000.50", "0"]
    )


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


assert len(invalid_values) == 1

assert invalid_values[0]["row"] == 2

assert invalid_values[0]["invalid_fields"] == {
    "amount": "0.005s",
    "fee": "abc"
}

print("\nInvalid Numeric Values:")
print(invalid_values)




test_data = [
    {
        "date": " 2026-11-14 ",
        "type": " buy ",
        "asset": " btc ",
        "amount": " 0.005 ",
        "fee": " 0.0001 "
    }
]

cleaned = clean_transactions(test_data)
assert len(cleaned) == 1
assert cleaned[0] == {
    "date": "2026-11-14",
    "type": "BUY",
    "asset": "BTC",
    "amount": "0.005",
    "fee": "0.0001"
}
print("\nData Cleaning Test:")
print(cleaned)

edge_case_data = [
    {
        "date": "   ",
        "type": " sell ",
        "asset": " eth ",
        "amount": "0",
        "fee": None
    }
]

edge_cleaned = clean_transactions(edge_case_data)
assert len(edge_cleaned) == 1

assert edge_cleaned[0] == {
    "date": None,
    "type": "SELL",
    "asset": "ETH",
    "amount": "0",
    "fee": None
}
print("\nData Cleaning Edge Case:")
print(edge_cleaned)

unknown_data = [
    {
        "date": "2026-11-14",
        "type": " buy ",
        "asset": " btc ",
        "amount": "0.005",
        "fee": "0.0001",
        "notes": "  Manual transaction  ",
        "exchange": " Binance "
    }
]

unknown_cleaned = clean_transactions(unknown_data)
assert len(unknown_cleaned) == 1

assert unknown_cleaned[0]["notes"] == "Manual transaction"
assert unknown_cleaned[0]["exchange"] == "Binance"

assert unknown_cleaned[0]["type"] == "BUY"
assert unknown_cleaned[0]["asset"] == "BTC"
print("\nUnknown Columns Test:")
print(unknown_cleaned)


# Parser Unknown Columns Test

parser_test_data = [
    {
        "Timestamp": "2026-11-14",
        "Coin": "BTC",
        "Quantity": "0.005",
        "Wallet": "Main Account",
        "Notes": "Manual transaction",
        "Exchange": "Binance"
    }
]

parser_result = normalize_transactions(parser_test_data)
assert len(parser_result) == 1

assert parser_result[0]["date"] == "2026-11-14"
assert parser_result[0]["asset"] == "BTC"
assert parser_result[0]["amount"] == "0.005"

assert parser_result[0]["wallet"] == "Main Account"
assert parser_result[0]["notes"] == "Manual transaction"
assert parser_result[0]["exchange"] == "Binance"
print("\nParser Unknown Columns Test:")
print(parser_result)

# Parser + Cleaner Integration Test

integration_result = clean_transactions(parser_result)
assert len(integration_result) == 1

assert integration_result[0]["date"] == "2026-11-14"
assert integration_result[0]["asset"] == "BTC"
assert integration_result[0]["amount"] == "0.005"

assert integration_result[0]["wallet"] == "Main Account"
assert integration_result[0]["notes"] == "Manual transaction"
assert integration_result[0]["exchange"] == "Binance"

print("\nParser + Cleaner Integration Test:")
print(integration_result)

# Cleaner Data Types Test

type_test_data = [
    {
        "asset": " btc ",
        "type": " buy ",
        "amount": " 0.005 ",
        "wallet": " Main Account "
    }
]

type_test_result = clean_transactions(type_test_data)
assert len(type_test_result) == 1

assert type_test_result[0]["asset"] == "BTC"
assert type_test_result[0]["type"] == "BUY"
assert type_test_result[0]["amount"] == "0.005"
assert type_test_result[0]["wallet"] == "Main Account"

print("\nCleaner Data Types Test:")
print(type_test_result)


# Automated Test: Remove Extra Spaces

sample_data = [
    {
        "asset": " BTC ",
        "type": " buy ",
        "amount": " 0.005 "
    }
]

result = clean_transactions(sample_data)

assert result[0]["asset"] == "BTC"
assert result[0]["type"] == "BUY"
assert result[0]["amount"] == "0.005"

print("Cleaning Test: PASSED")


# Automated Test: Empty Values

sample_data = [
    {
        "asset": "   ",
        "type": " sell ",
        "amount": "0.005"
    }
]

result = clean_transactions(sample_data)

assert result[0]["asset"] is None
assert result[0]["type"] == "SELL"
assert result[0]["amount"] == "0.005"

print("Empty Values Test: PASSED")

# Automated Test: Original Data Preservation

sample_data = [
    {
        "asset": " btc ",
        "type": " buy ",
        "amount": " 0.005 "
    }
]

original_data = sample_data.copy()

result = clean_transactions(sample_data)

assert sample_data == original_data
assert result[0]["asset"] == "BTC"

print("Original Data Test: PASSED")


# Automated Test: Preserve Data Types

sample_data = [
    {
        "asset": "btc",
        "amount": 0.005,
        "fee": 0.0001
    }
]

result = clean_transactions(sample_data)

assert isinstance(result[0]["amount"], float)
assert isinstance(result[0]["fee"], float)
assert result[0]["amount"] == 0.005

print("Data Types Test: PASSED")

# Automated Test: Column Normalization

sample_data = [
    {
        "Timestamp": "2026-12-01",
        "Side": "buy",
        "Coin": "btc",
        "Quantity": "0.005"
    }
]

result = normalize_transactions(sample_data)

assert result[0]["date"] == "2026-12-01"
assert result[0]["type"] == "buy"
assert result[0]["asset"] == "btc"
assert result[0]["amount"] == "0.005"

print("Parser Normalization Test: PASSED")

# Automated Test: Preserve Unknown Columns

sample_data = [
    {
        "Timestamp": "2026-12-01",
        "Coin": "BTC",
        "Wallet": " Main Account ",
        "Notes": " Manual transaction "
    }
]

result = normalize_transactions(sample_data)

assert result[0]["date"] == "2026-12-01"
assert result[0]["asset"] == "BTC"
assert result[0]["wallet"] == "Main Account"
assert result[0]["notes"] == "Manual transaction"

print("Unknown Columns Test: PASSED")

# Automated Test: Use Valid Alternative Column

sample_data = [
    {
        "Date": "",
        "Timestamp": "2026-12-05",
        "Asset": "BTC"
    }
]

result = normalize_transactions(sample_data)

assert result[0]["date"] == "2026-12-05"
assert result[0]["asset"] == "BTC"

print("Alternative Column Test: PASSED")


# Automated Test: Detect Column Conflicts

sample_data = [
    {
        "Date": "2026-12-01",
        "Timestamp": "2026-12-02"
    }
]

result = find_column_conflicts(sample_data)

assert len(result) == 1
assert result[0]["field"] == "date"
assert result[0]["columns"]["Date"] == "2026-12-01"
assert result[0]["columns"]["Timestamp"] == "2026-12-02"

print("Conflict Detection Test: PASSED")

# Automated Test: No Conflict

sample_data = [
    {
        "Date": "2026-12-01",
        "Timestamp": "2026-12-01"
    }
]

result = find_column_conflicts(sample_data)

assert result == []

print("No Conflict Test: PASSED")

# Automated Test: Empty Alternative Column

sample_data = [
    {
        "Date": "",
        "Timestamp": "2026-12-01"
    }
]

result = find_column_conflicts(sample_data)

assert result == []

print("Empty Alternative Column Test: PASSED")
