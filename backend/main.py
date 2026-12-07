
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.services.text_service import check_text as run_text_check
from backend.services.audio_service import transcribe_audio
from url.predict import predict_url

app = FastAPI(title="ScamShield AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
        "https://scamshield-frontend-f9op.onrender.com",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextCheckRequest(BaseModel):
    text: str


class URLCheckRequest(BaseModel):
    url: str


@app.get("/")
def home():
    return {"status": "ScamShield running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/check-text")
def api_check_text(request: TextCheckRequest):
    return run_text_check(request.text)


@app.post("/api/check-url")
def api_check_url(request: URLCheckRequest):
    try:
        return predict_url(request.url)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/api/transcribe-audio")
def api_transcribe_audio(file: UploadFile = File(...)):
    try:
        return transcribe_audio(file)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    finally:
        file.file.close()


@app.post("/check-text")
def legacy_check_text(message: str):
    return run_text_check(message)
