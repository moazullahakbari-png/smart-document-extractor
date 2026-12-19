from openpyxl import Workbook, load_workbook
import fitz
import pytesseract
from PIL import Image
import streamlit as st

import csv
import io
import os
from zipfile import BadZipFile

from pypdf import PdfReader
from pypdf.errors import PdfReadError
from main import extract_data

from transaction_parser import (
    normalize_transactions,
    find_column_conflicts
)
from transaction_cleaner import clean_transactions

from transaction_validator import (
    find_duplicates,
    find_missing_fields,
    add_review_flags,
    find_invalid_numeric_values
)

if os.name == "nt":
    tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    if os.path.exists(tesseract_path):
        pytesseract.pytesseract.tesseract_cmd = tesseract_path


st.title("Web3 Operations Assistant")

st.subheader("Transaction Analyzer")

st.write(
     "Analyze exchange transaction files, "
     "identify duplicates and missing information, "
     "and export organized reports."
)

st.caption(
    "CSV analysis • Data validation • Excel and CSV reports"
)

st.divider()


with st.expander("Supported files and current limits"):
    st.markdown("""
    **Supported files**
    - TXT: Simple field-and-value text
    - CSV: Tables with column headers
    - PDF: Text-based and scanned PDF documents (English OCR)

    **Current limits**
    - OCR works best with clear, printed English text.
    - Complex PDF layouts and tables may not be preserved accurately.
    - Please review extracted data before using it.
    """)


