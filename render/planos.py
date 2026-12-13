#!/usr/bin/env python3
"""Redibuja los planos de cada modelo (DEM-ARQ-110 a 115) y el del roof (116) con la estética de Kalún.

Lee los DWG del arquitecto (fuera del repo, en «kalun material»), los pasa a DXF con LibreDWG y deja, por planta:

- `src/assets/planos/<id>.svg`: solo trazos, sin cotas, ejes, sellos ni textos del despacho. Cuatro clases que
  pinta el CSS del sitio: `muro` (los muros gruesos, rellenos), `linea` (divisiones, cancelería, cocina, alberca),
  `mueble` (muebles y muebles de baño) y `puerta` (las hojas y su giro). La unidad del SVG es el centímetro.
- `src/data/planos.json`: el tamaño de cada planta y dónde va el nombre de cada cuarto (una clave que el sitio
  traduce: `recamara`, `bano`, `cocina`…, `dormir` en el loft y `vacio` para una doble altura). Los números de escalón, los niveles de
  piso y las notas se quedan fuera.

Los muros gruesos vienen dibujados como pares de líneas paralelas; cada par que está a menos de 40 cm se rellena
como un rectángulo (todos los muros son ortogonales). Si una planta cambia, se vuelve a correr:

    python render/planos.py            # con el entorno de render/README.md (ezdxf)

`KALUN_MATERIAL` apunta a la carpeta del material si no está en el Escritorio.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import unicodedata
from pathlib import Path

import ezdxf
from ezdxf import path as ezpath

ROOT = Path(__file__).resolve().parent.parent
MATERIAL = Path(os.environ.get("KALUN_MATERIAL", Path.home() / "Desktop" / "kalun material"))
CACHE = ROOT / "render" / "build" / "cache" / "planos"
OUT_SVG = ROOT / "src" / "assets" / "planos"
OUT_JSON = ROOT / "src" / "data" / "planos.json"
DWG2DXF = shutil.which("dwg2dxf") or str(Path.home() / ".local/opt/libredwg/bin/dwg2dxf")

# id de la planta → DWG. `skip` deja fuera rectángulos (m, en las coordenadas del plano), `extra` pone nombres
# que el plano no escribe (el balcón del loft y el de 1 recámara, entre el barandal y la puerta) y `rename` cambia
# uno: el loft es un espacio abierto, así que su «recámara» es la zona de dormir. En la planta alta del penthouse se quitan el núcleo de escaleras y elevador del edificio,
# el vacío del patio central y la terraza con su alberca, que están abajo (N.P.T. +15.40) y ya salen en la planta
# baja; el vacío sobre la sala lleva su nombre. El roof (DEM-ARQ-116, las amenidades del nivel 6) escribe sus
# medios baños sobre el muro de arriba: `drop` quita esos nombres y `extra` los pone al centro de cada baño.
#
# Las plantas con el mismo `frame` comparten marco: las dos del penthouse salen del mismo tamaño y una encima de la
# otra, así el cambio de planta no brinca. `shift` (m) lleva una a las coordenadas de la otra: el plano de la baja
# está dibujado 3.89 m a la izquierda y 0.16 m abajo (muros, columnas y escalera coinciden al moverlo).
PLANS = [
    {
        "id": "t01",
        "dwg": "DEM-ARQ-110 DEPARTAMENTO TIPO 01.DWG",
        "rename": {"recamara": "dormir"},
        "extra": [{"room": "balcon", "x": 3.92, "y": 6.51}],
    },
    {"id": "t02", "dwg": "DEM-ARQ-111 DEPARTAMENTO TIPO 02.DWG", "extra": [{"room": "balcon", "x": 15.97, "y": 6.51}]},
    {"id": "t03", "dwg": "DEM-ARQ-112 DEPARTAMENTO TIPO 03.DWG"},
    {"id": "t04", "dwg": "DEM-ARQ-113 DEPARTAMENTO TIPO 04.DWG"},
    {"id": "ph-pb", "dwg": "DEM-ARQ-114 DEPARTAMENTO TIPO PENTHOUSE PB.DWG", "frame": "ph", "shift": (3.89, 0.16)},
    {
        "id": "ph-pa",
        "dwg": "DEM-ARQ-115 DEPARTAMENTO TIPO PENTHOU.DWG",
        "frame": "ph",
        "skip": [(11.0, 17.35, 17.75, 23.5), (11.0, 10.9, 16.1, 17.35), (26.5, 13.0, 31.5, 23.0)],
        "extra": [{"room": "vacio", "x": 24.36, "y": 17.3}],
    },
    {
        "id": "roof",
        "dwg": "DEM-ARQ-116 AREA COMUN.DWG",
        "drop": {"medio"},
        "extra": [{"room": "medio", "x": 27.46, "y": 11.70}, {"room": "medio", "x": 27.46, "y": 9.62}],
    },
]

# Capas, sin el «0» del principio y sin acentos («0MUEBLESDEBAÑO» → MUEBLESDEBANO). «0MURO» no entra: solo
# aparece en la planta alta del penthouse y ahí lleva cotas.
WALLS = {"MUROSCALIDAD"}
LINES = {"MUROS", "MUROS_1", "TABLAROCA", "CALIDAD1"}
FURNITURE = {"MUEBLES", "MUEBLESDEBANO"}
DOORS = {"PUERTAS"}
SKIP_BLOCKS = {"NorthMedium4", "ARROW"}

# El nombre de cada cuarto, como viene en el plano (sin acentos) → la clave que traduce el sitio.
ROOMS = {
    "RECAMARA": "recamara",
    "RECAMARA 01": "recamara",
    "RECAMARA 02": "recamara",
    "RECAMARA PRINCIPAL": "principal",
    "SALA - COMEDOR": "sala",
    "BANO": "bano",
    "BANO 01": "bano",
    "BANO 02": "bano",
    "BANO PRINCIPAL": "bano",
    "1/2 BANO": "medio",
    "COCINA": "cocina",
    "LAVADO": "lavado",
    "BALCON": "balcon",
    "TERRAZA": "terraza",
    "PISCINA": "alberca",
    "CLOSET - VESTIDOR": "vestidor",
    "SALA DE T.V.": "tv",
    "AREA COMUN": "comun",
    "GIMNASIO": "gimnasio",
    "COWORKING": "coworking",
}
# Renglones que continúan al de arriba («BAÑO» / «PRINCIPAL»).
CONTINUES = {"PRINCIPAL"}


def plain(text: str) -> str:
    """Sin acentos: así se comparan capas y nombres."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))


