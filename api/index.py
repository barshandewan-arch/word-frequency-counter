"""FastAPI backend for the Word Frequency Counter web application.

Serves API routes under /api/* for Vercel serverless deployment and local dev.
"""

from pathlib import Path
from typing import Optional
from urllib.parse import parse_qsl, urlencode

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from api.analyzer import analyze_text
from api import supabase_client

app = FastAPI(
    title="Word Frequency Counter API",
    description="Python FastAPI backend with Supabase Auth & PostgreSQL persistence.",
    version="1.0.0",
)


@app.middleware("http")
async def vercel_rewrite_path_middleware(request, call_next):
    """Restore original /api/... path when Vercel rewrites to /api/index.py?__v_path=..."""
    v_path = request.query_params.get("__v_path")
    if v_path:
        clean_path = v_path.lstrip("/")
        request.scope["path"] = f"/api/{clean_path}"
        request.scope["raw_path"] = request.scope["path"].encode("utf-8")
        filtered_qs = [
            (k, v) for k, v in parse_qsl(request.scope.get("query_string", b"").decode("utf-8"))
            if k != "__v_path"
        ]
        request.scope["query_string"] = urlencode(filtered_qs).encode("utf-8")
    return await call_next(request)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=100_000)
    top_n: int = Field(default=5, ge=1, le=50)
    ignore_stop_words: bool = Field(default=False)
    save_history: bool = Field(default=True)


class AuthRequest(BaseModel):
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)
    full_name: str = Field(default="")


def _extract_bearer(authorization: Optional[str]) -> Optional[str]:
    if not authorization:
        return None
    parts = authorization.split(" ", 1)
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1].strip()
    return None


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "supabase_configured": supabase_client.is_supabase_configured(),
    }


@app.post("/api/auth/signup")
async def signup(payload: AuthRequest):
    if not supabase_client.is_supabase_configured():
        raise HTTPException(
            status_code=503,
            detail="Supabase is not configured. Set SUPABASE_URL and SUPABASE_ANON_KEY.",
        )
    try:
        data = await supabase_client.sign_up(
            email=payload.email.strip(),
            password=payload.password,
            full_name=payload.full_name.strip(),
        )
        return {
            "access_token": data.get("access_token"),
            "user": data.get("user"),
            "requires_email_confirmation": data.get("access_token") is None,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/auth/login")
async def login(payload: AuthRequest):
    if not supabase_client.is_supabase_configured():
        raise HTTPException(
            status_code=503,
            detail="Supabase is not configured. Set SUPABASE_URL and SUPABASE_ANON_KEY.",
        )
    try:
        data = await supabase_client.sign_in(
            email=payload.email.strip(),
            password=payload.password,
        )
        return {
            "access_token": data.get("access_token"),
            "user": data.get("user"),
        }
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.post("/api/auth/logout")
async def logout(authorization: Optional[str] = Header(default=None)):
    token = _extract_bearer(authorization)
    if token and supabase_client.is_supabase_configured():
        await supabase_client.sign_out(token)
    return {"status": "signed_out"}


@app.get("/api/auth/me")
async def me(authorization: Optional[str] = Header(default=None)):
    if not supabase_client.is_supabase_configured():
        return {"authenticated": False, "supabase_configured": False, "user": None}
    token = _extract_bearer(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Missing authorization token.")
    try:
        user = await supabase_client.get_user(token)
        return {"authenticated": True, "supabase_configured": True, "user": user}
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.post("/api/analyze")
async def analyze(
    payload: AnalyzeRequest,
    authorization: Optional[str] = Header(default=None),
):
    result = analyze_text(
        text=payload.text,
        top_n=payload.top_n,
        ignore_stop_words=payload.ignore_stop_words,
    )

    saved_record = None
    token = _extract_bearer(authorization)
    if (
        payload.save_history
        and token
        and result["total_words"] > 0
        and supabase_client.is_supabase_configured()
    ):
        try:
            user = await supabase_client.get_user(token)
            user_id = user.get("id")
            if user_id:
                saved_record = await supabase_client.save_analysis(
                    access_token=token,
                    user_id=user_id,
                    text_preview=payload.text.strip(),
                    total_words=result["total_words"],
                    unique_words=result["unique_words"],
                    top_words=result["top_words"],
                )
        except ValueError:
            saved_record = None

    return {**result, "saved_record": saved_record}


@app.get("/api/history")
async def get_history(authorization: Optional[str] = Header(default=None)):
    if not supabase_client.is_supabase_configured():
        return {"items": [], "supabase_configured": False}
    token = _extract_bearer(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required.")
    items = await supabase_client.fetch_history(token)
    return {"items": items, "supabase_configured": True}


@app.delete("/api/history/{record_id}")
async def delete_history_item(
    record_id: str,
    authorization: Optional[str] = Header(default=None),
):
    if not supabase_client.is_supabase_configured():
        raise HTTPException(status_code=503, detail="Supabase is not configured.")
    token = _extract_bearer(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required.")
    deleted = await supabase_client.delete_analysis(token, record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Record not found or unauthorized.")
    return {"deleted": True, "id": record_id}


# Local development static file serving (Vercel serves public/ directly via CDN)
PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"
if PUBLIC_DIR.exists():
    @app.get("/")
    async def serve_index():
        return FileResponse(PUBLIC_DIR / "index.html")

    @app.get("/login")
    async def serve_login():
        return FileResponse(PUBLIC_DIR / "login.html")

    app.mount("/", StaticFiles(directory=str(PUBLIC_DIR), html=True), name="public")
