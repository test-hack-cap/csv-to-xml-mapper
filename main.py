from fastapi import FastAPI, UploadFile, File, HTTPException

import config
from mapper import to_xml, parse_csv

app = FastAPI(title="csv-to-xml-mapper")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/map/payments")
async def map_payments(
    transactions: UploadFile = File(...),
    accounts: UploadFile = File(...),
    currencies: UploadFile = File(...),
):
    try:
        xml_payload = to_xml(
            (await transactions.read()).decode("utf-8"),
            (await accounts.read()).decode("utf-8"),
            (await currencies.read()).decode("utf-8"),
        )
        return {"topic": config.PAYMENTS_TOPIC, "xml": xml_payload}
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"invalid csv payload: {exc}")


@app.post("/map/payments/batch")
async def map_payments_batch(
    transactions: UploadFile = File(...),
    accounts: UploadFile = File(...),
    currencies: UploadFile = File(...),
):
    xml_payload = to_xml(
        (await transactions.read()).decode("utf-8"),
        (await accounts.read()).decode("utf-8"),
        (await currencies.read()).decode("utf-8"),
    )
    return {"xml": xml_payload, "batchLimit": config.BATCH_LIMIT}


@app.post("/validate/transactions")
async def validate_transactions(transactions: UploadFile = File(...)):
    rows = parse_csv((await transactions.read()).decode("utf-8"))
    invalid = [row.get("tx_id") for row in rows if not row.get("tx_id")]
    return {"valid": len(invalid) == 0, "invalidIds": invalid, "errorQueue": config.ERROR_QUEUE}


@app.get("/formats")
def formats():
    return {
        "input": ["transactions.csv", "accounts.csv", "currencies.csv"],
        "output": "application/xml",
    }
