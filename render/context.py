#!/usr/bin/env python3
"""El entorno real alrededor de Kalún para la toma aérea: calles, áreas verdes y edificios vecinos, en las
coordenadas del modelo del arquitecto. Escribe render/context.json, que sí va en git (la escena lo lee).

Uso:  py render/context.py

Fuentes (datos abiertos; la atribución va en render/README.md):
- Calles y áreas verdes: OpenStreetMap, por la API de Overpass (© colaboradores de OpenStreetMap, ODbL).
- Huellas de los edificios: Google Open Buildings v3 (CC BY 4.0 y ODbL), la celda 8f5 (314 MB, se baja una vez a
  render/build/cache/). OSM casi no tiene edificios en esta zona y la huella de Microsoft cubre la mitad.

Ni el lote ni las alturas vienen en esas fuentes:
- El lote se ubicó con el plano de conjunto (DEM-ARQ-100): su flecha del norte (el bloque NorthMedium4, girado
  290°) pone el frente al norte-noreste, el número par lo pone del lado sur de 1-A Bis, y su forma (36 × 15 m al
  frente y 30.6 × 12 m atrás, de calle a calle) cae sobre el predio desmontado del satélite, a 38 m del eje de la
  Calle 42 (13 dic).
- Las alturas de los vecinos son una estimación por tamaño de huella (casas de uno o dos pisos, comercios de
  tres), no un dato.
Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "build" / "cache"
OUT = HERE / "context.json"
UA = "render-context-script"
GOOGLE_TILE = "https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/8f5_buildings.csv.gz"
OVERPASS = "https://overpass-api.de/api/interpreter"

# Calle 1-A Bis (OSM, vía 31829350): su extremo oriente, en el cruce con la 42, y el poniente.
A = (-89.61811, 21.01795)
B = (-89.61984, 21.01848)
LAT0 = 21.018
KX = math.cos(math.radians(LAT0)) * 111320.0  # metros por grado de longitud
KY = 110574.0                                 # metros por grado de latitud
# El lote: su esquina oriente del frente está a ALONG m del cruce con la 42, a SETBACK m del eje de 1-A Bis, y en
# el modelo es (FRONT_X, FRONT_Y). El modelo pone la calle en +x (norte-noreste) y 1-A Bis corre a lo largo de y.
ALONG, SETBACK = 38.0, 5.5
FRONT_X, FRONT_Y = 81.8, 11.7
# El terreno del plano de conjunto (capa TERRENO) movido al modelo (+8.0, -10.1).
_TER = [(7.197, 26.813), (7.197, 38.813), (37.797, 38.813), (37.797, 36.813), (73.797, 36.813),
        (73.797, 21.813), (37.797, 21.813), (37.797, 26.813)]
LOT = [(round(x + 8.0, 3), round(y - 10.1, 3)) for x, y in _TER]
RADIUS = 650.0  # metros alrededor del lote

_ux = ((B[0] - A[0]) * KX, (B[1] - A[1]) * KY)
_L = math.hypot(*_ux)
UX = (_ux[0] / _L, _ux[1] / _L)  # a lo largo de 1-A Bis, hacia el poniente (+y del modelo)
NX = (UX[1], -UX[0]) if UX[0] < 0 else (-UX[1], UX[0])  # hacia el lote (sur): -x del modelo
if NX[1] > 0:
    NX = (-NX[0], -NX[1])


def to_model(lon: float, lat: float) -> tuple[float, float]:
    e, n = (lon - A[0]) * KX, (lat - A[1]) * KY
    along = e * UX[0] + n * UX[1]
    depth = e * NX[0] + n * NX[1]
    return (FRONT_X - (depth - SETBACK), FRONT_Y + (along - ALONG))


def to_geo(x: float, y: float) -> tuple[float, float]:
    along = ALONG + (y - FRONT_Y)
    depth = SETBACK + (FRONT_X - x)
    e = along * UX[0] + depth * NX[0]
    n = along * UX[1] + depth * NX[1]
    return (A[0] + e / KX, A[1] + n / KY)


CENTER = (48.0, 20.0)  # el centro del lote, en el modelo


def near(pt) -> bool:
    return math.dist(pt, CENTER) <= RADIUS


def inside(pt, poly) -> bool:
    x, y = pt
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def area(poly) -> float:
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def curl(url: str, dest: Path, data: str | None = None) -> None:
    cmd = ["curl", "-sSL", "-A", UA, "--retry", "6", "--retry-delay", "20", "--retry-all-errors", "-o", str(dest)]
    if data is not None:
        cmd += ["--data-urlencode", f"data={data}"]
    subprocess.run(cmd + [url], check=True)


# ── OpenStreetMap: calles y áreas verdes ─────────────────────────────────────────────────────────────────────

# Ancho del arroyo y de cada banqueta (m) por tipo de vía. Las de doble cuerpo vienen en OSM como dos vías de un
# sentido. Peatonales y ciclovías no se dibujan.
WIDTHS = {
    "trunk": (10.5, 3.0), "primary": (10.5, 3.0), "secondary": (10.0, 2.5), "tertiary": (8.0, 2.0),
    "residential": (7.0, 2.0), "unclassified": (7.0, 2.0), "living_street": (6.0, 1.5),
    "trunk_link": (6.0, 0.0), "primary_link": (6.0, 0.0), "secondary_link": (6.0, 0.0),
    "tertiary_link": (5.5, 0.0), "service": (4.5, 0.0),
}
GREEN = {("landuse", "grass"), ("landuse", "meadow"), ("landuse", "forest"), ("landuse", "recreation_ground"),
         ("leisure", "park"), ("leisure", "garden"), ("leisure", "pitch"), ("leisure", "golf_course"),
         ("natural", "wood"), ("natural", "scrub"), ("natural", "grassland")}


def osm() -> dict:
    lon, lat = to_geo(*CENTER)
    r = int(RADIUS + 150)
    q = f"""[out:json][timeout:120];