def layer_kind(layer: str) -> str | None:
    name = plain(layer[1:] if layer.startswith("0") else layer)
    if name in WALLS:
        return "muro"
    if name in LINES:
        return "linea"
    if name in FURNITURE:
        return "mueble"
    if name in DOORS:
        return "puerta"
    return None


def to_dxf(dwg: Path) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / (dwg.stem + ".dxf")
    if not out.exists() or out.stat().st_mtime < dwg.stat().st_mtime:
        subprocess.run([DWG2DXF, "-y", "-o", str(out), str(dwg)], check=True, capture_output=True)
    return out


def flatten(e) -> list[list[tuple[float, float]]]:
    """Las polilíneas (en metros, en coordenadas del plano) de una entidad: líneas, polilíneas, arcos y círculos.
    Las polilíneas pasan por `make_path`, que respeta sus curvas y las que vienen reflejadas (extrusión -Z)."""
    t = e.dxftype()
    if t == "LINE":
        return [[(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]]
    if t in ("LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"):
        if t == "POLYLINE" and not e.is_2d_polyline:
            return []
        return [[(float(p.x), float(p.y)) for p in ezpath.make_path(e).flattening(0.005)]]
    return []


def walk(msp):
    """Cada entidad dibujable con su capa efectiva (los bloques se abren; lo de la capa 0 toma la del bloque)."""

    def visit(e, layer):
        if e.dxftype() == "INSERT":
            if e.dxf.name in SKIP_BLOCKS:
                return
            for v in e.virtual_entities():
                yield from visit(v, layer if v.dxf.layer == "0" else v.dxf.layer)
        else:
            yield e, layer

    for e in msp:
        yield from visit(e, e.dxf.layer)


def wall_rects(segs, gap=(0.04, 0.4)):
    """Rellena los muros: cada línea horizontal (o vertical) con la paralela más cercana de un lado, si están a
    menos de 40 cm y se traslapan, da un rectángulo."""
    rects = []
    for axis in (0, 1):  # 0: horizontales (y fija), 1: verticales (x fija)
        lines = []
        for (x0, y0), (x1, y1) in segs:
            if axis == 0 and abs(y0 - y1) < 1e-3 and abs(x1 - x0) > 1e-3:
                lines.append((y0, min(x0, x1), max(x0, x1)))
            elif axis == 1 and abs(x0 - x1) < 1e-3 and abs(y1 - y0) > 1e-3:
                lines.append((x0, min(y0, y1), max(y0, y1)))
        for c, a0, a1 in lines:
            # la paralela más cercana por arriba (o a la derecha) que se traslapa
            best = None
            for c2, b0, b1 in lines:
                d = c2 - c
                if not (gap[0] <= d <= gap[1]):
                    continue
                lo, hi = max(a0, b0), min(a1, b1)
                if hi - lo < 0.02:
                    continue
                if best is None or d < best[0]:
                    best = (d, c2, lo, hi)
            if best:
                d, c2, lo, hi = best
                # En las esquinas la línea de afuera sigue de largo un grueso de muro: se rellena hasta ahí, nunca más.
                b0, b1 = next((b0, b1) for cc, b0, b1 in lines if cc == c2 and max(a0, b0) <= lo and min(a1, b1) >= hi)
                lo = max(min(a0, b0), lo - d - 0.01)
                hi = min(max(a1, b1), hi + d + 0.01)
                rects.append((lo, c, hi, c2) if axis == 0 else (c, lo, c2, hi))
    return rects


def inside(x, y, box):
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]


