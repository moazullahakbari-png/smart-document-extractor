def clean_transactions(transactions):
    cleaned_data = []

    for row in transactions:
        cleaned_row = {}

        for column, value in row.items():
            if isinstance(value, str):
                value = value.strip()

            if value == "":
                value = None

            cleaned_row[column] = value

        cleaned_data.append(cleaned_row)

    return cleaned_data
