import csv
COLUMN_MAP = {
    # Date
    "date": "date",
    "timestamp": "date",
    "created_at": "date",
    "transaction_date": "date",
    "trade_date": "date",
    "datetime": "date",
    "trade_time": "date",

    # Transaction type
    "type": "type",
    "side": "type",
    "transaction_type": "type",
    "operation": "type",
    "action": "type",
    "order_side": "type",


    # Asset
    "asset": "asset",
    "coin": "asset",
    "symbol": "asset",
    "base_asset": "asset",

    # Amount
    "amount": "amount",
    "quantity": "amount",
    "qty": "amount",
    "executed_qty": "amount",
    "filled_amount": "amount",

    # Fee
    "fee": "fee",
    "commission": "fee",
    "trading_fee": "fee",

    # Transaction ID
    "transaction_id": "transaction_id",
    "transactionid": "transaction_id",
    "tx_id": "transaction_id",
    "txid": "transaction_id",
    "id": "transaction_id",
    "trade_id": "transaction_id"
}


def find_column_conflicts(transactions):

    conflicts = []

    for row_number, row in enumerate(transactions, start=1):

        mapped_columns = {}

        for column, value in row.items():

            normalized_column = (
                column.strip().lower().replace(" ", "_")
            )

            standard_name = COLUMN_MAP.get(normalized_column)

            if not standard_name:
                continue

            if value is None or not str(value).strip():
                continue

            value = str(value).strip()

            if standard_name not in mapped_columns:
                mapped_columns[standard_name] = {
                    column: value
                }

            else:
                mapped_columns[standard_name][column] = value

        for standard_name, sources in mapped_columns.items():

            unique_values = set(sources.values())

            if len(unique_values) > 1:
                conflicts.append({
                    "row": row_number,
                    "field": standard_name,
                    "columns": sources
                })

    return conflicts


def read_transactions(filename):

    transactions = []

    with open(filename, "r", encoding="utf-8-sig") as file:

        reader = csv.DictReader(file)

        for row in reader:
            transactions.append(row)

    return transactions
def normalize_transactions(transactions):

    normalized_data = []

    for row in transactions:

        normalized_row = {}

        for column, value in row.items():

            column = column.strip().lower().replace(" ", "_")

            standard_name = COLUMN_MAP.get(column)

            if not standard_name:
                if isinstance(value,str):
                    value = value.strip()

                    if value == "":
                        value = None

                normalized_row[column] = value
                continue


            #ignore empty values
            if value is None or not str(value).strip():
                continue
            value = str(value).strip()

            # keep the first non-empty value for each standard name
            if standard_name not in normalized_row:
                normalized_row[standard_name] = value.strip() if isinstance(value, str) else value
        normalized_data.append(normalized_row)
    return normalized_data


