"""
Banking Keywords Configuration.
Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

# Column header keywords that indicate debit/withdrawal
DEBIT_KEYWORDS = {
    'debit', 'withdrawal', 'withdraw', 'withdrawn', 'dr', 'dr.',
    'withdrawals', 'debit amt', 'debit amount',
    'money out', 'paid out', 'outflow',
    'débito', 'retiro', 'cargo', 'salida',
    'débit', 'retrait', 'sortie',
    'soll', 'abbuchung', 'auszahlung', 'lastschrift',
    'saque', 'saída',
    'debito', 'prelievo', 'addebito',
    'debet', 'opname', 'af',
    'निकासी', 'डेबिट',
    'مدين', 'سحب',
    '借方', '支出', '取款',
    '引出', '出金',
    '출금', '인출', '차변',
    'дебет', 'списание', 'расход',
    'borç', 'çekilen',
}

# Column header keywords that indicate credit/deposit
CREDIT_KEYWORDS = {
    'credit', 'deposit', 'deposited', 'cr', 'cr.',
    'deposits', 'credit amt', 'credit amount',
    'money in', 'paid in', 'inflow',
    'crédito', 'depósito', 'abono', 'entrada',
    'crédit', 'dépôt', 'entrée', 'versement',
    'haben', 'einzahlung', 'gutschrift',
    'credito', 'deposito', 'accredito',
    'storting', 'bij',
    'जमा', 'क्रेडिट',
    'دائن', 'إيداع',
    '贷方', '存入', '存款',
    '預入', '入金', '貸方',
    '입금', '대변',
    'кредит', 'зачисление', 'приход',
    'alacak', 'yatırılan',
}

BANKING_KEYWORDS = {
    'balance', 'transaction', 'statement', 'account',
    'particulars', 'description', 'narration', 'reference',
    'cheque', 'check', 'chq', 'ref', 'txn', 'amt',
    'opening balance', 'closing balance', 'available balance',
    'a/c', 'acc', 'acct', 'bal', 'trn', 'val',
    'saldo', 'transacción', 'cuenta', 'movimiento',
    'solde', 'compte', 'opération',
    'kontostand', 'buchung', 'konto',
    'transação', 'conta', 'extrato',
    'शेष', 'लेनदेन', 'खाता',
    'رصيد', 'حساب', 'معاملة',
    '余额', '交易', '账户', '对账单',
    '残高', '取引', '口座', '明細',
}


def is_bank_statement(text: str) -> bool:
    """Check if text contains banking keywords."""
    text_lower = text.lower()
    has_debit = any(kw in text_lower for kw in DEBIT_KEYWORDS)
    has_credit = any(kw in text_lower for kw in CREDIT_KEYWORDS)
    has_banking = any(kw in text_lower for kw in BANKING_KEYWORDS)
    if has_debit and has_credit:
        return True
    if has_banking and (has_debit or has_credit):
        return True
    return False


def detect_debit_credit_columns(headers: list) -> dict:
    """Detect which columns are debit/credit from header names."""
    result = {'debit_col': None, 'credit_col': None, 'balance_col': None}
    for i, header in enumerate(headers):
        h_lower = header.lower().strip()
        if any(kw in h_lower for kw in DEBIT_KEYWORDS):
            result['debit_col'] = i
        elif any(kw in h_lower for kw in CREDIT_KEYWORDS):
            result['credit_col'] = i
        elif 'balance' in h_lower or 'saldo' in h_lower or '余额' in h_lower:
            result['balance_col'] = i
    return result
