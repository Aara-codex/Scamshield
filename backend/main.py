
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.services.text_service import check_text as run_text_check

app = FastAPI(title="ScamShield AI")

# Allow the local frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models
class TextCheckRequest(BaseModel):
    text: str


# Home route
@app.get("/")
def home():
    return {"status": "ScamShield running"}


# Health check
@app.get("/health")
def health():
    return {"status": "healthy"}


# Text detection API
@app.post("/api/check-text")
def api_check_text(request: TextCheckRequest):
    return run_text_check(request.text)


# Legacy text endpoint
@app.post("/check-text")
def legacy_check_text(message: str):
    return run_text_check(message)


# Temporary URL baseline — NOT the trained URL ML model
BAD_URL_HINTS = [
    "bit.ly",
    "tinyurl",
    ".xyz",
    ".top",
    "login-",
    "-verify",
]


@app.post("/check-url")
def check_url(url: str):
    hits = [
        hint for hint in BAD_URL_HINTS
        if hint in url.lower()
    ]

    if not url.lower().startswith("https://"):
        hits.append("no https")

    score = min(100, len(hits) * 35)

    return {
        "verdict": "Suspicious" if score >= 35 else "Looks OK",
        "risk_score": score,
        "triggers": hits,
    }
