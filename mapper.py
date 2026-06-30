import csv
import io
import xml.etree.ElementTree as ET
from typing import Any


def parse_csv(text: str) -> list[dict[str, Any]]:
    return [dict(row) for row in csv.DictReader(io.StringIO(text))]


def to_xml(transactions_csv: str, accounts_csv: str, currencies_csv: str) -> str:
    txs = parse_csv(transactions_csv)
    accounts = {r["account_id"]: r for r in parse_csv(accounts_csv)}
    currencies = {r["code"]: r for r in parse_csv(currencies_csv)}

    root = ET.Element("Payments")
    seen_tx: set[str] = set()

    for tx in txs:
        tx_id = tx.get("tx_id")
        if not tx_id or tx_id in seen_tx:
            continue
        seen_tx.add(tx_id)

        payment = ET.SubElement(root, "Payment")
        account = accounts.get(tx.get("account_id"), {})
        currency = currencies.get(tx.get("currency"), {})

        ET.SubElement(payment, "Id").text = tx_id
        ET.SubElement(payment, "AccountIban").text = account.get("iban")
        ET.SubElement(payment, "Bic").text = account.get("bic")
        ET.SubElement(payment, "Currency").text = tx.get("currency")
        ET.SubElement(payment, "CurrencyName").text = currency.get("name")
        ET.SubElement(payment, "Amount").text = tx.get("amount")

    return ET.tostring(root, encoding="unicode")
