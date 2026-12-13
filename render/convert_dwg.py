#!/usr/bin/env python3
"""Convierte el modelo 3D del arquitecto (DWG de sólidos de AutoCAD) a un OBJ que Blender abre.

El modelo («departamentos campestre MOD 3D6.dwg») son sólidos ACIS ordenados por capa de material
(3D-TECHO, 3D-PISO INTERIOR, 3D-MADERA VERTICAL…). Blender no lee ni DWG ni ACIS, así que:

1. LibreDWG (dwg2dxf) pasa el DWG a DXF, con los sólidos dentro.
2. ezdxf lee cada sólido ACIS y lo vuelve malla (son poliédricos: caras planas y aristas rectas).
   LibreDWG parte los registros largos del ACIS en pedazos cortados en cualquier punto («coe» + «dge»);
   fix_sat los vuelve a pegar antes de leerlos. Las caras se leen con todos sus contornos: el mayor es el borde
   y los demás son huecos (las ventanas y puertas de un muro), que ezdxf por sí solo rellena.
   También lee caras 3D, mallas y polifaces, y entra a los bloques (los árboles) con su transformación.
3. Escribe un OBJ con un objeto y un material por capa, y un resumen JSON (capas, caras, medidas).

Uso (con el entorno de render/README.md):
    python render/convert_dwg.py "<ruta>/departamentos campestre MOD 3D6.dwg" render/build/kalun
Deja render/build/kalun.obj, kalun.mtl y kalun.json. render/build/ no va a git.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import ezdxf
from ezdxf.acis import api as acis
from ezdxf.math import Matrix44, Vec3
from ezdxf.math.triangulation import mapbox_earcut_3d
from ezdxf.render import MeshVertexMerger

DWG2DXF = shutil.which("dwg2dxf") or str(Path.home() / ".local/opt/libredwg/bin/dwg2dxf")
SOLIDS = {"3DSOLID", "REGION", "BODY", "SURFACE", "EXTRUDEDSURFACE", "LOFTEDSURFACE", "REVOLVEDSURFACE", "SWEPTSURFACE", "PLANESURFACE"}


class Collector:
    """Junta la geometría por capa: vértices y caras (índices desde 0)."""

    def __init__(self) -> None:
        self.verts: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
        self.faces: dict[str, list[tuple[int, ...]]] = defaultdict(list)
        self.stats: dict[str, int] = defaultdict(int)

    def add(self, layer: str, vertices, faces) -> None:
        base = len(self.verts[layer])
        self.verts[layer].extend((float(v[0]), float(v[1]), float(v[2])) for v in vertices)
        self.faces[layer].extend(tuple(base + i for i in face) for face in faces if len(face) >= 3)


def fix_sat(lines) -> list[str]:
    """Vuelve a pegar los registros ACIS que LibreDWG partió: cada registro termina en «#»; las tres líneas de
    encabezado y el marcador final quedan como están. Los pedazos se unen sin espacio (el corte es a la mitad)."""
    lines = list(lines)
    out = lines[:3]
    buf = ""
    for line in lines[3:]:
        if line.startswith("End-of-ACIS-data") and not buf:
            out.append(line)
            continue
        buf += line
        if buf.rstrip().endswith("#"):
            out.append(buf)
            buf = ""
    if buf:
        out.append(buf)
    return out


def _loop_points(loop) -> list[Vec3]:
    """Los vértices de un contorno en orden; un arco queda como su cuerda (en este modelo casi no hay)."""
    pts = []
    for coedge in loop.coedges():
        edge = coedge.edge
        vertex = edge.end_vertex if coedge.sense else edge.start_vertex
        pts.append(Vec3(vertex.point.location))
    return pts


def _area(pts: list[Vec3]) -> float:
    n = Vec3()
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += a.cross(b)
    return n.magnitude / 2


def body_mesh(body, stats) -> MeshVertexMerger:
    """Malla de un sólido ACIS poliédrico, con los huecos de cada cara (ventanas, puertas) respetados."""
    m = None if body.transform.is_none else body.transform.matrix
    mesh = MeshVertexMerger()
    lump = body.lump
    while not lump.is_none:
        shell = lump.shell
        while not shell.is_none:
            face = shell.face
            while not face.is_none:
                if face.surface.type != "plane-surface":
                    stats[f"cara curva:{face.surface.type}"] += 1
                else:
                    loops = [pts for pts in (_loop_points(lp) for lp in face.loops()) if len(pts) >= 3]
                    if loops:
                        loops.sort(key=_area, reverse=True)
                        if m is not None:
                            loops = [list(m.transform_vertices(pts)) for pts in loops]
                        outer, holes = loops[0], loops[1:]
                        polys = [list(t) for t in mapbox_earcut_3d(outer, holes)] if holes else [outer]
                        if holes:
                            stats["caras con hueco"] += 1
                        for poly in polys:
                            mesh.add_face(poly[::-1] if face.sense else poly)
                face = face.next_face
            shell = shell.next_shell
        lump = lump.next_lump
    return mesh


def to_dxf(src: Path, out_dir: Path) -> Path:
    if src.suffix.lower() == ".dxf":
        return src
    dxf = out_dir / (src.stem + ".dxf")
    if not dxf.exists() or dxf.stat().st_mtime < src.stat().st_mtime:
        print(f"dwg2dxf → {dxf.name}", flush=True)
        subprocess.run([DWG2DXF, "-y", "-o", str(dxf), str(src)], check=True, stdout=subprocess.DEVNULL)
    return dxf


def walk(entities, matrix: Matrix44 | None, layer_of_insert: str | None, out: Collector, doc, depth: int = 0) -> None:
    """Recorre entidades; en un bloque, las capas «0» toman la del bloque insertado (regla de AutoCAD)."""
    for e in entities:
        kind = e.dxftype()
        layer = e.dxf.get("layer", "0")
        if layer == "0" and layer_of_insert:
            layer = layer_of_insert
        try:
            if kind in SOLIDS:
                sat = getattr(e, "sat", None)
                bodies = acis.load(fix_sat(sat)) if sat else acis.load_dxf(e)
                for body in bodies:
                    mesh = body_mesh(body, out.stats)
                    if matrix is not None:
                        mesh.transform(matrix)
                    out.add(layer, mesh.vertices, mesh.faces)
                    out.stats["acis"] += 1
            elif kind == "3DFACE":
                pts = [e.dxf.vtx0, e.dxf.vtx1, e.dxf.vtx2, e.dxf.vtx3]
                if pts[3].isclose(pts[2]):
                    pts = pts[:3]
                if matrix is not None:
                    pts = list(matrix.transform_vertices(pts))
                out.add(layer, pts, [tuple(range(len(pts)))])
                out.stats["3dface"] += 1
            elif kind == "MESH":
                verts = list(e.vertices)
                if matrix is not None:
                    verts = list(matrix.transform_vertices(verts))
                out.add(layer, verts, [tuple(f) for f in e.faces])
                out.stats["mesh"] += 1
            elif kind == "POLYLINE" and e.is_poly_face_mesh:
                from ezdxf.render import MeshVertexMerger

                mesh = MeshVertexMerger.from_polyface(e)
                if matrix is not None:
                    mesh.transform(matrix)
                out.add(layer, mesh.vertices, mesh.faces)
                out.stats["polyface"] += 1
            elif kind == "INSERT" and depth < 8:
                block = doc.blocks.get(e.dxf.name)
                if block is None:
                    continue
                m = e.matrix44()
                if matrix is not None:
                    m = m @ matrix
                walk(block, m, layer, out, doc, depth + 1)
            else:
                out.stats[f"omitida:{kind}"] += 1
        except Exception as err:  # una entidad rota no detiene el resto; se cuenta
            out.stats[f"error:{kind}:{type(err).__name__}"] += 1


def write(out: Collector, dest: Path, units: str) -> dict:
    obj = dest.with_suffix(".obj")
    mtl = dest.with_suffix(".mtl")
    summary = {"units": units, "layers": {}, "stats": dict(out.stats)}
    mins = [float("inf")] * 3
    maxs = [float("-inf")] * 3
    with obj.open("w") as f, mtl.open("w") as m:
        f.write(f"# Modelo del arquitecto convertido por render/convert_dwg.py\nmtllib {mtl.name}\n")
        offset = 1
        for layer in sorted(out.verts):
            verts = out.verts[layer]
            faces = out.faces[layer]
            if not faces:
                continue
            name = layer.replace(" ", "_")
            m.write(f"newmtl {name}\nKd 0.8 0.8 0.8\n\n")
            f.write(f"o {name}\nusemtl {name}\n")
            for x, y, z in verts:
                f.write(f"v {x:.4f} {z:.4f} {-y:.4f}\n")  # Z arriba (AutoCAD) → Y arriba (OBJ)
                for i, c in enumerate((x, y, z)):
                    mins[i] = min(mins[i], c)
                    maxs[i] = max(maxs[i], c)
            for face in faces:
                f.write("f " + " ".join(str(offset + i) for i in face) + "\n")
            offset += len(verts)
            summary["layers"][layer] = {"vertices": len(verts), "faces": len(faces)}
    summary["bounds"] = {"min": mins, "max": maxs}
    dest.with_suffix(".json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser()
    dest = Path(sys.argv[2])
    dest.parent.mkdir(parents=True, exist_ok=True)
    dxf = to_dxf(src, dest.parent)
    doc = ezdxf.readfile(dxf)
    units = ezdxf.units.unit_name(doc.header.get("$INSUNITS", 0))
    out = Collector()
    walk(doc.modelspace(), None, None, out, doc)
    summary = write(out, dest, units)
    print(json.dumps({k: summary[k] for k in ("units", "stats", "bounds")}, indent=2, ensure_ascii=False))
    print(f"{len(summary['layers'])} capas → {dest.with_suffix('.obj')}")


if __name__ == "__main__":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    main()
