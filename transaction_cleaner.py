
def clean_transactions(transactions):
    cleaned_data = []

    for row in transactions:
        cleaned_row = {}

        for column, value in row.items():

            if value is None:
                cleaned_row[column] = None
                continue

            if isinstance(value, str):
                value = value.strip()

                if value == "":
                    value = None

                elif column == "asset":
                    value = value.upper()

                elif column == "type":
                    value = value.upper()

            cleaned_row[column] = value

        cleaned_data.append(cleaned_row)

    return cleaned_data
