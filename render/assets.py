#!/usr/bin/env python3
"""Descarga de Poly Haven (todo CC0) lo que usan los renders: cielos, texturas y vegetación.

Uso:  python render/assets.py            (baja lo que falta en render/assets/, fuera de git)
      python render/assets.py --list     (solo dice qué hay en la lista)

La lista (ASSETS) es la fuente de verdad: si una escena pide algo nuevo, se agrega aquí y cada máquina lo
baja igual. Descarga con curl (usa los certificados del sistema) y una pausa entre archivos.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "assets"
API = "https://api.polyhaven.com"
UA = "kalun-render"

# Cielos para las cuatro horas del día (solo cielo, sin suelo: el suelo es el del modelo).
HDRIS = {
    "kloppenheim_06_puresky": "hora dorada (sol en el horizonte, nubes chicas)",
    "qwantani_morning_puresky": "mañana suave",
    "kloofendal_48d_partly_cloudy_puresky": "día soleado",
    "qwantani_dawn_puresky": "hora azul (el sol abajo del horizonte, cielo despejado)",
}
# Texturas a 2K: color, rugosidad, normal (OpenGL) y desplazamiento.
TEXTURES = {
    "grey_plaster_02": "muros: yeso cálido tipo chukum",
    "beige_wall_002": "muro de color",
    "plaster_grey_04": "muro de acento",
    "plastered_wall": "plafones",
    "european_walnut_veneer_04": "celosía y madera",
    "concrete_pavement": "banquetas",
    "concrete_floor_02": "concreto y rampas",
    "asphalt_02": "calle",
    "marble_01": "piso interior (placa clara)",
}
# Vegetación y pasto (modelos .blend a 2K con sus texturas).
MODELS = {
    "island_tree_01": "árbol tropical grande",
    "island_tree_02": "árbol tropical chico",
    "island_tree_03": "árbol tropical mediano",
    "pachira_aquatica_01": "arbusto tropical",
    "shrub_01": "arbusto",
    "shrub_02": "arbusto",
    "shrub_03": "arbusto",
    "shrub_04": "arbusto",
    "grass_medium_01": "pasto",
    "grass_medium_02": "pasto",
    "fern_02": "helecho",
    "calathea_orbifolia_01": "planta de interior",
    "anthurium_botany_01": "anturio: hoja ancha y brillante, para el jardín del patio",
    "potted_plant_02": "planta en maceta",
}
MAPS = {"Diffuse": "diff", "Rough": "rough", "nor_gl": "nor_gl", "Displacement": "disp"}


def curl(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return
    subprocess.run(["curl", "-sSfL", "-A", UA, "-o", str(dest), url], check=True)
    time.sleep(0.3)


def files(asset: str) -> dict:
    out = subprocess.run(["curl", "-sSfL", "-A", UA, f"{API}/files/{asset}"], check=True, capture_output=True)
    return json.loads(out.stdout)


def fetch_hdri(name: str) -> None:
    f = files(name)["hdri"]["4k"]["exr"]
    curl(f["url"], ROOT / "hdri" / f"{name}_4k.exr")


def fetch_texture(name: str) -> None:
    f = files(name)
    for key, short in MAPS.items():
        if key in f:
            fmt = "exr" if key == "Displacement" and "exr" in f[key]["2k"] else "jpg"
            if fmt not in f[key]["2k"]:
                fmt = next(iter(f[key]["2k"]))
            curl(f[key]["2k"][fmt]["url"], ROOT / "textures" / name / f"{name}_{short}_2k.{fmt}")


def fetch_model(name: str) -> None:
    blend = files(name)["blend"]["2k"]["blend"]
    base = ROOT / "models" / name
    curl(blend["url"], base / f"{name}_2k.blend")
    for rel, info in blend.get("include", {}).items():
        curl(info["url"], base / rel)


def main() -> None:
    groups = [("cielo", HDRIS, fetch_hdri), ("textura", TEXTURES, fetch_texture), ("modelo", MODELS, fetch_model)]
    if "--list" in sys.argv:
        for kind, items, _ in groups:
            for name, use in items.items():
                print(f"{kind:8s} {name:40s} {use}")
        return
    for kind, items, fetch in groups:
        for name in items:
            print(f"{kind}: {name}", flush=True)
            fetch(name)
    size = sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file())
    print(f"listo: {size / 1e6:.0f} MB en {ROOT}")


if __name__ == "__main__":
    main()
