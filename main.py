import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse, JSONResponse

app = FastAPI()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "dental-booking-verify")

@app.get("/webhook", response_class=PlainTextResponse)
def verify_webhook(
    hub_mode: str | None = None,
    hub_challenge: str | None = None,
    hub_verify_token: str | None = None,
):
    # Meta sends:
    # hub.mode=subscribe
    # hub.challenge=<random>
    # hub.verify_token=<your verify token>
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN and hub_challenge:
        return hub_challenge

    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_webhook(request: Request):
    payload = await request.json()

    # ✅ هنا تقدر تسجل/تعالج الرسائل
    # مثال: استخراج الرسائل الواردة
    # ملاحظة: الهيكل قد يختلف حسب نوع الحدث
    try:
        entries = payload.get("entry", [])
        for entry in entries:
            changes = entry.get("changes", [])
            for change in changes:
                value = change.get("value", {})
                messages = value.get("messages", [])
                for msg in messages:
                    sender = msg.get("from")
                    text = (msg.get("text") or {}).get("body")
                    print("INBOUND:", sender, text)
    except Exception as e:
        print("Parse error:", e)

    return JSONResponse({"status": "ok"})