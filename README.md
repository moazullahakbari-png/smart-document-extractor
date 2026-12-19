# Web3 Operations Assistant

### Transaction Analyzer

Analyze cryptocurrency exchange transaction files, identify duplicates and incomplete records, validate numeric values, and export organized reports for review.

Web3 Operations Assistant is a Python-based data processing tool designed to help simplify transaction file review and reconciliation workflows.

## Features

- Upload supported CSV, Excel (`.xlsx`), TXT, and PDF files.
- Parse transaction data from supported file formats.
- Automatically recognize common transaction column names and exchange-specific variations.
- Clean transaction values and normalize fields.
- Detect duplicate transaction records.
- Identify missing fields and incomplete records.
- Validate numeric values, including transaction amounts and fees.
- Detect conflicting alternative column names.
- Preserve additional fields from the original data.
- Export organized Excel reports for further review.

## Reports

The generated Excel workbook can include separate sheets for:

- Transactions
- Duplicates
- Incomplete Records
- Missing Fields
- Invalid Numeric Values
- Column Conflicts

These reports help users identify records that may require further investigation or correction.

## Supported File Formats

| Format | Supported Use                                 |
| ------ | --------------------------------------------- |
| CSV    | Transaction data processing                   |
| XLSX   | Excel transaction files                       |
| TXT    | Supported structured text files               |
| PDF    | Available text and supported table extraction |

PDF extraction depends on document structure. Complex layouts and scanned documents may require additional review.

## Important Limitations

- Exchange files may use different column names and data structures.
- Automatically detected columns and transaction records should be reviewed.
- The tool identifies potential data issues but does not independently verify blockchain transactions.
- It does not provide tax, accounting, or financial advice.
- Output reports should be checked before being used in accounting or reconciliation workflows.

## Privacy and Data Handling

The application is designed for in-memory file processing and does not intentionally maintain a database of uploaded transaction files.

However, hosting platform policies, application logs, temporary processing behavior, and deployment configuration may affect data handling.

**Do not upload real client financial records, private information, or sensitive transaction data to a public demo.** Use synthetic or anonymized sample files until the hosting environment and applicable data protection requirements have been reviewed.

## Technology

- Python
- Streamlit
- CSV processing
- OpenPyXL
- PyMuPDF
- PyPDF
- Tesseract OCR

## Project Links

**Deployment status:** Public deployment is pending server setup. A local demo is available for review.

[View the source code on GitHub](https://github.com/moazullahakbari-png/smart-document-extractor)