def text_point(e):
    """El centro del texto: con alineación, el punto de alineación; si no, el inicio más medio ancho."""
    h = e.dxf.height
    if e.dxf.get("halign", 0) or e.dxf.get("valign", 0):
        p = e.dxf.get("align_point", e.dxf.insert)
        x, y = p.x, p.y
        if e.dxf.get("valign", 0) in (0, 1):  # base o abajo: sube a la mitad
            y += h / 2
        return x, y
    return e.dxf.insert.x + len(e.dxf.text) * h * 0.45, e.dxf.insert.y + h / 2


def collect(plan) -> dict:
    """Los trazos y los nombres de una planta, en metros y en las coordenadas del plano (con su `shift`)."""
    msp = ezdxf.readfile(to_dxf(MATERIAL / plan["dwg"])).modelspace()
    skip = plan.get("skip", [])
    sx, sy = plan.get("shift", (0.0, 0.0))

    groups: dict[str, list[list[tuple[float, float]]]] = {"muro": [], "linea": [], "mueble": [], "puerta": []}
    for e, layer in walk(msp):
        kind = layer_kind(layer)
        if not kind:
            continue
        for pts in flatten(e):
            if len(pts) < 2:
                continue
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            if any(inside(cx, cy, b) for b in skip):
                continue
            groups[kind].append([(x + sx, y + sy) for x, y in pts])

    # Lo que ocupan los muros, con 30 cm de aire. Lo que queda afuera (leyendas, bloques sueltos) se va.
    xs = [p[0] for pts in groups["muro"] for p in pts]
    ys = [p[1] for pts in groups["muro"] for p in pts]
    box = (min(xs) - 0.3, min(ys) - 0.3, max(xs) + 0.3, max(ys) + 0.3)
    for kind, polys in groups.items():
        groups[kind] = [pts for pts in polys if all(inside(x, y, box) for x, y in pts)]

    # Los nombres de los cuartos
    texts = []
    for e in msp.query("TEXT"):
        if not e.dxf.layer.endswith("TEXTO"):
            continue
        x, y = text_point(e)
        if any(inside(x, y, b) for b in skip):
            continue
        x, y = x + sx, y + sy
        if inside(x, y, box):
            texts.append((plain(e.dxf.text.strip()), x, y, e.dxf.height))
    labels = []
    for raw, x, y, h in texts:
        if raw in CONTINUES:
            continue
        name = raw
        # «BAÑO» con «PRINCIPAL» justo abajo
        for r2, x2, y2, _ in texts:
            if r2 in CONTINUES and abs(x2 - x) < 0.6 and 0 < y - y2 < h * 2.2:
                name = f"{raw} {r2}"
                y = (y + y2) / 2
        if (key := ROOMS.get(name)) and key not in plan.get("drop", ()):
            labels.append((plan.get("rename", {}).get(key, key), x, y))
    labels += [(extra["room"], extra["x"] + sx, extra["y"] + sy) for extra in plan.get("extra", [])]
    return {"groups": groups, "labels": labels, "box": box}


