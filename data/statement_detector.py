# Statement Auto-Detection
# Identifies issuer, card type, and payment method from file structure and content

import pandas as pd
import re
import io

# Known patterns by issuer
ISSUER_PATTERNS = {
    "hdfc": {
        "markers": ["hdfc", "hdfcbank", "hdfc bank"],
        "header_hints": ["posting date", "transaction date", "domestic", "international"],
    },
    "icici": {
        "markers": ["icici", "icicibank", "icici bank"],
        "header_hints": ["transaction details", "cr/dr", "intl"],
    },
    "axis": {
        "markers": ["axis", "axisbank", "axis bank"],
        "header_hints": ["transaction particulars", "debit", "credit"],
    },
    "sbi": {
        "markers": ["sbi", "sbicard", "sbi card"],
        "header_hints": ["transaction description", "debit amount", "credit amount"],
    },
    "amex": {
        "markers": ["amex", "american express", "americanexpress"],
        "header_hints": ["reference", "amount", "description"],
    },
    "kotak": {
        "markers": ["kotak", "kotak mahindra"],
        "header_hints": ["narration", "txn amount"],
    },
    "hsbc": {
        "markers": ["hsbc"],
        "header_hints": ["posting date", "transaction date"],
    },
    "onecard": {
        "markers": ["onecard", "one card", "fpsl"],
        "header_hints": ["merchant", "category"],
    },
    "slice": {
        "markers": ["slice"],
        "header_hints": ["merchant name", "slice"],
    },
    "citi": {
        "markers": ["citi", "citibank"],
        "header_hints": ["transaction", "amount"],
    },
    "rbl": {
        "markers": ["rbl", "rbl bank"],
        "header_hints": ["transaction", "amount"],
    },
    "indusind": {
        "markers": ["indusind"],
        "header_hints": ["transaction", "amount"],
    },
    "yes": {
        "markers": ["yes bank", "yesbank"],
        "header_hints": ["transaction", "amount"],
    },
}

# UPI app patterns
UPI_PATTERNS = {
    "google_pay": {
        "markers": ["google pay", "gpay", "googlepay", "tez", "goog"],
        "header_hints": ["upi", "vpa", "upi id", "beneficiary", "paid to"],
    },
    "phonepe": {
        "markers": ["phonepe", "phone pe"],
        "header_hints": ["upi", "transaction id", "phonepe"],
    },
    "paytm": {
        "markers": ["paytm", "paytm payments", "paytm wallet"],
        "header_hints": ["wallet", "upi", "paytm", "paid to"],
    },
    "cred": {
        "markers": ["cred"],
        "header_hints": ["upi", "cred"],
    },
    "amazon_pay": {
        "markers": ["amazon pay", "amazonpay"],
        "header_hints": ["upi", "amazon"],
    },
    "whatsapp_pay": {
        "markers": ["whatsapp pay", "whatsapp"],
        "header_hints": ["upi"],
    },
    "generic_upi": {
        "markers": ["upi", "@ybl", "@paytm", "@oksbi", "@okaxis", "@okhdfcbank", "@axl"],
        "header_hints": ["upi ref", "upi/", "imps/", "neft/"],
    },
}


def parse_pdf(file_bytes, filename=""):
    """Extract tabular data from PDF statement."""
    try:
        import pdfplumber

        tables_data = []
        text_content = ""

        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                # Extract text for detection
                text_content += (page.extract_text() or "") + " "

                # Extract tables
                tables = page.extract_tables()
                for table in tables:
                    if table and len(table) > 1:
                        # Try to create DataFrame from table
                        try:
                            # First row as headers
                            headers = [str(h).strip() if h else f"col_{i}" for i, h in enumerate(table[0])]
                            data = table[1:]
                            df = pd.DataFrame(data, columns=headers)
                            if len(df) > 0:
                                tables_data.append(df)
                        except:
                            continue

        if tables_data:
            # Combine all tables
            combined = pd.concat(tables_data, ignore_index=True)
            return combined, text_content

        return None, text_content

    except Exception as e:
        return None, ""


def parse_excel(file_bytes, filename=""):
    """Parse Excel file."""
    try:
        df = pd.read_excel(io.BytesIO(file_bytes))
        return df, ""
    except Exception as e:
        return None, ""


def parse_csv(file_bytes, filename=""):
    """Parse CSV file."""
    try:
        # Try different encodings
        for encoding in ['utf-8', 'latin-1', 'cp1252']:
            try:
                df = pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)
                return df, ""
            except:
                continue
        return None, ""
    except Exception as e:
        return None, ""