uploaded_files = st.file_uploader(
    "Choose documents",
    type=["txt", "csv", "pdf", "xlsx"],
    accept_multiple_files=True
)
for file_index, uploaded_file in enumerate(uploaded_files or []):

    st.divider()
    st.subheader(f"File: {uploaded_file.name}")

    try:
        file_bytes = uploaded_file.getvalue()
        filename = uploaded_file.name.lower()
        original_name = os.path.splitext(uploaded_file.name)[0]
        output_filename = f"{original_name}_extracted.csv"

        # TXT processing
        if filename.endswith(".txt"):
            content = file_bytes.decode("utf-8-sig")
            data = extract_data(content)

            if not data:
                st.warning("No data found in the TXT file.")
                continue

            rows = [
                {"Field": key, "Value": value}
                for key, value in data.items()
            ]

            st.metric("Fields extracted", len(data))
            st.dataframe(rows, use_container_width=True)

            output = io.StringIO(newline="")
            writer = csv.writer(output)
            writer.writerow(["Field", "Value"])
            writer.writerows(data.items())

            st.download_button(
                "Download CSV",
                data=output.getvalue().encode("utf-8-sig"),
                file_name=output_filename,
                mime="text/csv",
                key=f"download_{file_index}"
            )


        # CSV and Excel processing
        elif filename.endswith((".csv", ".xlsx")):

            # Read CSV
            if filename.endswith(".csv"):
                content = file_bytes.decode("utf-8-sig")
                csv_reader = csv.reader(io.StringIO(content), strict=True)
                headers = next(csv_reader, None)
                if headers:
                    headers = [header.strip() for header in headers]
                    if len(headers) != len(set(headers)):
                        st.warning("The file contains duplicate column headers.")
                        continue
                    reader = csv.DictReader(io.StringIO(content),
                                            fieldnames=headers,
                                            strict=True)
                    next(reader, None)
                    rows = list(reader)
                else:
                    rows = []








            # Read Excel
            else:
                workbook = load_workbook(
                    io.BytesIO(file_bytes),
                    read_only=True,
                    data_only=True
                )

                worksheet = workbook.active
                excel_rows = worksheet.iter_rows(values_only=True)

                headers = next(excel_rows, None)

                if headers:
                    headers = [
                        str(header).strip() if header is not None else ""
                        for header in headers
                    ]

                    if len(headers) != len(set(headers)):
                        st.warning("The file contains duplicate column headers.")
                        workbook.close()
                        continue


                    rows = [
                        dict(zip(headers, row))
                        for row in excel_rows
                        if any(
                            value is not None and str(value).strip()
                            for value in row
                        )
                    ]
                else:
                    rows = []

                workbook.close()

            # Common validation for CSV and Excel
            if not headers or not any(headers):
                st.warning("The file has no column headers.")
                continue

            if not rows:
                st.warning("The file has no data rows.")
                continue

            # Detect column conflicts before normalization
            column_conflicts = find_column_conflicts(rows)

            # Show column conflict report
            st.subheader("Column Conflict Report")

            if column_conflicts:
                st.warning(
                    f"{len(column_conflicts)} column conflicts found. "
                    "These records require manual review."
                )

                st.dataframe(
                    column_conflicts,
                    use_container_width=True
                )
            else:
                st.success("No column conflicts found.")

            # Normalize transaction columns
            normalized_data = normalize_transactions(rows)


            # Clean transaction data
            cleaned_data = clean_transactions(normalized_data)

            # Validate transactions

            duplicates = find_duplicates(cleaned_data)
            incomplete = find_missing_fields(cleaned_data)

            invalid_numeric = find_invalid_numeric_values(
                cleaned_data
            )

            cleaned_data = add_review_flags(
                cleaned_data,
                duplicates,
                incomplete,
                invalid_numeric
            )


            # Show invalid numeric values
            st.subheader("Invalid Numeric Values")

            if invalid_numeric:
                st.warning(
                    f"{len(invalid_numeric)} transactions "
                    "contain invalid numeric values."
                )

                invalid_numeric_rows = [
                    {
                        **item["transaction"],
                        "Invalid Fields": ", ".join(
                            item["invalid_fields"].keys()
                        )
                    }
                    for item in invalid_numeric
                ]

                st.dataframe(
                    invalid_numeric_rows,
                    use_container_width=True
                )
            else:
                st.success("No invalid numeric values found.")


            # marks with colum conflicts
            conflict_row_numbers = {
                item["row"] for item in column_conflicts
            }

            for row_number, row in enumerate(cleaned_data, start=1):
                if row_number in conflict_row_numbers:
                    existing_flags = row.get("review_flags", "OK")

                    if existing_flags == "OK":
                        row["review_flags"] = "Column conflict"
                    else:
                        row["review_flags"] += "; Column conflict"


            duplicate_rows = {id(row) for row in duplicates}

            incomplete_rows = {
               id(item["transaction"])
                  for item in incomplete
            }


            conflict_rows = {
                id(cleaned_data[row_number - 1])
                for row_number in conflict_row_numbers
            }

            invalid_numeric_ids = {
                id(item["transaction"])
                for item in invalid_numeric
            }

            valid_count = sum(
                1 for row in cleaned_data
                if id(row) not in duplicate_rows
                and id(row) not in incomplete_rows
                and id(row) not in conflict_rows
                and id(row) not in invalid_numeric_ids
            )


            st.subheader("Transaction Analysis")
            col1,col2,col3,col4 = st.columns(4)
            col1.metric("Total",len(cleaned_data))
            col2.metric("Valid",valid_count)
            col3.metric("Duplicates", len(duplicates))
            col4.metric("Incomplete", len(incomplete))


            st.dataframe(
                cleaned_data,
                use_container_width=True
            )

            # Show duplicate transactions
            st.subheader("Duplicate Transactions")

            if duplicates:
                st.warning(f"{len(duplicates)} duplicate transactions found.")
                st.dataframe(duplicates, use_container_width=True)
            else:
                st.success("No duplicate transactions found.")

            # Show incomplete transactions
            st.subheader("Incomplete Transactions")

            if incomplete:
                st.warning(f"{len(incomplete)} incomplete transactions found.")

                incomplete_rows = [
                    {
                        **item["transaction"],
                        "Missing Fields": ", ".join(item["missing_fields"])
                    }
                    for item in incomplete
                ]

                st.dataframe(
                    incomplete_rows,
                    use_container_width=True
                )
            else:
                st.success("No missing required fields found.")





            # Define standard output columns
            standard_fields = [
            "date",
            "type",
            "asset",
            "amount",
            "fee",
            "transaction_id",
            "review_flags"
            ]

            extra_fields = []

            for row in cleaned_data:
                for field in row:
                    if field not in standard_fields and field not in extra_fields:
                        extra_fields.append(field)

            transaction_fields = standard_fields + extra_fields




            # Download normalized CSV
            output = io.StringIO(newline="")

            fieldnames = transaction_fields

            writer = csv.DictWriter(
                output,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(cleaned_data)

            st.download_button(
                "Download Analyzed CSV",
                data=output.getvalue().encode("utf-8-sig"),
                file_name=f"{original_name}_analyzed.csv",
                mime="text/csv",
                key=f"transaction_download_{file_index}"
            )


             # Create Excel workbook
            workbook = Workbook()

            # Sheet 1: All transactions
            transactions_sheet = workbook.active
            transactions_sheet.title = "Transactions"


            transactions_sheet.append(transaction_fields)

            for raw in cleaned_data:
                transactions_sheet.append([
            raw.get(field) for field in transaction_fields
            ])

            # Sheet 2: Duplicate transactions
            duplicates_sheet = workbook.create_sheet("Duplicates")
            duplicates_sheet.append(transaction_fields)

            for raw in duplicates:
                duplicates_sheet.append([
            raw.get(field) for field in transaction_fields
           ])

            # Sheet 3: Incomplete transactions
            incomplete_sheet = workbook.create_sheet("Incomplete")

            incomplete_fields = transaction_fields + ["Missing Fields"]
            incomplete_sheet.append(incomplete_fields)

            for item in incomplete:
                row = item["transaction"]

                incomplete_sheet.append(
                [row.get(field) for field in transaction_fields]
                + [", ".join(item["missing_fields"])]
                )

            # sheet 4 :invalid numric values
            invalid_sheet = workbook.create_sheet("Invalid Numeric")
            invalid_fields = ["Row"] + transaction_fields + ["Invalid Fields"]
            invalid_sheet.append(invalid_fields)
            for item in  invalid_numeric :
                row = item["transaction"]
                invalid_sheet.append(
                [item["row"]]
                +[row.get(field) for field in transaction_fields]
                + [", ".join(item["invalid_fields"].keys())])


            # sheet 5: Column Conflicts
            conflicts_sheet = workbook.create_sheet("Column Conflicts")
            conflicts_fields = ["Row", "Standard Field", "Conflicting Columns"]
            conflicts_sheet.append(conflicts_fields)

            for item in column_conflicts :
                conflicting_columns = ", ".join (f"{column}: {value}" for column, value in item["columns"].items())
                conflicts_sheet.append([
                item["row"],
                item["field"],
                conflicting_columns
                ])


            # Save workbook in memory
            output_excel = io.BytesIO()
             # Automatically adjust column widths in all worksheets
            for worksheet in workbook.worksheets:
                for column_cells in worksheet.columns:
                    max_length = max(
                        len(str(cell.value)) if cell.value is not None else 0
                        for cell in column_cells
                    )

                    column_letter = column_cells[0].column_letter
                    worksheet.column_dimensions[column_letter].width = min(max_length + 2, 40)
            workbook.save(output_excel)

            # Download Excel
            st.download_button(
            "Download Analyzed Excel",
            data=output_excel.getvalue(),
            file_name=f"{original_name}_analyzed.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"transaction_download_excel_{file_index}"
            )




        # PDF processing
        elif filename.lower().endswith(".pdf"):
            reader = PdfReader(io.BytesIO(file_bytes))

            if reader.is_encrypted:
                st.warning("This PDF is encrypted.")
                continue

            page_rows = []

            # Open the PDF for rendering pages as images
            pdf_document = fitz.open(
                stream=file_bytes,
                filetype="pdf"
            )

            try:
                for page_number, page in enumerate(
                    reader.pages, start=1
                ):
                    text = page.extract_text() or ""

                    # Use OCR when this page has no extractable text
                    if not text.strip():
                        pdf_page = pdf_document[page_number - 1]

                        pix = pdf_page.get_pixmap(
                            matrix=fitz.Matrix(2, 2),
                            alpha=False
                        )

                        image = Image.frombytes(
                            "RGB",
                            [pix.width, pix.height],
                            pix.samples
                        )

                        text = pytesseract.image_to_string(
                            image,
                            lang="eng"
                        )

                    if text.strip():
                        page_rows.append({
                            "Page": page_number,
                            "Text": text.strip()
                        })

            finally:
                pdf_document.close()

            if not page_rows:
                st.warning(
                    "No text could be extracted from this PDF."
                )
                continue

            st.metric("Pages with extracted text", len(page_rows))
            st.dataframe(page_rows, use_container_width=True)

            output = io.StringIO(newline="")
            writer = csv.DictWriter(
                output,
                fieldnames=["Page", "Text"]
            )
            writer.writeheader()
            writer.writerows(page_rows)

            st.download_button(
                "Download extracted PDF text",
                data=output.getvalue().encode("utf-8-sig"),
                file_name="extracted_pdf_text.csv",
                mime="text/csv",
                key=f"download_{file_index}"
            )

    except (
        UnicodeDecodeError,
        csv.Error,
        OSError,
        ValueError,
        PdfReadError,
        BadZipFile
    ) as error:
        st.error("Could not process this file. Please check the file format and contents.")