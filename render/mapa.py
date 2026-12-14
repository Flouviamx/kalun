#!/usr/bin/env python3
"""El mapa de Ubicación: el norte de Mérida con trazo propio, Kalún y los lugares que publica el sitio.

Baja de OpenStreetMap, por la API de Overpass (© colaboradores de OpenStreetMap, ODbL), las vías principales del
norte de Mérida y los lugares por su nombre, y deja:

- `src/assets/mapa/norte.svg`: las vías en cuatro grosores, cada uno con su clase (`v3` terciarias, `v2`
  secundarias, `v1` primarias y `v0` el Periférico y la carretera a Progreso), y encima, aparte, las dos vías que
  nombra el sitio (`data-via="periferico"` y `data-via="montejo"`), para que la página las encienda. La unidad es
  el metro y el norte va arriba.
- `src/data/mapa.json`: el tamaño del mapa, dónde está Kalún, cada lugar, dónde se escribe el nombre de cada vía y
  hacia dónde queda el aeropuerto (fuera del mapa), todo en % del mapa.

    python render/mapa.py      # con el python del entorno de render/README.md

Lo bajado se guarda en render/build/cache/mapa/; para bajarlo de nuevo, se borra esa carpeta. Kalún es el centro
del lote de `context.py`.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

from context import CENTER, to_geo

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "render" / "build" / "cache" / "mapa"
OUT_SVG = ROOT / "src" / "assets" / "mapa" / "norte.svg"
OUT_JSON = ROOT / "src" / "data" / "mapa.json"
OVERPASS = "https://overpass-api.de/api/interpreter"
UA = "render-context-script"

KALUN = to_geo(*CENTER)  # (lon, lat)
LON0, LAT0 = KALUN
KX = math.cos(math.radians(LAT0)) * 111320.0
KY = 110574.0

# El marco, en metros desde Kalún (x al oriente, y al norte): de Galerías a Altabrisa y del sur de Prolongación
# Montejo a La Isla, con el Periférico completo por el norte y el oriente.
FRAME = (-3200.0, -2300.0, 6000.0, 5300.0)  # oeste, sur, este, norte

# Los lugares que nombra el sitio (details.ts › destinations), por su nombre en OpenStreetMap. `dest` es la fila
# de la lista a la que pertenecen.
PLACES = [
    {"id": "galerias", "dest": "plazas", "name": "Galerías Mérida"},
    {"id": "altabrisa", "dest": "plazas", "name": "Plaza Altabrisa"},
    {"id": "la-isla", "dest": "plazas", "name": "La Isla Mérida"},
    {"id": "star-medica", "dest": "hospitales", "name": "Star Médica"},
    {"id": "faro", "dest": "hospitales", "name": "El Faro del Mayab"},
    {"id": "aeropuerto", "dest": "aeropuerto", "name": 'Aeropuerto Internacional de Mérida "Lic. Manuel Crescencio Rejón"'},
]
# Las vías que nombra el sitio y el punto (m desde Kalún) cerca del cual se escribe su nombre.
VIAS = [
    {"id": "periferico", "match": "Periférico", "label": (-1400.0, 3300.0)},
    {"id": "montejo", "match": "Montejo", "label": (650.0, -1500.0)},
]
CLASSES = {
    "trunk": "v0",
    "motorway": "v0",
    "primary": "v1",
    "trunk_link": "v1",
    "secondary": "v2",
    "tertiary": "v3",
}


def xy(lon: float, lat: float) -> tuple[float, float]:
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


def overpass(name: str, query: str) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / f"{name}.json"
    if not dest.exists():
        cmd = ["curl", "-sSL", "-A", UA, "--retry", "8", "--retry-delay", "30", "--retry-all-errors"]
        subprocess.run([*cmd, "--data-urlencode", f"data={query}", "-o", str(dest), OVERPASS], check=True)
        if not dest.read_text(encoding="utf-8").lstrip().startswith("{"):
            dest.unlink()
            raise SystemExit("Overpass no contestó con datos (está ocupado): vuelve a correrlo en un rato.")
    return json.loads(dest.read_text(encoding="utf-8"))


def bbox(margin: float) -> str:
    w, s, e, n = FRAME
    south, west = LAT0 + (s - margin) / KY, LON0 + (w - margin) / KX
    north, east = LAT0 + (n + margin) / KY, LON0 + (e + margin) / KX
    return f"{south:.5f},{west:.5f},{north:.5f},{east:.5f}"


def simplify(pts: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    """Douglas-Peucker: quita los vértices que se desvían menos de `tol` metros de la línea."""
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1e-9
    far, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * (pts[i][0] - x0) - dx * (pts[i][1] - y0)) / L
        if d > far:
            far, idx = d, i
    if far <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[: idx + 1], tol)[:-1] + simplify(pts[idx:], tol)


def main() -> None:
    w, s, e, n = FRAME
    W, H = e - w, n - s

    def P(x: float, y: float) -> tuple[int, int]:
        """Metros desde Kalún → unidades del SVG (metros desde la esquina de arriba a la izquierda)."""
        return round(x - w), round(n - y)

    roads = overpass(
        "vias",
        f'[out:json][timeout:180];way["highway"~"^(motorway|trunk|primary|secondary|tertiary|trunk_link)$"]({bbox(400)});out tags geom;',
    )
    names = "|".join(p["name"].replace('"', '\\"') for p in PLACES)
    places = overpass("lugares", f'[out:json][timeout:120];nwr["name"~"^({names})$"](20.90,-89.72,21.12,-89.52);out center tags;')

    def d_of(polys: list[list[tuple[float, float]]]) -> str:
        out = []
        for pts in polys:
            q = [P(*p) for p in simplify(pts, 3.0)]
            seg = [f"M{q[0][0]} {q[0][1]}"]
            seg += [f"l{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(q, q[1:]) if b != a]
            out.append("".join(seg))
        return "".join(out)

    groups: dict[str, list] = {c: [] for c in ("v3", "v2", "v1", "v0")}
    vias: dict[str, list] = {v["id"]: [] for v in VIAS}
    inside = lambda x, y, m=300: w - m <= x <= e + m and s - m <= y <= n + m  # noqa: E731
    for el in roads["elements"]:
        t = el.get("tags", {})
        cls = CLASSES.get(t.get("highway", ""))
        pts = [xy(g["lon"], g["lat"]) for g in el.get("geometry", [])]
        if not cls or len(pts) < 2 or not any(inside(*p) for p in pts):
            continue
        groups[cls].append(pts)
        name = t.get("name", "")
        for v in VIAS:
            if v["match"] in name and t.get("highway") != "trunk_link":
                vias[v["id"]].append(pts)

    ink, mute = "#1d1d1a", "#8d8379"
    widths = {"v3": (mute, 0.6), "v2": (mute, 1.0), "v1": (ink, 1.3), "v0": (ink, 2.4)}
    paths = [
        f'<path class="{c}" fill="none" stroke="{widths[c][0]}" stroke-width="{widths[c][1]}" vector-effect="non-scaling-stroke" d="{d_of(groups[c])}"/>'
        for c in ("v3", "v2", "v1", "v0")
    ]
    paths += [
        f'<path class="via" data-via="{v}" fill="none" stroke="{ink}" stroke-width="3.2" vector-effect="non-scaling-stroke" d="{d_of(polys)}"/>'
        for v, polys in vias.items()
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" stroke-linecap="round" stroke-linejoin="round">'
        + "".join(paths)
        + "</svg>"
    )
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg, encoding="utf-8", newline="\n")

    pct = lambda x, y: {"x": round((x - w) / W * 100, 2), "y": round((n - y) / H * 100, 2)}  # noqa: E731
    found = {}
    for el in places["elements"]:
        name = el.get("tags", {}).get("name")
        c = el.get("center") or {"lat": el.get("lat"), "lon": el.get("lon")}
        # Un lugar puede venir como edificio y como punto: se queda el primero que sea un área.
        if name and (name not in found or el["type"] != "node"):
            found.setdefault(name, xy(c["lon"], c["lat"]))
    data = {"w": round(W), "h": round(H), "kalun": pct(0, 0), "places": [], "vias": [], "away": []}
    for p in PLACES:
        if p["name"] not in found:
            raise SystemExit(f"No encontré en OpenStreetMap: {p['name']}")
        x, y = found[p["name"]]
        if inside(x, y, 0):
            data["places"].append({"id": p["id"], "dest": p["dest"], **pct(x, y)})
        else:
            # Fuera del marco: el borde por donde se sale, en la línea desde Kalún, y su rumbo.
            t = min(
                ((w if x < 0 else e) / x) if x else math.inf,
                ((s if y < 0 else n) / y) if y else math.inf,
            )
            data["away"].append({"id": p["id"], "dest": p["dest"], **pct(x * t, y * t)})
    for v in VIAS:
        lx, ly = v["label"]
        best = min((p for polys in vias[v["id"]] for p in polys if inside(*p, -400)), key=lambda p: math.hypot(p[0] - lx, p[1] - ly))
        data["vias"].append({"id": v["id"], "dest": v["id"], **pct(*best)})
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    kb = OUT_SVG.stat().st_size / 1024
    print(f"mapa: {data['w']} x {data['h']} m, {len(data['places'])} lugares, {len(data['away'])} fuera, {kb:.0f} KB")


if __name__ == "__main__":
    main()
