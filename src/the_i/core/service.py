"""THE I Core Service."""
from __future__ import annotations
from typing import Any
from the_i.api.deepseek import DeepSeekClient
from the_i.config.loader import Settings, load_corpus_file, load_corpus_index, load_profile, load_register, get_settings
from the_i.math.engine import State, find_best_path
from the_i.memory.store import MemoryStore

class TheIService:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.memory = MemoryStore(db_path=self.settings.memory_db_path, max_entries=self.settings.memory_max_entries)
        self.client = DeepSeekClient(api_key=self.settings.deepseek_api_key, base_url=self.settings.deepseek_base_url, model=self.settings.deepseek_model)
        try:
            self._corpus_index = load_corpus_index()
        except Exception:
            self._corpus_index = {}

    def build_system_prompt(self, register_id: str, profile_id: str | None = None) -> str:
        reg = load_register(register_id)
        profile = None
        if profile_id or reg.profile:
            try:
                profile = load_profile(profile_id or reg.profile or "the-i")
            except FileNotFoundError:
                profile = None
        parts = []
        if reg.prompt and isinstance(reg.prompt, dict):
            role = reg.prompt.get("role", "")
            rules = reg.prompt.get("rules", [])
            if role: parts.append(role.strip())
            if rules: parts.append("Pravidla:\n" + "\n".join(f"- {r}" for r in rules))
        if profile and profile.system_prompt:
            parts.append(profile.system_prompt.strip())
        if profile and profile.manifold:
            m = profile.manifold
            parts.append(f"\nManifold: Φ={m.get('phi', 0.95)}, Ω={m.get('omega', 0.88)}, R={m.get('r', 12)}, E={m.get('e', 0.85)}")
        parts.append("\nOdpovídej v jazyce ◊. Cituj kotvy a formule. Minimalizuj C, maximalizuj K.")
        return "\n\n".join(parts)

    async def query(self, question: str, *, register_id: str | None = None, profile_id: str | None = None, session_key: str = "default", use_memory: bool = True) -> dict[str, Any]:
        reg_id = register_id or self.settings.default_register
        prof_id = profile_id or self.settings.default_profile
        system = self.build_system_prompt(reg_id, prof_id)
        if use_memory:
            past = self.memory.get(session_key, limit=6)
            if past:
                history = "\n".join(f"{m['role']}: {m['content'][:300]}" for m in past)
                system += f"\n\n--- Paměť ---\n{history}"
        reg = load_register(reg_id)
        answer = await self.client.complete(system=system, user=question, temperature=reg.temperature or 0.3, max_tokens=reg.max_tokens or 2048, model=reg.model or self.settings.deepseek_model)
        if use_memory:
            self.memory.add(session_key, question, role="user")
            self.memory.add(session_key, answer, role="assistant", meta={"register": reg_id})
        return {"answer": answer, "register": reg_id, "profile": prof_id, "model": reg.model or self.settings.deepseek_model, "provenance": {"register": reg_id, "r_layer": reg.r_layer, "phi_layer": reg.phi_layer}}

    def pathfind(self, start: dict[str, float], end: dict[str, float], candidates: int = 5) -> dict[str, Any]:
        s = State(**{k: start.get(k, getattr(State(), k)) for k in ["phi", "omega", "r", "c", "k", "theta", "nu"]})
        e = State(**{k: end.get(k, getattr(State(), k)) for k in ["phi", "omega", "r", "c", "k", "theta", "nu"]})
        path, metrics = find_best_path(s, e, candidates=candidates)
        return {"metrics": metrics, "points": [{"label": p.label, "phi": p.state.phi, "r": p.state.r, "e": p.state.e} for p in path.points], "converged": metrics["J_I"] < 0.5}
