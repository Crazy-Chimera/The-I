"""Mathematical apparatus – Φ, Ω, E, Ν, Γ, THE I pathfinding."""
from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np

@dataclass
class State:
    phi: float = 0.95
    omega: float = 0.88
    r: float = 12.0
    c: float = 10.0
    k: float = 0.7
    theta: float = 8.0
    nu: float = 0.10
    @property
    def e(self) -> float:
        return self.c / self.k if self.k > 0 else float("inf")
    @property
    def elegance_score(self) -> float:
        return self.k / (self.k + self.c) if (self.k + self.c) > 0 else 0.0

def compute_omega(phi, dphi_dt, r, dr_dt):
    if phi <= 0 or r <= 0: return 0.0
    return (1.0 / phi) * dphi_dt * (1.0 / r) * dr_dt

def compute_e(c, k):
    return c / k if k > 0 else float("inf")

def compute_nu(c_noise, k, phi):
    denom = k * phi
    return c_noise / denom if denom > 0 else 1.0

def compute_confidence(nu):
    return max(0.0, min(1.0, 1.0 - nu))

@dataclass
class PathPoint:
    state: State
    label: str = ""

@dataclass
class Path:
    points: list = field(default_factory=list)
    def length(self):
        if len(self.points) < 2: return 0.0
        total = 0.0
        for a, b in zip(self.points[:-1], self.points[1:]):
            dphi = b.state.phi - a.state.phi
            dr = b.state.r - a.state.r
            de = b.state.e - a.state.e
            total += float(np.sqrt(dphi**2 + dr**2 + de**2))
        return total
    def depth(self):
        return min((p.state.r for p in self.points), default=0.0)
    def e_total(self):
        if not self.points: return 1.0
        costs = [max(1e-9, 1.0 - p.state.elegance_score) for p in self.points]
        return float(np.exp(np.mean(np.log(costs))))
    def j_i(self):
        L, D, E = self.length(), self.depth(), self.e_total()
        return L * (1.0 / D) * E if D > 0 else float("inf")

def evaluate_path(path):
    return {"L": path.length(), "D": path.depth(), "E_total": path.e_total(), "J_I": path.j_i(), "n_points": len(path.points)}

def make_geodesic_candidate(start, end, n_steps=8, phi_boost=0.02):
    points = []
    for i in range(n_steps + 1):
        t = i / n_steps
        phi = float(np.clip(start.phi + t * (end.phi - start.phi) + phi_boost * np.sin(np.pi * t), 0, 1))
        points.append(PathPoint(state=State(
            phi=phi,
            omega=start.omega + t * (end.omega - start.omega),
            r=start.r + t * (end.r - start.r),
            c=start.c + t * (end.c - start.c),
            k=start.k + t * (end.k - start.k),
            theta=start.theta + t * (end.theta - start.theta),
            nu=start.nu + t * (end.nu - start.nu),
        ), label=f"s{i}"))
    return Path(points=points)

def find_best_path(start, end, candidates=5):
    best, best_m = None, {}
    for i in range(candidates):
        path = make_geodesic_candidate(start, end, n_steps=8+i, phi_boost=0.01*(i+1))
        m = evaluate_path(path)
        if best is None or m["J_I"] < best_m.get("J_I", float("inf")):
            best, best_m = path, m
    return best, best_m
