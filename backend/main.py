import os
import json
import hashlib
import secrets
from pathlib import Path
from typing import Dict

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY", "")
HF_BASE_URL = "https://router.huggingface.co/hf-inference/models"

# You can change model IDs anytime in the UI.
MODEL_CATALOG: Dict[str, str] = {
    "deepseek": "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
    "qwen": "Qwen/Qwen2.5-7B-Instruct",
    "gpt3_like": "openai-community/gpt2",
    "kimi_like": "moonshotai/Kimi-K2-Instruct",
}


class GenerateRequest(BaseModel):
    prompt: str
    model_key: str = "qwen"
    model_id_override: str = ""
    max_new_tokens: int = 300
    temperature: float = 0.7


class AuthRequest(BaseModel):
    username: str
    password: str


app = FastAPI(title="HF Space Chat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
users_file = Path(__file__).resolve().parent / "users.json"
sessions: Dict[str, str] = {}


def _read_users() -> Dict[str, str]:
    if not users_file.exists():
        return {}
    try:
        return json.loads(users_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _write_users(data: Dict[str, str]) -> None:
    users_file.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


@app.get("/")
async def home():
    return FileResponse(frontend_dir / "index.html")


@app.get("/signin")
async def signin_page():
    return FileResponse(frontend_dir / "signin.html")


@app.get("/signup")
async def signup_page():
    return FileResponse(frontend_dir / "signup.html")


@app.get("/api/health")
async def health():
    return {"ok": True}


@app.post("/api/auth/signup")
async def signup(req: AuthRequest):
    username = req.username.strip().lower()
    if len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    users = _read_users()
    if username in users:
        raise HTTPException(status_code=409, detail="Username already exists.")

    users[username] = _hash_password(req.password)
    _write_users(users)
    return {"ok": True, "message": "Account created. Please sign in."}


@app.post("/api/auth/signin")
async def signin(req: AuthRequest):
    username = req.username.strip().lower()
    users = _read_users()
    saved_hash = users.get(username)
    if not saved_hash or saved_hash != _hash_password(req.password):
        raise HTTPException(status_code=401, detail="Invalid username or password.")

    token = secrets.token_hex(16)
    sessions[token] = username
    return {"ok": True, "token": token, "username": username}


@app.post("/api/generate")
async def generate(req: GenerateRequest):
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")

    model_id = req.model_id_override.strip() or MODEL_CATALOG.get(req.model_key, MODEL_CATALOG["qwen"])
    endpoint = f"{HF_BASE_URL}/{model_id}"

    if not HF_API_KEY:
        return {
            "model_id": "demo-local-mode",
            "response": (
                "Demo response: your app is working locally. "
                "Add HF_API_KEY in .env to use Hugging Face models."
            ),
        }

    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    payload = {
        "inputs": req.prompt,
        "parameters": {
            "max_new_tokens": req.max_new_tokens,
            "temperature": req.temperature,
            "return_full_text": False,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(endpoint, headers=headers, json=payload)
            if response.status_code >= 400:
                key_hint = ""
                if response.status_code in (401, 403):
                    key_hint = " Check HF_API_KEY in .env and make sure the model is accessible with your account."
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Hugging Face API error: {response.text}.{key_hint}",
                )
            data = response.json()
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail=f"Network error: {exc}") from exc

    text = ""
    if isinstance(data, list) and data:
        first = data[0]
        if isinstance(first, dict):
            text = first.get("generated_text", "")
    elif isinstance(data, dict):
        text = data.get("generated_text", "")

    if not text:
        text = str(data)

    return {"model_id": model_id, "response": text}