def write(plan_id: str, plan: dict, box) -> dict:
    """El SVG de una planta dentro de su marco (en centímetros, con y hacia abajo) y su entrada del JSON."""
    x0, y0, x1, y1 = box
    W, H = (x1 - x0) * 100, (y1 - y0) * 100
    groups = plan["groups"]

    def P(x, y):
        return f"{(x - x0) * 100:.1f} {(y1 - y) * 100:.1f}"

    def path(polys):
        return "".join("M" + "L".join(P(*p) for p in pts) for pts in polys)

    segs = [(pts[i], pts[i + 1]) for pts in groups["muro"] for i in range(len(pts) - 1)]
    fill = "".join(
        f"M{P(a, d)}H{(c - x0) * 100:.1f}V{(y1 - b) * 100:.1f}H{(a - x0) * 100:.1f}Z" for a, b, c, d in wall_rects(segs)
    )
    # Cada trazo lleva su clase (el CSS del sitio la pinta cuando el SVG va en la página) y su color propio, para
    # que también se vea bien como <img> (las tarjetas de los otros modelos).
    ink, mute = "#1d1d1a", "#8d8379"

    def stroke(color, width):
        return f'fill="none" stroke="{color}" stroke-width="{width}" vector-effect="non-scaling-stroke"'

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path class="mueble" {stroke(mute, 0.7)} d="{path(groups["mueble"])}"/>'
        f'<path class="puerta" {stroke(mute, 0.7)} d="{path(groups["puerta"])}"/>'
        f'<path class="linea" {stroke(ink, 0.9)} d="{path(groups["linea"])}"/>'
        f'<path class="muro-relleno" fill="{ink}" d="{fill}"/>'
        f'<path class="muro" {stroke(ink, 1)} d="{path(groups["muro"])}"/>'
        "</svg>"
    )
    OUT_SVG.mkdir(parents=True, exist_ok=True)
    (OUT_SVG / f"{plan_id}.svg").write_text(svg, encoding="utf-8", newline="\n")
    labels = [{"room": k, "x": round((x - x0) * 100, 1), "y": round((y1 - y) * 100, 1)} for k, x, y in plan["labels"]]
    # Lo que ocupa la planta dentro de su marco (cm): el sitio la centra cuando el marco es compartido.
    bx0, by0, bx1, by1 = plan["box"]
    content = [round((bx0 - x0) * 100), round((y1 - by1) * 100), round((bx1 - x0) * 100), round((y1 - by0) * 100)]
    return {"w": round(W), "h": round(H), "content": content, "labels": labels}


def main() -> None:
    plans = {plan["id"]: collect(plan) for plan in PLANS}
    frames: dict[str, list[float]] = {}
    for plan in PLANS:
        b = plans[plan["id"]]["box"]
        f = frames.setdefault(plan.get("frame", plan["id"]), list(b))
        f[:] = [min(f[0], b[0]), min(f[1], b[1]), max(f[2], b[2]), max(f[3], b[3])]
    data = {plan["id"]: write(plan["id"], plans[plan["id"]], frames[plan.get("frame", plan["id"])]) for plan in PLANS}
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for k, v in data.items():
        print(f"{k}: {v['w']} x {v['h']} cm, {len(v['labels'])} cuartos")


if __name__ == "__main__":
    main()
