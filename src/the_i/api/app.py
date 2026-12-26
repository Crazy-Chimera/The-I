"""FastAPI application – THE I Core."""

from __future__ import annotations
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from the_i.config.loader import get_settings, list_profiles, list_registers, load_register, load_profile
from the_i.core.service import TheIService

app = FastAPI(title="THE I", version="1.1.0")
service: TheIService | None = None

@app.on_event("startup")
async def startup() -> None:
    global service
    service = TheIService(get_settings())

class QueryRequest(BaseModel):
    question: str
    register: str | None = None
    profile: str | None = None
    session_key: str = "default"
    use_memory: bool = True

class PathRequest(BaseModel):
    start: dict[str, float] = Field(default_factory=lambda: {"phi": 0.7, "r": 6, "c": 15, "k": 0.5})
    end: dict[str, float] = Field(default_factory=lambda: {"phi": 0.95, "r": 12, "c": 5, "k": 0.85})
    candidates: int = 5

@app.get("/health")
async def health():
    return {"status": "ok", "service": "the-i"}

@app.get("/registers")
async def registers():
    return list_registers()

@app.get("/profiles")
async def profiles():
    return list_profiles()

@app.get("/formulas")
async def formulas():
    import yaml
    from pathlib import Path
    root = Path(__file__).resolve().parents[3]
    for p in [root / "Ω_CORPUS/03_FORMULA_CORPUS/all_formulas.yaml", root / "corpus/index.yaml"]:
        if p.exists():
            return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {"formulas": []}

@app.get("/registers/{register_id}")
async def get_register(register_id: str):
    try:
        return load_register(register_id).model_dump()
    except FileNotFoundError:
        raise HTTPException(404, f"Register not found: {register_id}")

@app.get("/profiles/{profile_id}")
async def get_profile(profile_id: str):
    try:
        return load_profile(profile_id).model_dump()
    except FileNotFoundError:
        raise HTTPException(404, f"Profile not found: {profile_id}")

@app.post("/query")
async def query(req: QueryRequest):
    if service is None:
        raise HTTPException(503, "Service not ready")
    try:
        return await service.query(req.question, register_id=req.register, profile_id=req.profile, session_key=req.session_key, use_memory=req.use_memory)
    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/pathfind")
async def pathfind(req: PathRequest):
    if service is None:
        raise HTTPException(503, "Service not ready")
    try:
        return service.pathfind(req.start, req.end, candidates=req.candidates)
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/")
async def root():
    return {"name": "THE I", "version": "1.1.0", "endpoints": ["/health", "/registers", "/profiles", "/formulas", "/query", "/pathfind"]}