(way(around:{r},{lat:.6f},{lon:.6f})[highway];
 way(around:{r},{lat:.6f},{lon:.6f})[landuse];
 way(around:{r},{lat:.6f},{lon:.6f})[leisure];
 way(around:{r},{lat:.6f},{lon:.6f})[natural];);
out tags geom;"""
    dest = CACHE / "osm.json"
    if not dest.exists():
        curl(OVERPASS, dest, q)
    return json.loads(dest.read_text(encoding="utf-8"))


def streets_and_green(data: dict):
    streets, green = [], []
    for e in data["elements"]:
        if e["type"] != "way" or "geometry" not in e:
            continue
        t = e.get("tags", {})
        pts = [to_model(p["lon"], p["lat"]) for p in e["geometry"]]
        if not any(math.dist(p, CENTER) <= RADIUS + 120 for p in pts):
            continue
        hw = t.get("highway")
        if hw in WIDTHS and t.get("area") != "yes":
            road, walk = WIDTHS[hw]
            if hw == "service" and t.get("service") in ("parking_aisle", "drive-through"):
                road = 4.0
            if hw in ("primary", "secondary", "trunk") and t.get("lanes", "").isdigit():
                road = max(road * 0.6, int(t["lanes"]) * 3.3 + 0.8)
            streets.append({"name": t.get("name", ""), "kind": hw, "road": road, "walk": walk,
                            "pts": [[round(x, 2), round(y, 2)] for x, y in pts]})
        kind = next((v for k, v in t.items() if (k, v) in GREEN), None)
        if kind and len(pts) >= 4 and pts[0] == pts[-1]:
            # El terreno de enfrente es monte: OSM lo marca como pasto, pero en el satélite es selva baja tupida.
            if kind in ("grass", "meadow", "scrub", "wood", "forest", "grassland") and area(pts) > 3000:
                kind = "monte"
            green.append({"kind": kind, "pts": [[round(x, 2), round(y, 2)] for x, y in pts[:-1]]})
    return streets, green


# ── Google Open Buildings: los edificios ─────────────────────────────────────────────────────────────────────

def _rand(key: str) -> float:
    return int(hashlib.sha1(key.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def height(poly) -> float:
    """Altura estimada (m) por el tamaño de la huella: no hay dato de altura en esta zona."""
    a = area(poly)
    r = _rand("%.1f,%.1f" % centroid(poly))
    if a < 60:
        levels, story = 1, 3.0
    elif a < 300:
        levels, story = (2 if r < 0.6 else 1), 3.2
    elif a < 1200:
        levels, story = (3 if r < 0.25 else 2), 3.3
    else:
        levels, story = (3 if r < 0.7 else 2), 4.2
    return round(levels * story + 0.4 + (r - 0.5) * 0.6, 2)


def snap_out_of_lot(poly):
    """Un vecino que entra unos centímetros al lote (la huella y el georreferenciado no son exactos) se corta en el
    lindero: cada vértice que cae dentro se lleva al punto más cercano del borde del lote."""
    def closest(p):
        best, bd = p, 1e9
        for i in range(len(LOT)):
            a, b = LOT[i], LOT[(i + 1) % len(LOT)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
            q = (a[0] + t * dx, a[1] + t * dy)
            d = math.dist(p, q)
            if d < bd:
                best, bd = q, d
        return best
    return [closest(p) if inside(p, LOT) else p for p in poly]


def buildings() -> list[dict]:
    src = CACHE / "8f5_buildings.csv.gz"
    if not src.exists():
        curl(GOOGLE_TILE, src)
    lon0, lat0 = to_geo(*CENTER)
    dlon, dlat = (RADIUS + 50) / KX, (RADIUS + 50) / KY
    out = []
    with gzip.open(src, "rt", encoding="utf-8", newline="") as f:
        f.readline()
        for line in f:
            head = line.split(",", 2)
            lat, lon = float(head[0]), float(head[1])
            if abs(lat - lat0) > dlat or abs(lon - lon0) > dlon:
                continue
            row = next(csv.reader([line]))
            if float(row[3]) < 0.65:  # confianza del detector
                continue
            wkt = row[4]
            outer = wkt[wkt.index("((") + 2:].split(")")[0]
            ring = [to_model(*map(float, p.split())) for p in outer.split(", ")][:-1]
            c = centroid(ring)
            if not near(c) or area(ring) < 12:
                continue
            inner = sum(inside(p, LOT) for p in ring)
            if inside(c, LOT) or inner * 2 > len(ring):
                continue  # lo que el detector ve dentro del lote es la obra (la excavación), no un vecino
            ring = snap_out_of_lot(ring) if inner else ring
            out.append({"h": height(ring), "pts": [[round(x, 2), round(y, 2)] for x, y in ring]})
    return out


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    streets, green = streets_and_green(osm())
    blds = buildings()
    doc = {
        "about": "El entorno de Kalún en coordenadas del modelo (m; +x norte-noreste, la calle 1-A Bis a lo largo "
                 "de y). Calles y áreas verdes: © colaboradores de OpenStreetMap (ODbL). Edificios: Google Open "
                 "Buildings v3 (CC BY 4.0 y ODbL); sus alturas son estimadas. Lo genera render/context.py.",
        "x_bearing_deg": round(math.degrees(math.atan2(-NX[0], -NX[1])) % 360, 2),  # +x del modelo, desde el norte
        "lot": [list(p) for p in LOT],
        "streets": streets,
        "green": green,
        "buildings": blds,
    }
    OUT.write_bytes(json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode())
    print(f"{len(streets)} calles, {len(green)} áreas verdes, {len(blds)} edificios: {OUT.name} "
          f"({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    sys.exit(main())