def detect_statement_type(df, filename="", extra_text=""):
    """
    Detect statement type from DataFrame content and filename.
    Returns dict with type, issuer, display_name, confidence.
    """
    result = {
        'type': 'unknown',
        'issuer': None,
        'display_name': 'Unknown',
        'confidence': 0.0,
        'transactions': 0
    }

    if df is None or len(df) == 0:
        return result

    # Combine all text for searching
    filename_lower = filename.lower()
    headers_lower = ' '.join([str(c).lower() for c in df.columns])

    # Sample content from dataframe
    sample_text = ""
    for col in df.columns:
        try:
            sample_text += ' '.join(df[col].astype(str).head(20).tolist()) + ' '
        except:
            continue
    sample_text = sample_text.lower()

    all_text = f"{filename_lower} {headers_lower} {sample_text} {extra_text.lower()}"

    # Check for UPI first
    for upi_app, patterns in UPI_PATTERNS.items():
        markers_found = sum(1 for m in patterns['markers'] if m in all_text)
        headers_found = sum(1 for h in patterns['header_hints'] if h in headers_lower)

        score = markers_found * 0.3 + headers_found * 0.25

        if score > 0.25:
            result['type'] = 'upi'
            result['issuer'] = upi_app
            result['display_name'] = upi_app.replace('_', ' ').title()
            if upi_app == 'google_pay':
                result['display_name'] = 'Google Pay'
            elif upi_app == 'generic_upi':
                result['display_name'] = 'UPI'
            result['confidence'] = min(0.95, score + 0.4)
            result['transactions'] = len(df)
            return result

    # Check for credit card issuers
    best_match = None
    best_score = 0

    for issuer, patterns in ISSUER_PATTERNS.items():
        score = 0

        markers_found = sum(1 for m in patterns['markers'] if m in all_text)
        score += markers_found * 0.35

        headers_found = sum(1 for h in patterns['header_hints'] if h in headers_lower)
        score += headers_found * 0.2

        if score > best_score:
            best_score = score
            best_match = issuer

    if best_match and best_score > 0.2:
        result['type'] = 'credit_card'
        result['issuer'] = best_match
        result['display_name'] = f"{best_match.upper()} Credit Card"
        result['confidence'] = min(0.95, best_score + 0.3)
        result['transactions'] = len(df)
        return result

    # Fallback: check if it looks like transaction data
    has_amount = any(
        'amount' in str(c).lower() or 'amt' in str(c).lower() or
        'debit' in str(c).lower() or 'credit' in str(c).lower() or
        'inr' in str(c).lower()
        for c in df.columns
    )
    has_date = any('date' in str(c).lower() for c in df.columns)

    if has_amount and has_date:
        result['type'] = 'credit_card'
        result['display_name'] = 'Credit Card'
        result['confidence'] = 0.4
        result['transactions'] = len(df)

    return result


def parse_and_detect(uploaded_file):
    """
    Parse uploaded file and detect statement type.
    Returns: (detection_result, dataframe)
    """
    filename = uploaded_file.name
    file_bytes = uploaded_file.read()
    uploaded_file.seek(0)  # Reset for potential re-read

    ext = filename.lower().split('.')[-1]

    df = None
    extra_text = ""

    if ext == 'pdf':
        df, extra_text = parse_pdf(file_bytes, filename)
    elif ext in ['xlsx', 'xls']:
        df, extra_text = parse_excel(file_bytes, filename)
    elif ext == 'csv':
        df, extra_text = parse_csv(file_bytes, filename)
    else:
        return {
            'type': 'unsupported',
            'issuer': None,
            'display_name': 'Unsupported Format',
            'confidence': 0.0,
            'transactions': 0,
            'error': f'Unsupported file type: {ext}'
        }, None

    if df is None:
        return {
            'type': 'error',
            'issuer': None,
            'display_name': 'Could Not Parse',
            'confidence': 0.0,
            'transactions': 0,
            'error': 'Failed to parse file'
        }, None

    detection = detect_statement_type(df, filename, extra_text)

    return detection, df


def normalize_transactions(df, source_name):
    """
    Normalize transaction DataFrame to standard format:
    date, description, amount, source
    """
    if df is None or len(df) == 0:
        return None

    # Find date column
    date_col = None
    for c in df.columns:
        c_lower = str(c).lower()
        if any(x in c_lower for x in ['date', 'txn', 'transaction']):
            date_col = c
            break

    # Find description column
    desc_col = None
    for c in df.columns:
        c_lower = str(c).lower()
        if any(x in c_lower for x in ['desc', 'narration', 'particular', 'merchant', 'detail', 'beneficiary', 'paid to']):
            desc_col = c
            break

    # Find amount column
    amt_col = None
    for c in df.columns:
        c_lower = str(c).lower()
        if any(x in c_lower for x in ['amount', 'amt', 'debit', 'value', 'inr']):
            amt_col = c
            break

    if not all([date_col, desc_col, amt_col]):
        # Try positional fallback for 3-column CSVs
        if len(df.columns) >= 3:
            date_col = df.columns[0]
            desc_col = df.columns[1]
            amt_col = df.columns[2]
        else:
            return None

    try:
        result = pd.DataFrame({
            'date': pd.to_datetime(df[date_col], errors='coerce'),
            'description': df[desc_col].astype(str),
            'amount': pd.to_numeric(
                df[amt_col].astype(str)
                .str.replace(',', '')
                .str.replace('₹', '')
                .str.replace('INR', '')
                .str.replace('Rs', '')
                .str.replace('.', '')
                .str.strip(),
                errors='coerce'
            ).abs(),
            'source': source_name
        })

        # Drop rows with invalid data
        result = result.dropna(subset=['amount'])
        result = result[result['amount'] > 0]

        return result

    except Exception as e:
        return None
