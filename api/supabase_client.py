"""Lightweight async Supabase REST client using httpx.

Uses Supabase Auth (/auth/v1) and PostgREST (/rest/v1) directly over HTTPS
so there are no heavy native dependencies on Vercel serverless functions.
"""

import os
from typing import Any
import httpx


def get_supabase_config() -> tuple[str, str]:
    """Return (SUPABASE_URL, SUPABASE_ANON_KEY) from environment variables."""
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_ANON_KEY", "").strip()
    return url, key


def is_supabase_configured() -> bool:
    """Return True when both Supabase URL and anon key are present."""
    url, key = get_supabase_config()
    return bool(url and key)


def _base_headers(access_token: str | None = None) -> dict[str, str]:
    _, anon_key = get_supabase_config()
    headers = {
        "apikey": anon_key,
        "Content-Type": "application/json",
    }
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    else:
        headers["Authorization"] = f"Bearer {anon_key}"
    return headers


async def sign_up(email: str, password: str, full_name: str = "") -> dict[str, Any]:
    """Register a new user in Supabase Auth."""
    url, _ = get_supabase_config()
    payload: dict[str, Any] = {"email": email, "password": password}
    if full_name:
        payload["data"] = {"full_name": full_name}

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{url}/auth/v1/signup",
            headers=_base_headers(),
            json=payload,
        )
        data = resp.json()
        if resp.status_code >= 400:
            raise ValueError(data.get("msg") or data.get("error_description") or "Signup failed.")
        return data


async def sign_in(email: str, password: str) -> dict[str, Any]:
    """Authenticate an existing user with email and password."""
    url, _ = get_supabase_config()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{url}/auth/v1/token?grant_type=password",
            headers=_base_headers(),
            json={"email": email, "password": password},
        )
        data = resp.json()
        if resp.status_code >= 400:
            raise ValueError(data.get("error_description") or data.get("msg") or "Invalid email or password.")
        return data


async def get_user(access_token: str) -> dict[str, Any]:
    """Verify a Supabase JWT access token and return the user profile."""
    url, _ = get_supabase_config()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{url}/auth/v1/user",
            headers=_base_headers(access_token),
        )
        if resp.status_code >= 400:
            raise ValueError("Invalid or expired session.")
        return resp.json()


async def sign_out(access_token: str) -> None:
    """Revoke the current user session in Supabase Auth."""
    url, _ = get_supabase_config()
    async with httpx.AsyncClient(timeout=15.0) as client:
        await client.post(
            f"{url}/auth/v1/logout",
            headers=_base_headers(access_token),
        )


async def save_analysis(
    access_token: str,
    user_id: str,
    text_preview: str,
    total_words: int,
    unique_words: int,
    top_words: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Persist an analysis record into the Supabase word_analyses table."""
    url, _ = get_supabase_config()
    headers = _base_headers(access_token)
    headers["Prefer"] = "return=representation"

    payload = {
        "user_id": user_id,
        "text_preview": text_preview[:240],
        "total_words": total_words,
        "unique_words": unique_words,
        "top_words": top_words,
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{url}/rest/v1/word_analyses",
            headers=headers,
            json=payload,
        )
        if resp.status_code >= 400:
            return None
        rows = resp.json()
        return rows[0] if isinstance(rows, list) and rows else None


async def fetch_history(access_token: str, limit: int = 15) -> list[dict[str, Any]]:
    """Fetch recent word frequency analyses for the authenticated user."""
    url, _ = get_supabase_config()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{url}/rest/v1/word_analyses",
            headers=_base_headers(access_token),
            params={
                "select": "id,text_preview,total_words,unique_words,top_words,created_at",
                "order": "created_at.desc",
                "limit": str(limit),
            },
        )
        if resp.status_code >= 400:
            return []
        data = resp.json()
        return data if isinstance(data, list) else []


async def delete_analysis(access_token: str, record_id: str) -> bool:
    """Delete a single analysis record owned by the authenticated user."""
    url, _ = get_supabase_config()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.delete(
            f"{url}/rest/v1/word_analyses",
            headers=_base_headers(access_token),
            params={"id": f"eq.{record_id}"},
        )
        return resp.status_code < 400
