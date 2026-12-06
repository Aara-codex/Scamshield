
from fastapi import FastAPI
from pydantic import BaseModel

from backend.services.text_service import check_text as run_text_check

app = FastAPI(title="ScamShield AI")


# Request format for the frontend
class TextCheckRequest(BaseModel):
    text: str


@app.get("/")
def home():
    return {"status": "ScamShield running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# New ML-powered text detection endpoint
@app.post("/api/check-text")
def api_check_text(request: TextCheckRequest):
    return run_text_check(request.text)


# Keep the old endpoint working too
@app.post("/check-text")
def legacy_check_text(message: str):
    return run_text_check(message)


# Existing URL detection - preserved for now
BAD_URL_HINTS = [
    "bit.ly", "tinyurl", ".xyz", ".top",
    "login-", "-verify"
]


@app.post("/check-url")
def check_url(url: str):
    hits = [h for h in BAD_URL_HINTS if h in url.lower()]

    if not url.startswith("https"):
        hits.append("no https")

    score = min(100, len(hits) * 35)

    return {
        "verdict": "Suspicious" if score >= 35 else "Looks OK",
        "risk_score": score,
        "triggers": hits
    }
