"""La escena de Kalún para Blender 5.2 + Cycles: el modelo del arquitecto con sus materiales, el cielo de la hora
del día, la vegetación y las cámaras con nombre. Corre sin interfaz:

    blender -b -P render/scene.py -- --shot hero --time golden --res 1600x900 --samples 128 --out render/build/hero.png

--time   golden (hora dorada) · morning (mañana suave) · day (día soleado) · blue (hora azul, con luces)
--save   además guarda el .blend armado (para revisarlo a mano).
Lee render/build/kalun.obj (de convert_dwg.py) y render/assets/ (de assets.py).
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from bmesh.geometry import intersect_face_point
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"

# El terreno útil: lo que cae fuera (piezas sueltas del dibujo del arquitecto) se borra.
SITE = {"x": (-12.0, 110.0), "y": (-22.0, 64.0)}
# La huella del edificio (para no plantar encima ni pegado a los muros).
TOWER = {"x": (47.3, 82.3), "y": (12.6, 27.6)}

HDRI = {
    "golden": ("kloppenheim_06_puresky", 0.36),  # relleno bajo: sombra fresca y fachada dorada (13 dic)
    # Mañana y día, también con el relleno bajo: a 1.0 la sombra sale casi tan blanca como la luz (13 dic). La mañana,
    # un poco más baja que el día y con su cielo visto más claro (`SKY_SEEN`): luz suave y cielo de mañana.
    "morning": ("qwantani_morning_puresky", 0.48),
    "day": ("kloofendal_48d_partly_cloudy_puresky", 0.6),
    # Hora azul: el sol ya se metió (su resplandor queda en el horizonte, del lado del sol de la toma) y el cielo, bajo,
    # deja que ganen los cuartos encendidos. Más alto, el cielo sale gris pálido; el de antes (qwantani_dusk_2) es un
    # atardecer con el sol todavía arriba (13 dic).
    "blue": ("qwantani_dawn_puresky", 0.17),
}

# Cuánto ve la cámara del cielo, por hora, frente a lo que alumbra (por omisión, 0.7).
SKY_SEEN = {"morning": 1.3}


# ── Materiales ──────────────────────────────────────────────────────────────────────────────────────────────


def _nodes(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    return mat, nt, bsdf


def textured(name: str, tex: str, size_m: float, tint=(1, 1, 1), value=1.0, rough_mul=1.0, bump=1.0, base=None, detail=1.0):
    """Un material con las texturas de Poly Haven proyectadas en caja a escala real (size_m metros por repetición).
    Con `base`, el color es ese tono parejo y la textura solo aporta `detail` (0 a 1) de su variación: así un
    acabado como el chukum queda limpio y sin manchas, con su relieve completo."""
    mat, nt, bsdf = _nodes(name)
    folder = ASSETS / "textures" / tex
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / size_m,) * 3
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])

    def img(kind: str, non_color: bool):
        files = sorted(folder.glob(f"{tex}_{kind}_2k.*"))
        if not files:
            return None
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(files[0]), check_existing=True)
        if non_color:
            node.image.colorspace_settings.name = "Non-Color"
        node.projection = "BOX"
        node.projection_blend = 0.25
        nt.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node

    diff = img("diff", False)
    if diff:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Value"].default_value = value
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(diff.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], mix.inputs["A"])
        mix.inputs["B"].default_value = (*tint, 1)
        if base is None:
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            flatten = nt.nodes.new("ShaderNodeMix")
            flatten.data_type = "RGBA"
            flatten.inputs["Factor"].default_value = detail
            flatten.inputs["A"].default_value = (*base, 1)
            nt.links.new(mix.outputs["Result"], flatten.inputs["B"])
            nt.links.new(flatten.outputs["Result"], bsdf.inputs["Base Color"])
    rough = img("rough", True)
    if rough:
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = rough_mul
        nt.links.new(rough.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs["Value"], bsdf.inputs["Roughness"])
    nor = img("nor_gl", True)
    if nor:
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump
        nt.links.new(nor.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def flat(name: str, color, rough=0.5, metallic=0.0, **extra):
    mat, nt, bsdf = _nodes(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    for k, v in extra.items():
        bsdf.inputs[k].default_value = v
    return mat


def glass(name: str):
    mat, nt, bsdf = _nodes(name)
    bsdf.inputs["Base Color"].default_value = (0.86, 0.9, 0.9, 1)
    bsdf.inputs["Roughness"].default_value = 0.0
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = 1.52
    return mat


def water(name: str):
    mat, nt, bsdf = _nodes(name)
    bsdf.inputs["Base Color"].default_value = (0.75, 0.93, 0.95, 1)
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = 1.333
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def lawn(name: str, dark=(0.065, 0.1, 0.028), light=(0.13, 0.17, 0.055)):
    """El pasto de los jardines visto de lejos: verde con manchas suaves (de cerca lo cubren las matas)."""
    mat, nt, bsdf = _nodes(name)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat


def asphalt(name: str):
    """Asfalto de calle residencial con algunos años: gris parejo con su grano fino, sin grietas."""
    mat, nt, bsdf = _nodes(name)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 180.0
    grain.inputs["Detail"].default_value = 4.0
    patch = nt.nodes.new("ShaderNodeTexNoise")
    patch.inputs["Scale"].default_value = 0.08
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.075, 0.074, 0.073, 1)
    ramp.color_ramp.elements[1].color = (0.13, 0.126, 0.12, 1)
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.6
    nt.links.new(coord.outputs["Object"], grain.inputs["Vector"])
    nt.links.new(coord.outputs["Object"], patch.inputs["Vector"])
    nt.links.new(grain.outputs["Fac"], mix.inputs[0])
    nt.links.new(patch.outputs["Fac"], mix.inputs[2])
    nt.links.new(mix.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.88
    return mat


def mosaic(name: str):
    """El veneciano de la alberca: teselas de vidrio azul de 2 cm con su junta clara."""
    mat, nt, bsdf = _nodes(name)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 45.0
    brick.inputs["Mortar Size"].default_value = 0.04
    brick.inputs["Color1"].default_value = (0.02, 0.28, 0.42, 1)
    brick.inputs["Color2"].default_value = (0.05, 0.38, 0.52, 1)
    brick.inputs["Mortar"].default_value = (0.78, 0.8, 0.8, 1)
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.08
    return mat


def marble(name: str):
    """El mármol de la barra del roof, como en los renders del arquitecto: café muy oscuro, con vetas claras y finas que
    se cruzan en red (bordes de celdas torcidas por ruido) y otras más tenues; pulido."""
    mat, nt, bsdf = _nodes(name)
    n, links = nt.nodes, nt.links
    coord = n.new("ShaderNodeTexCoord")
    warp = n.new("ShaderNodeTexNoise")
    warp.inputs["Scale"].default_value = 0.9
    warp.inputs["Detail"].default_value = 5.0
    links.new(coord.outputs["Object"], warp.inputs["Vector"])
    centered = n.new("ShaderNodeVectorMath")
    centered.operation = "SUBTRACT"
    centered.inputs[1].default_value = (0.5, 0.5, 0.5)
    links.new(warp.outputs["Color"], centered.inputs[0])
    amount = n.new("ShaderNodeVectorMath")
    amount.operation = "SCALE"
    amount.inputs["Scale"].default_value = 0.7
    links.new(centered.outputs["Vector"], amount.inputs[0])
    bent = n.new("ShaderNodeVectorMath")
    bent.operation = "ADD"
    links.new(coord.outputs["Object"], bent.inputs[0])
    links.new(amount.outputs["Vector"], bent.inputs[1])
    veins = None
    for scale, width, weight in ((1.6, 0.010, 1.0), (4.5, 0.006, 0.45)):
        cells = n.new("ShaderNodeTexVoronoi")
        cells.feature = "DISTANCE_TO_EDGE"
        cells.inputs["Scale"].default_value = scale
        links.new(bent.outputs["Vector"], cells.inputs["Vector"])
        line = n.new("ShaderNodeMapRange")
        line.inputs["From Min"].default_value = 0.0
        line.inputs["From Max"].default_value = width
        line.inputs["To Min"].default_value = weight
        line.inputs["To Max"].default_value = 0.0
        links.new(cells.outputs["Distance"], line.inputs["Value"])
        if veins is None:
            veins = line.outputs["Result"]
        else:
            both = n.new("ShaderNodeMath")
            both.operation = "MAXIMUM"
            links.new(veins, both.inputs[0])
            links.new(line.outputs["Result"], both.inputs[1])
            veins = both.outputs[0]
    cloud = n.new("ShaderNodeTexNoise")
    cloud.inputs["Scale"].default_value = 2.5
    cloud.inputs["Detail"].default_value = 6.0
    links.new(bent.outputs["Vector"], cloud.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.03, 0.019, 0.015, 1)
    ramp.color_ramp.elements[1].color = (0.085, 0.055, 0.042, 1)
    links.new(cloud.outputs["Fac"], ramp.inputs["Fac"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.5, 0.44, 0.38, 1)
    links.new(veins, mix.inputs["Factor"])
    links.new(ramp.outputs["Color"], mix.inputs["A"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.1
    bsdf.inputs["Coat Weight"].default_value = 0.35
    return mat


def build_materials() -> dict[str, bpy.types.Material]:
    walnut = textured("madera", "european_walnut_veneer_04", 1.4, tint=(1.0, 0.86, 0.74), value=0.5, rough_mul=0.95)
    return {
        "3D-MURO": textured("muro", "grey_plaster_02", 4.0, base=(0.74, 0.71, 0.66), detail=0.22, bump=0.5),
        "3D-MURO_COLOR": textured("muro color", "beige_wall_002", 3.0, base=(0.66, 0.6, 0.5), detail=0.3, bump=0.5),
        "3d-muro_acento": textured("muro acento", "plaster_grey_04", 3.0, base=(0.36, 0.35, 0.34), detail=0.35, bump=0.7),
        "3d-muros_int": textured("muro interior", "plastered_wall", 2.0, value=1.15, bump=0.3),
        "3D-TECHO": textured("plafón", "plastered_wall", 2.0, value=1.15, bump=0.3),
        "3D-MADERA_HORIZONTAL": walnut,
        "3D-MADERA_VERTICAL": walnut,
        # Los frentes de la contrabarra, latón satinado como en los renders del arquitecto.
        "3d-barra_cajones": flat("latón", (0.56, 0.42, 0.22), rough=0.38, metallic=1.0),
        "3D-CONCRETO": textured("concreto", "concrete_floor_02", 3.0, value=1.05),
        "3D-BANQUETA": textured("banqueta", "concrete_pavement", 2.5, value=1.08),
        "3D-CALLE": asphalt("calle"),
        "3D-PISO_INTERIOR": textured("piso interior", "marble_01", 1.8, value=1.05, rough_mul=0.6),
        "3D-CRISTAL": glass("cristal"),
        "3D-AGUA": water("agua"),
        "3D-VENECIANO": mosaic("veneciano"),
        "3D-ALUMINIO": flat("aluminio", (0.035, 0.034, 0.033), rough=0.32, metallic=1.0),
        "3D-CROMO": flat("cromo", (0.9, 0.9, 0.9), rough=0.08, metallic=1.0),
        "3D-ACERO": flat("acero", (0.4, 0.4, 0.4), rough=0.35, metallic=1.0),
        # La capa se llama ónix, pero en los renders del arquitecto la barra es de mármol café oscuro (13 dic).
        "3D-ONIX": marble("mármol de la barra"),
        "3d-amarillo": flat("amarillo", (0.85, 0.62, 0.08), rough=0.6),
        "3D-JARDIN": lawn("pasto"),
        "3d-mural": textured("mural", "plaster_grey_04", 2.0, value=0.9),
        "3D-CONTEXTO": textured("barda vecina", "grey_plaster_02", 2.4, value=1.05),
        "0": textured("varios", "grey_plaster_02", 2.4, value=1.1),
    }


# ── Modelo ──────────────────────────────────────────────────────────────────────────────────────────────────


def load_model(obj_path: Path) -> list[bpy.types.Object]:
    bpy.ops.wm.obj_import(filepath=str(obj_path))
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name == "0"]:
        bpy.data.objects.remove(o)
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    # El importador gira el objeto en vez de las coordenadas: se pasa el giro a la malla, así lo local es el mundo
    # (z arriba, en metros, como en el modelo del arquitecto) y lo que sigue puede medir sobre los vértices.
    for o in objs:
        o.data.transform(o.matrix_world)
        o.matrix_world.identity()
    (x0, x1), (y0, y1) = SITE["x"], SITE["y"]
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        far = [v for v in bm.verts if not (x0 <= v.co.x <= x1 and y0 <= v.co.y <= y1)]
        if o.name == "0":  # piezas sueltas del dibujo: solo vale lo que cae sobre la torre
            far += [v for v in bm.verts if v not in far and not near_tower(v.co.x, v.co.y, 0.5)]
        bmesh.ops.delete(bm, geom=far, context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        for p in o.data.polygons:
            p.use_smooth = False
    drop_doubled_walls(objs)
    mats = build_materials()
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mats.get(o.name) or mats["0"])
    return objs


def _plane_key(f: bmesh.types.BMFace) -> tuple[int, int] | None:
    """El plano de una cara alineada a un eje, redondeado a 4 mm (las inclinadas no cuentan)."""
    axis = max(range(3), key=lambda i: abs(f.normal[i]))
    if abs(f.normal[axis]) < 0.999:
        return None
    return axis, round(f.calc_center_median()[axis] / 0.004)


def drop_doubled_walls(objs: list[bpy.types.Object]) -> None:
    """En el modelo, algunos muros del patio están dibujados dos veces en el mismo plano: el acabado exterior
    (3D-MURO) y el interior (3d-muros_int). Dos caras en el mismo plano se tapan la luz una a la otra y el muro sale
    negro (13 dic). Se borra la cara interior cuando una exterior la cubre entera; las que solo se tocan se quedan."""
    outer = next((o for o in objs if o.name == "3D-MURO"), None)
    inner = next((o for o in objs if o.name == "3d-muros_int"), None)
    if outer is None or inner is None:
        return
    ob = bmesh.new()
    ob.from_mesh(outer.data)
    ob.normal_update()
    planes: dict[tuple[int, int], list[bmesh.types.BMFace]] = {}
    for f in ob.faces:
        k = _plane_key(f)
        if k:
            planes.setdefault(k, []).append(f)
    ib = bmesh.new()
    ib.from_mesh(inner.data)
    ib.normal_update()
    gone = []
    for f in ib.faces:
        k = _plane_key(f)
        if not k:
            continue
        near = [g for dk in (-1, 0, 1) for g in planes.get((k[0], k[1] + dk), [])]
        if not near:
            continue
        c = f.calc_center_median()
        # Cada esquina, 1 cm hacia el centro (en el borde, la prueba de "dentro" es ambigua), y el centro.
        pts = [c] + [v.co + (c - v.co).normalized() * min(0.01, (c - v.co).length / 2) for v in f.verts]
        if all(any(intersect_face_point(g, q) for g in near) for q in pts):
            gone.append(f)
    bmesh.ops.delete(ib, geom=gone, context="FACES")
    ib.to_mesh(inner.data)
    ib.free()
    ob.free()
    print(f"muros dobles: {len(gone)} caras interiores borradas")


# ── Ventanas habitadas: cortinas y luces ────────────────────────────────────────────────────────────────────

TOWER_CENTER = Vector((64.8, 20.1, 0))
# Cuántas ventanas tienen luz encendida y cuánta, según la hora.
INTERIOR = {"golden": (0.22, 35.0), "morning": (0.0, 0.0), "day": (0.0, 0.0), "blue": (0.82, 140.0)}


def sheer_material():
    mat = bpy.data.materials.get("cortina")
    if mat:
        return mat
    mat, nt, bsdf = _nodes("cortina")
    bsdf.inputs["Base Color"].default_value = (0.93, 0.9, 0.85, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    trans = nt.nodes.new("ShaderNodeBsdfTranslucent")
    trans.inputs["Color"].default_value = (0.95, 0.9, 0.82, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.55
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])
    return mat


def _islands(bm: bmesh.types.BMesh) -> list[list[bmesh.types.BMFace]]:
    seen: set[int] = set()
    out = []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, island = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            island.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        out.append(island)
    return out


def dress_windows(objs: list[bpy.types.Object], time_of_day: str, power: float = 1.0, seed: int = 11) -> None:
    """Cada ventana alta (un grupo de caras de cristal de más de 1.3 m) lleva por dentro una cortina translúcida
    con pliegues, corrida a un lado; una parte, según la hora, lleva además una luz cálida encendida (`power` la
    escala: de cerca, como las puertas del gimnasio desde el roof, la de la fachada se ve quemada)."""
    glass = next((o for o in objs if o.name == "3D-CRISTAL"), None)
    if glass is None:
        return
    rnd = random.Random(seed)
    ratio, watts = INTERIOR[time_of_day]
    bm = bmesh.new()
    bm.from_mesh(glass.data)
    bm.faces.ensure_lookup_table()
    me = bpy.data.meshes.new("cortinas")
    cb = bmesh.new()
    lights = 0
    for island in _islands(bm):
        verts = {v for f in island for v in f.verts}
        zs = [v.co.z for v in verts]
        z0, z1 = min(zs), max(zs)
        if z1 - z0 < 1.3 or z0 < 2.5:  # barandales y planta baja: sin cortina
            continue
        side = max((f for f in island if abs(f.normal.z) < 0.2), key=lambda f: f.calc_area(), default=None)
        if side is None:
            continue
        n = side.normal.copy()
        n.z = 0
        n.normalize()
        center = sum((v.co for v in verts), Vector()) / len(verts)
        inward = n if (TOWER_CENTER - center).dot(n) > 0 else -n
        tangent = Vector((-inward.y, inward.x, 0))
        ts = [(v.co - center).dot(tangent) for v in verts]
        t0, t1 = min(ts), max(ts)
        width = t1 - t0
        if width < 0.5:
            continue
        cover = rnd.uniform(0.3, 0.75)
        start = t0 if rnd.random() < 0.5 else t1 - width * cover
        base = center + inward * 0.28
        cols = max(4, int(width * cover / 0.07))
        grid = []
        for i in range(cols + 1):
            t = start + width * cover * i / cols
            fold = 0.045 * math.sin(i * math.pi / 1.3)
            row = []
            for z in (z0 + 0.05, z1 - 0.05):
                co = base + tangent * t + inward * fold
                co.z = z
                row.append(cb.verts.new(co))
            grid.append(row)
        for a, b in zip(grid, grid[1:]):
            cb.faces.new((a[0], b[0], b[1], a[1]))
        if ratio and rnd.random() < ratio:
            # Un plafón cálido a 2.4 m de la ventana, pegado al techo y alumbrando hacia abajo: se ve el cuarto
            # encendido a través de la cortina. (Un foco cerca de la cortina dejaba un disco blanco en la tela.)
            lamp = bpy.data.lights.new("interior", "AREA")
            lamp.shape = "DISK"
            lamp.size = 0.9
            lamp.energy = watts * 2.5 * rnd.uniform(0.7, 1.2) * power
            lamp.color = (1.0, 0.72, 0.45)
            ob = bpy.data.objects.new("interior", lamp)
            ob.location = center + inward * 2.4
            ob.location.z = z1 - 0.12
            ob.visible_camera = False  # se ve su luz, no la lámpara
            bpy.context.scene.collection.objects.link(ob)
            lights += 1
    cb.to_mesh(me)
    cb.free()
    bm.free()
    ob = bpy.data.objects.new("cortinas", me)
    ob.data.materials.append(sheer_material())
    bpy.context.scene.collection.objects.link(ob)
    print(f"ventanas: {len(me.polygons)} paños de cortina, {lights} luces")


# ── Cielo y sol ─────────────────────────────────────────────────────────────────────────────────────────────


def sun_in_hdri(img: bpy.types.Image) -> tuple[float, float, float]:
    """La dirección del sol en el HDRI (azimut y elevación en radianes, del píxel más brillante) y un tope de brillo
    para el cielo: lo que pasa de él es el disco del sol y su halo, que aporta la lámpara."""
    import numpy as np

    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    lum = px[:, 0] * 0.2126 + px[:, 1] * 0.7152 + px[:, 2] * 0.0722
    bi = int(np.argmax(lum))
    cap = float(np.percentile(lum, 99.7))
    x, y = bi % w, bi // w
    # Cycles lee un equirectangular con u = 0.5 - atan2(y, x) / 2π: de ahí el azimut (desde +x, antihorario).
    azimuth = (0.5 - x / w) * 2 * math.pi
    elevation = (y / h - 0.5) * math.pi
    return azimuth, elevation, cap


def setup_world(time_of_day: str, sun_azimuth_deg: float, sky: float = 1.0, sun_min_el_deg: float = 9.0,
                sky_seen: float | None = None) -> None:
    name, strength = HDRI[time_of_day]
    strength *= sky
    world = bpy.data.worlds.new(time_of_day)
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / "hdri" / f"{name}_4k.exr"))
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    az, el, cap = sun_in_hdri(env.image)
    # Gira el cielo para que su sol quede en el azimut que pide la toma (el mapeo gira el vector de lectura, así
    # que el cielo se mueve al revés del ángulo).
    rot = az - math.radians(sun_azimuth_deg)
    mapping.inputs["Rotation"].default_value = (0, 0, rot)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    bg = nt.nodes["Background"]
    # La cámara ve el cielo a otra intensidad de la que alumbra: a 70% (como con un polarizador), azul profundo y sombras
    # abiertas; en la mañana, más claro, porque con el sol detrás el cuadro mira el cielo más oscuro (`SKY_SEEN`).
    path = nt.nodes.new("ShaderNodeLightPath")
    seen = nt.nodes.new("ShaderNodeMath")
    seen.operation = "MULTIPLY_ADD"
    if sky_seen is None:
        sky_seen = SKY_SEEN.get(time_of_day, 0.7)
    seen.inputs[1].default_value = (sky_seen - 1.0) * strength
    seen.inputs[2].default_value = strength
    nt.links.new(path.outputs["Is Camera Ray"], seen.inputs[0])
    nt.links.new(seen.outputs["Value"], bg.inputs["Strength"])
    sky = env.outputs["Color"]
    if time_of_day != "blue" and el > math.radians(1):
        # El sol del HDRI se quita (el cielo se topa en su brillo normal) y lo pone la lámpara: un solo sol, con su
        # sombra nítida y sin un segundo disco reflejado en los vidrios.
        clamp = nt.nodes.new("ShaderNodeMix")
        clamp.data_type = "RGBA"
        clamp.blend_type = "DARKEN"
        clamp.inputs["Factor"].default_value = 1.0
        clamp.inputs["B"].default_value = (cap, cap, cap, 1)
        nt.links.new(sky, clamp.inputs["A"])
        sky = clamp.outputs["Result"]
    nt.links.new(sky, bg.inputs["Color"])
    if time_of_day != "blue" and el > math.radians(1):
        sun = bpy.data.lights.new("sol", "SUN")
        sun.angle = math.radians(0.6)
        sun.energy = {"golden": 5.2, "morning": 3.0, "day": 4.6}[time_of_day]
        sun.color = {"golden": (1.0, 0.58, 0.32), "morning": (1.0, 0.9, 0.8), "day": (1.0, 0.97, 0.93)}[time_of_day]
        ob = bpy.data.objects.new("sol", sun)
        bpy.context.scene.collection.objects.link(ob)
        a = math.radians(sun_azimuth_deg)
        # Un sol pegado al horizonte deja el suelo entero en la sombra de setos y árboles: la lámpara va al menos a
        # 9° (o a lo que pida la toma), todavía luz dorada y rasante, aunque el cielo lo tenga más bajo. El dorado
        # lo da el color de la lámpara, no la altura.
        el = max(el, math.radians(sun_min_el_deg))
        d = Vector((math.cos(el) * math.cos(a), math.cos(el) * math.sin(a), math.sin(el)))
        ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    print(f"cielo {name}: sol a {math.degrees(el):.1f}° de elevación, girado a {sun_azimuth_deg:.0f}°")


# ── Vegetación ──────────────────────────────────────────────────────────────────────────────────────────────


def append_variants(name: str, lod: str = "LOD0") -> list[bpy.types.Collection]:
    """Cada .blend de Poly Haven trae varias variantes y niveles de detalle en fila, más piezas sueltas y la red de
    nodos con que se arman. De ahí se toma una colección por variante (solo el nivel `lod`), centrada en el origen."""
    path = ASSETS / "models" / name / f"{name}_2k.blend"
    if not path.exists():
        print(f"falta {name}")
        return []
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.endswith(f"_{lod}") and "branches" not in n and "leaves_" not in n]
    out = []
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        o.location = (0, 0, 0)
        coll = bpy.data.collections.new(o.name)
        coll.objects.link(o)
        out.append(coll)
    return out


def instance(coll: bpy.types.Collection, loc, scale=1.0, rot=None) -> None:
    e = bpy.data.objects.new(f"{coll.name}.i", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = coll
    e.location = loc
    e.scale = (scale,) * 3
    e.rotation_euler = Euler((0, 0, rot if rot is not None else random.uniform(0, math.tau)))
    bpy.context.scene.collection.objects.link(e)


def make_palm(height: float, lean: float, seed: int) -> bpy.types.Collection:
    """Una palmera por código: tronco anillado que se inclina y una corona de hojas que suben y caen en arco,
    cada una con sus foliolos colgando (Poly Haven no tiene palmeras)."""
    rnd = random.Random(seed)
    coll = bpy.data.collections.new(f"palmera.{seed}")
    # Tronco: curva con biselado, más ancha abajo.
    curve = bpy.data.curves.new("tronco", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.21
    curve.bevel_resolution = 3
    spl = curve.splines.new("BEZIER")
    spl.bezier_points.add(2)
    pts = [(0, 0, 0), (lean * 0.25, 0, height * 0.5), (lean, 0, height)]
    for bp, p in zip(spl.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = 1.0
    spl.bezier_points[0].radius = 1.25
    spl.bezier_points[2].radius = 0.75
    trunk = bpy.data.objects.new("tronco", curve)
    trunk.data.materials.append(palm_material("corteza", (0.23, 0.2, 0.17), bark=True))
    coll.objects.link(trunk)
    # Hojas: cada una es una cinta de foliolos a lo largo de una curva que sube y cae.
    me = bpy.data.meshes.new("hojas")
    bm = bmesh.new()
    top = Vector((lean, 0, height))
    n = 26
    for i in range(n):
        az = (i / n) * math.tau * 2.399 + rnd.uniform(-0.1, 0.1)  # ángulo áureo: la corona sin huecos
        up = rnd.uniform(0.1, 0.85)
        length = rnd.uniform(3.4, 4.6)
        d = Vector((math.cos(az), math.sin(az), 0))
        side = Vector((-d.y, d.x, 0))
        steps = 30
        for s in range(steps):
            t = s / (steps - 1)
            # La nervadura: sale hacia arriba y cae por su peso.
            p = top + d * (length * t) + Vector((0, 0, length * (up * t - (0.55 + 0.25 * (1 - up)) * t * t)))
            lf = 0.95 * math.sin(math.pi * min(1, 0.12 + t)) * (1 - 0.3 * t)
            droop = Vector((0, 0, -lf * 0.55))
            for sgn in (1, -1):
                a = p
                b = p + side * sgn * lf * 0.22 + d * 0.05
                c = p + side * sgn * lf + d * 0.18 + droop
                verts = [bm.verts.new(a), bm.verts.new(b), bm.verts.new(c)]
                bm.faces.new(verts)
    bm.to_mesh(me)
    bm.free()
    leaves = bpy.data.objects.new("hojas", me)
    leaves.data.materials.append(palm_material("hoja de palmera", (0.13, 0.2, 0.07)))
    coll.objects.link(leaves)
    return coll


def palm_material(name: str, color, bark=False):
    mat, nt, bsdf = _nodes(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.85 if bark else 0.55
    if not bark:
        bsdf.inputs["Subsurface Weight"].default_value = 0.0
        bsdf.inputs["Transmission Weight"].default_value = 0.0
        mat.use_backface_culling = False
        # Las hojas dejan pasar algo de luz: un traslúcido mezclado da el brillo del contraluz.
        trans = nt.nodes.new("ShaderNodeBsdfTranslucent")
        trans.inputs["Color"].default_value = (0.22, 0.32, 0.08, 1)
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = 0.3
        out = nt.nodes["Material Output"]
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        noise = nt.nodes.new("ShaderNodeTexWave")
        noise.wave_type = "BANDS"
        noise.bands_direction = "Z"
        noise.inputs["Scale"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.5
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def hedge(name: str, a: Vector, b: Vector, height: float, depth: float) -> None:
    """Un seto recortado (como los de ficus de Campestre) entre dos puntos: una caja subdividida cuyo borde se
    desplaza con ruido de hojas, para que el corte se vea vivo y no de plástico."""
    d = b - a
    length = d.length
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(length, depth, height), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, height / 2), verts=bm.verts)
    # Resolución de ~15 cm en cada dirección: sin ella, el relieve de hojas no tiene dónde moverse.
    for axis, size in ((0, length), (1, depth), (2, height)):
        edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[axis]) > 1e-4]
        cuts = max(1, int(size / 0.15))
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (a + b) / 2
    ob.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    bpy.context.scene.collection.objects.link(ob)
    bev = ob.modifiers.new("canto", "BEVEL")
    bev.width = min(0.18, height * 0.2)
    bev.segments = 3
    sub = ob.modifiers.new("detalle", "SUBSURF")
    sub.levels = sub.render_levels = 1
    for i, (kind, size, strength) in enumerate((("CLOUDS", 0.4, 0.2), ("VORONOI", 0.07, 0.07))):
        tex = bpy.data.textures.new(f"{name}.hojas{i}", kind)
        tex.noise_scale = size
        disp = ob.modifiers.new(f"hojas{i}", "DISPLACE")
        disp.texture = tex
        disp.strength = strength
        disp.mid_level = 0.5
    leafify(ob, 110.0, 0.06, 0.032)


def foliage_material(name: str):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat, nt, bsdf = _nodes(name)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 28.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.012, 0.03, 0.008, 1)
    ramp.color_ramp.elements[1].color = (0.05, 0.095, 0.022, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    # Los huecos entre hojas, más oscuros: la oclusión multiplica el color.
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.25
    shade = nt.nodes.new("ShaderNodeMix")
    shade.data_type = "RGBA"
    shade.blend_type = "MULTIPLY"
    shade.inputs["Factor"].default_value = 0.85
    nt.links.new(ramp.outputs["Color"], shade.inputs["A"])
    nt.links.new(ao.outputs["AO"], shade.inputs["B"])
    nt.links.new(shade.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Subsurface Weight"].default_value = 0.0
    return mat


# Las matas cerca de la cámara: pasto de jardín cuidado, corto y tupido. Altas (1.6 a 2.8 veces) parecían potrero y
# con la luz rasante se hacían sombra entre ellas: el primer plano salía oscuro. Medianas y ralas (0.5 a 0.8, 40 por
# m²) se leían como puntos oscuros sobre el césped (13 dic).
GRASS_SCALE = (0.18, 0.3)
GRASS_DENSITY = 450.0


def scatter_grass(ground: bpy.types.Object, grass: list[bpy.types.Collection], center: Vector, radius: float,
                  density: float = GRASS_DENSITY, scale: tuple[float, float] = GRASS_SCALE) -> None:
    """Matas de pasto sobre el jardín, solo cerca de la cámara (más lejos basta el color del pasto)."""
    if not grass:
        return
    coll = bpy.data.collections.new("pasto")
    for c in grass:
        for o in c.objects:
            coll.objects.link(o)
    gn = bpy.data.node_groups.new("pasto", "GeometryNodeTree")
    gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = gn.nodes
    gin, gout = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    pos = n.new("GeometryNodeInputPosition")
    dist = n.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = center
    near = n.new("FunctionNodeCompare")
    near.data_type = "FLOAT"
    near.operation = "LESS_THAN"
    near.inputs["B"].default_value = radius
    normal = n.new("GeometryNodeInputNormal")
    sep = n.new("ShaderNodeSeparateXYZ")
    up = n.new("FunctionNodeCompare")
    up.data_type = "FLOAT"
    up.operation = "GREATER_THAN"
    up.inputs["B"].default_value = 0.9
    both = n.new("FunctionNodeBooleanMath")
    both.operation = "AND"
    dist_pts = n.new("GeometryNodeDistributePointsOnFaces")
    dist_pts.inputs["Density"].default_value = density
    info = n.new("GeometryNodeCollectionInfo")
    info.inputs["Separate Children"].default_value = True
    info.inputs["Reset Children"].default_value = True
    info.inputs["Collection"].default_value = coll
    inst = n.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True
    rnd_rot = n.new("FunctionNodeRandomValue")
    rnd_rot.data_type = "FLOAT_VECTOR"
    rnd_rot.inputs["Min"].default_value = (0, 0, 0)
    rnd_rot.inputs["Max"].default_value = (0, 0, math.tau)
    rnd_scale = n.new("FunctionNodeRandomValue")
    rnd_scale.data_type = "FLOAT"
    rnd_scale.inputs["Min"].default_value, rnd_scale.inputs["Max"].default_value = scale
    rnd_pick = n.new("FunctionNodeRandomValue")
    rnd_pick.data_type = "INT"
    rnd_pick.inputs["Min"].default_value = 0
    rnd_pick.inputs["Max"].default_value = 999
    join = n.new("GeometryNodeJoinGeometry")
    links = gn.links
    links.new(pos.outputs[0], dist.inputs[0])
    links.new(dist.outputs["Value"], near.inputs["A"])
    links.new(normal.outputs[0], sep.inputs[0])
    links.new(sep.outputs["Z"], up.inputs["A"])
    links.new(near.outputs[0], both.inputs[0])
    links.new(up.outputs[0], both.inputs[1])
    links.new(gin.outputs[0], dist_pts.inputs["Mesh"])
    links.new(both.outputs[0], dist_pts.inputs["Selection"])
    links.new(dist_pts.outputs["Points"], inst.inputs["Points"])
    links.new(info.outputs[0], inst.inputs["Instance"])
    links.new(rnd_rot.outputs["Value"], inst.inputs["Rotation"])
    links.new(rnd_scale.outputs["Value"], inst.inputs["Scale"])
    links.new(rnd_pick.outputs["Value"], inst.inputs["Instance Index"])
    links.new(gin.outputs[0], join.inputs[0])
    links.new(inst.outputs[0], join.inputs[0])
    links.new(join.outputs[0], gout.inputs[0])
    mod = ground.modifiers.new("pasto", "NODES")
    mod.node_group = gn


def leaf_material():
    """La hoja: verde con su variación por hoja (cada instancia toma un tono) y luz que la atraviesa."""
    mat = bpy.data.materials.get("hoja")
    if mat:
        return mat
    mat, nt, bsdf = _nodes("hoja")
    info = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.026, 0.06, 0.016, 1)
    ramp.color_ramp.elements[1].color = (0.09, 0.15, 0.035, 1)
    mid = ramp.color_ramp.elements.new(0.8)
    mid.color = (0.14, 0.19, 0.05, 1)
    nt.links.new(info.outputs["Random"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    bsdf.inputs["Specular IOR Level"].default_value = 0.6
    trans = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(ramp.outputs["Color"], trans.inputs["Color"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.4  # a contraluz, el borde de la copa se enciende
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])
    return mat


def leaf_mesh(length: float, width: float, count: int = 10) -> bpy.types.Object:
    """Un ramito: `count` hojas elípticas y un poco curvadas que salen de un mismo punto en distintas direcciones.
    Instanciar ramitos en vez de hojas sueltas da el mismo follaje con diez veces menos instancias."""
    name = f"ramito {length:.2f}"
    ob = bpy.data.objects.get(name)
    if ob:
        return ob
    rnd = random.Random(int(length * 1000))
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = 8
    for k in range(count):
        yaw = k / count * math.tau + rnd.uniform(-0.3, 0.3)
        pitch = rnd.uniform(-0.5, 0.6)
        size = rnd.uniform(0.8, 1.15)
        rot = Euler((0, -pitch, yaw)).to_matrix()
        offset = Vector((math.cos(yaw), math.sin(yaw), rnd.uniform(-0.2, 0.4))) * length * 0.35
        ring = []
        for i in range(n):
            t = i / n * math.tau
            x = (math.cos(t) * 0.5 + 0.5) * length * size
            y = math.sin(t) * width * size * 0.5
            z = -0.18 * width * (math.cos(t) * 0.5 + 0.5) ** 2
            ring.append(bm.verts.new(rot @ Vector((x, y, z)) + offset))
        bm.faces.new(ring)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(leaf_material())
    return ob


def leafify(ob: bpy.types.Object, density: float, length: float, width: float) -> None:
    """Cubre una superficie (copa o seto) de hojas instanciadas: puntos repartidos sobre ella, cada uno con una hoja
    orientada hacia afuera con un giro al azar y su propio tamaño. La superficie queda debajo, oscura, como el
    interior en sombra del follaje."""
    leaf = leaf_mesh(length, width)
    gn = bpy.data.node_groups.get("hojas")
    if gn is None:
        gn = bpy.data.node_groups.new("hojas", "GeometryNodeTree")
        gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        gn.interface.new_socket("Densidad", in_out="INPUT", socket_type="NodeSocketFloat")
        gn.interface.new_socket("Hoja", in_out="INPUT", socket_type="NodeSocketObject")
        gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        n, links = gn.nodes, gn.links
        gin, gout = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
        dist = n.new("GeometryNodeDistributePointsOnFaces")
        obinfo = n.new("GeometryNodeObjectInfo")
        inst = n.new("GeometryNodeInstanceOnPoints")
        align = n.new("FunctionNodeAlignRotationToVector")
        align.axis = "Z"
        rnd_rot = n.new("FunctionNodeRandomValue")
        rnd_rot.data_type = "FLOAT_VECTOR"
        rnd_rot.inputs["Min"].default_value = (-0.9, -0.9, 0)
        rnd_rot.inputs["Max"].default_value = (0.9, 0.9, math.tau)
        rotate = n.new("FunctionNodeRotateRotation")
        rotate.rotation_space = "LOCAL"
        e2r = n.new("FunctionNodeEulerToRotation")
        rnd_scale = n.new("FunctionNodeRandomValue")
        rnd_scale.data_type = "FLOAT"
        rnd_scale.inputs["Min"].default_value = 0.7
        rnd_scale.inputs["Max"].default_value = 1.3
        join = n.new("GeometryNodeJoinGeometry")
        links.new(gin.outputs["Geometry"], dist.inputs["Mesh"])
        links.new(gin.outputs["Densidad"], dist.inputs["Density"])
        links.new(gin.outputs["Hoja"], obinfo.inputs["Object"])
        links.new(dist.outputs["Normal"], align.inputs["Vector"])
        links.new(rnd_rot.outputs["Value"], e2r.inputs["Euler"])
        links.new(align.outputs["Rotation"], rotate.inputs["Rotation"])
        links.new(e2r.outputs["Rotation"], rotate.inputs["Rotate By"])
        links.new(dist.outputs["Points"], inst.inputs["Points"])
        links.new(obinfo.outputs["Geometry"], inst.inputs["Instance"])
        links.new(rotate.outputs["Rotation"], inst.inputs["Rotation"])
        links.new(rnd_scale.outputs["Value"], inst.inputs["Scale"])
        links.new(gin.outputs["Geometry"], join.inputs["Geometry"])
        links.new(inst.outputs["Instances"], join.inputs["Geometry"])
        links.new(join.outputs["Geometry"], gout.inputs["Geometry"])
    mod = ob.modifiers.new("hojas", "NODES")
    mod.node_group = gn
    ids = {s.name: s.identifier for s in gn.interface.items_tree if getattr(s, "in_out", "") == "INPUT"}
    # Blender 5: las entradas del modificador se asignan por su identificador, en .value.
    getattr(mod.properties.inputs, ids["Densidad"]).value = density
    getattr(mod.properties.inputs, ids["Hoja"]).value = leaf
    # La superficie de abajo, en sombra: el interior del follaje.
    ob.data.materials.clear()
    ob.data.materials.append(flat_cached("follaje interior", (0.008, 0.018, 0.005), 0.9))


def flat_cached(name: str, color, rough: float):
    return bpy.data.materials.get(name) or flat(name, color, rough=rough)


def far_canopy_material():
    """La copa vista de lejos (la aérea): el color de conjunto de las hojas, en grumos con su sombra entre ellos, sin
    hojas sueltas."""
    mat = bpy.data.materials.get("copa de lejos")
    if mat:
        return mat
    mat, nt, bsdf = _nodes("copa de lejos")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 3.5
    info = nt.nodes.new("ShaderNodeObjectInfo")
    tint = nt.nodes.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (0.035, 0.065, 0.016, 1)
    tint.color_ramp.elements[1].color = (0.085, 0.13, 0.035, 1)
    nt.links.new(info.outputs["Random"], tint.inputs["Fac"])
    nt.links.new(coord.outputs["Object"], vor.inputs["Vector"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.8
    shade = nt.nodes.new("ShaderNodeMix")
    shade.data_type = "RGBA"
    shade.blend_type = "MULTIPLY"
    shade.inputs["Factor"].default_value = 0.9
    nt.links.new(tint.outputs["Color"], shade.inputs["A"])
    nt.links.new(ao.outputs["AO"], shade.inputs["B"])
    nt.links.new(shade.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.7
    return mat


def make_ficus(seed: int, leaves: bool = True) -> bpy.types.Collection:
    """Un árbol de jardín de Mérida (ficus o laurel): tronco corto que se abre en ramas y una copa ancha y baja,
    hecha de muchas masas de follaje separadas, con huecos por donde pasa la luz. Ninguna masa es una esfera lisa:
    cada una lleva su propio relieve y encima el mismo follaje de hojas que los setos. Sin `leaves` (los árboles
    lejanos de la aérea), las masas llevan el color de la copa y no hojas: miles de árboles con sus ~14 mil ramitos
    cada uno tumban a Blender."""
    rnd = random.Random(seed)
    coll = bpy.data.collections.new(f"ficus.{seed}" if leaves else f"copa.{seed}")
    bark = palm_material("corteza ficus", (0.16, 0.14, 0.12), bark=True)

    def branch(a: Vector, b: Vector, r0: float, r1: float) -> None:
        curve = bpy.data.curves.new("rama", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 1.0
        curve.bevel_resolution = 2
        spl = curve.splines.new("POLY")
        spl.points.add(1)
        spl.points[0].co = (*a, 1)
        spl.points[0].radius = r0
        spl.points[1].co = (*b, 1)
        spl.points[1].radius = r1
        ob = bpy.data.objects.new("rama", curve)
        ob.data.materials.append(bark)
        coll.objects.link(ob)

    trunk_h = rnd.uniform(1.8, 2.6)
    radius = rnd.uniform(3.0, 4.2)  # radio horizontal de la copa
    half = radius * rnd.uniform(0.42, 0.55)  # media altura de la copa
    cz = trunk_h + half * 1.1
    top = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), trunk_h))
    branch(Vector((0, 0, 0)), top, 0.26, 0.2)
    for i in range(rnd.randint(14, 20)):
        a = rnd.uniform(0, math.tau)
        e = rnd.uniform(-0.35, 1.0)  # seno de la elevación: más masas arriba y en el borde que abajo
        d = rnd.uniform(0.5, 1.0)
        ce = math.sqrt(1 - e * e)
        c = Vector((math.cos(a) * ce * radius * d, math.sin(a) * ce * radius * d, cz + e * half * d))
        r = radius * rnd.uniform(0.22, 0.4)
        me = bpy.data.meshes.new("copa")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        bm.to_mesh(me)
        bm.free()
        blob = bpy.data.objects.new("copa", me)
        blob.location = c
        blob.scale = (1, 1, rnd.uniform(0.65, 0.85))
        tex = bpy.data.textures.new(f"ficus.{seed}.{i}", "CLOUDS")
        tex.noise_scale = r * 0.55
        disp = blob.modifiers.new("forma", "DISPLACE")
        disp.texture = tex
        disp.strength = r * 0.55
        coll.objects.link(blob)
        if leaves:
            leafify(blob, 70.0, 0.085, 0.045)
        else:
            blob.data.materials.append(far_canopy_material())
            for poly in me.polygons:  # sin hojas encima, las caras planas se veían como un árbol de polígonos
                poly.use_smooth = True
        if i % 2 == 0:  # las ramas que se asoman entre las masas
            branch(top, top.lerp(c, 0.75), 0.13, 0.05)
    return coll


def far_sidewalk() -> None:
    """La banqueta del otro lado de la calle (el modelo llega hasta el arroyo): guarnición, banqueta y arriate."""
    pieces = [("guarnición", 104.6, 104.8, 0.18, "concreto"), ("banqueta enfrente", 104.8, 107.6, 0.16, "banqueta")]
    for name, x0, x1, h, mat_name in pieces:
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(x1 - x0, 130, h), verts=bm.verts)
        bmesh.ops.translate(bm, vec=((x0 + x1) / 2, 20, h / 2 - 0.02), verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.data.materials.append(bpy.data.materials.get(mat_name))
        bpy.context.scene.collection.objects.link(ob)
    hedge("arriate enfrente", Vector((108.2, -45, 0)), Vector((108.2, 85, 0)), 0.9, 1.2)


def near_tower(x: float, y: float, margin: float) -> bool:
    (x0, x1), (y0, y1) = TOWER["x"], TOWER["y"]
    return x0 - margin <= x <= x1 + margin and y0 - margin <= y <= y1 + margin


def plant(objs: list[bpy.types.Object], seed: int = 7, real: bool = False) -> None:
    """Planta árboles en los jardines vecinos (capa 3D-JARDIN), setos en los linderos, pasto cerca de la cámara y
    palmeras junto a la torre. Con el entorno real (`real`), los vecinos son los de verdad: solo van las palmeras."""
    rnd = random.Random(seed)
    random.seed(seed)
    garden = next((o for o in objs if o.name == "3D-JARDIN"), None)
    trees = [make_ficus(s) for s in range(5)]
    # Los árboles de isla de Poly Haven (ramosos y abiertos, de unos 4.7 m) al doble: contrastan con la copa densa.
    airy = append_variants("island_tree_01", "LOD1") + append_variants("island_tree_02", "LOD1")
    grass = append_variants("grass_medium_01", "LOD1")
    palms = [make_palm(rnd.uniform(8.5, 11.0), rnd.uniform(-0.6, 0.6), s) for s in range(4)]
    if real:
        for i, (x, y) in enumerate([(46.0, 29.5), (83.5, 29.8), (45.6, 10.4), (83.8, 10.6)]):
            instance(palms[i % len(palms)], Vector((x, y, 0.12 if x > 81.8 else 0)), 1.0)
        return
    if garden is None:
        return
    placed: list[Vector] = []

    def free(c: Vector, gap: float) -> bool:
        if any((c - q).length < gap for q in placed):
            return False
        placed.append(c)
        return True

    def sample(region, count: int):
        (x0, x1), (y0, y1) = region
        for _ in range(count):
            yield Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0.02))

    # Jardines vecinos: árboles maduros a 9 m o más de la torre (no tapan las fachadas), dos de cada tres ficus.
    for region in (((16, 78), (-18, 2)), ((16, 104), (37, 60))):
        for pt in sample(region, 50):
            if not free(pt, 10.0):
                continue
            if airy and rnd.random() < 0.35:
                instance(rnd.choice(airy), pt, rnd.uniform(1.8, 2.2))
            else:
                instance(rnd.choice(trees), pt, rnd.uniform(0.9, 1.2))
    # Setos recortados en los linderos y al pie de la torre: el jardín cuidado de Campestre.
    hedge("seto lindero sur", Vector((16, 11.2, 0)), Vector((81.4, 11.2, 0)), 1.6, 0.9)
    hedge("seto lindero norte", Vector((16, 29.4, 0)), Vector((81.4, 29.4, 0)), 1.6, 0.9)
    hedge("seto calle sur", Vector((83.2, 3.0, 0)), Vector((83.2, 10.6, 0)), 1.1, 0.8)
    hedge("seto calle norte", Vector((83.2, 29.8, 0)), Vector((83.2, 37.0, 0)), 1.1, 0.8)
    far_sidewalk()
    shot = SHOTS.get(_CURRENT_SHOT, SHOTS["hero"])
    lawn = shot.get("grass", {})  # cuánto pasto y de qué tamaño, si la toma lo pide
    scatter_grass(garden, grass, Vector(shot["loc"]), lawn.get("radius", 34.0), lawn.get("density", GRASS_DENSITY),
                  lawn.get("scale", GRASS_SCALE))
    # Palmeras junto a las esquinas de la torre, como en el proyecto.
    for i, (x, y) in enumerate([(46.0, 29.5), (83.5, 29.8), (45.6, 10.4), (83.8, 10.6)]):
        instance(palms[i % len(palms)], Vector((x, y, 0)), 1.0)


# ── El patio central ────────────────────────────────────────────────────────────────────────────────────────

# El jardín del patio, en el nivel 01 (+2.85): de x 62.2 a 66.6 y de y 17.2 a 21.5, al pie de la celosía (y 21.6) y
# abierto al cielo 18 m arriba. Las plantas son las de los renders del arquitecto: plataneras altas contra la celosía,
# hoja ancha (anturio y calatea) y helechos abajo, y el pasto abierto al frente.
PATIO_Z = 2.85
# (planta, x, y, escala o altura en m, giro en grados)
PATIO_PLANTS = [
    ("platanera", 63.2, 20.8, 3.4, 20),
    ("platanera", 65.9, 21.0, 2.6, 200),
    ("platanera", 62.75, 18.3, 1.7, 110),
    ("anturio", 64.5, 20.9, 1.7, 0),
    ("anturio", 66.0, 19.5, 1.5, 140),
    ("anturio", 62.9, 19.6, 1.4, 260),
    ("calatea", 64.0, 19.9, 2.2, 30),
    ("calatea", 66.1, 18.0, 1.9, 300),
    ("calatea", 65.2, 20.3, 1.8, 90),
    ("helecho", 62.7, 17.6, 1.2, 0),
    ("helecho", 66.2, 17.4, 1.3, 120),
    ("helecho", 63.6, 21.1, 1.4, 200),
    ("helecho", 65.4, 21.2, 1.3, 60),
]


def append_plants(name: str) -> list[bpy.types.Collection]:
    """Las plantas de Poly Haven que no traen niveles de detalle: cada variante (la letra al final del nombre) es una
    colección, con todas sus piezas (tallo y hojas) juntas y centrada en el origen."""
    path = ASSETS / "models" / name / f"{name}_2k.blend"
    if not path.exists():
        print(f"falta {name}")
        return []
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if "LOD" not in n]
    groups: dict[str, bpy.types.Collection] = {}
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        variant = o.name.rsplit("_", 1)[-1]
        coll = groups.get(variant) or groups.setdefault(variant, bpy.data.collections.new(f"{name}.{variant}"))
        coll.objects.link(o)
    for coll in groups.values():
        xs = [o.location.x for o in coll.objects]
        ys = [o.location.y for o in coll.objects]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        for o in coll.objects:
            o.location = (o.location.x - cx, o.location.y - cy, o.location.z)
    return [groups[k] for k in sorted(groups)]


def banana_material():
    """La hoja de la platanera: verde claro y algo encerado, con la nervadura central más clara, las venas paralelas en
    relieve y luz que la atraviesa (a contraluz se enciende)."""
    mat = bpy.data.materials.get("hoja de platanera")
    if mat:
        return mat
    mat, nt, bsdf = _nodes("hoja de platanera")
    n, links = nt.nodes, nt.links
    tone = n.new("ShaderNodeAttribute")
    tone.attribute_name = "tono"
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.055, 0.13, 0.022, 1)
    ramp.color_ramp.elements[1].color = (0.12, 0.22, 0.045, 1)
    links.new(tone.outputs["Fac"], ramp.inputs["Fac"])
    uv = n.new("ShaderNodeUVMap")
    sep = n.new("ShaderNodeSeparateXYZ")
    links.new(uv.outputs["UV"], sep.inputs["Vector"])
    off = n.new("ShaderNodeMath")
    off.operation = "SUBTRACT"
    off.inputs[1].default_value = 0.5
    off.use_clamp = False
    links.new(sep.outputs["X"], off.inputs[0])
    dist = n.new("ShaderNodeMath")
    dist.operation = "ABSOLUTE"
    links.new(off.outputs[0], dist.inputs[0])
    # La nervadura: una franja clara de un 3 % del ancho a cada lado del centro.
    rib = n.new("ShaderNodeMapRange")
    rib.inputs["From Min"].default_value = 0.0
    rib.inputs["From Max"].default_value = 0.03
    rib.inputs["To Min"].default_value = 1.0
    rib.inputs["To Max"].default_value = 0.0
    links.new(dist.outputs[0], rib.inputs["Value"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.34, 0.4, 0.14, 1)
    links.new(rib.outputs["Result"], mix.inputs["Factor"])
    links.new(ramp.outputs["Color"], mix.inputs["A"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    # Las venas: salen de la nervadura hacia el borde, un poco inclinadas hacia la punta.
    slant = n.new("ShaderNodeMath")
    slant.operation = "MULTIPLY_ADD"
    slant.inputs[1].default_value = 0.35
    links.new(dist.outputs[0], slant.inputs[0])
    links.new(sep.outputs["Y"], slant.inputs[2])
    vec = n.new("ShaderNodeCombineXYZ")
    links.new(slant.outputs[0], vec.inputs["X"])
    wave = n.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 70.0
    links.new(vec.outputs["Vector"], wave.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    links.new(wave.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.38
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    trans = n.new("ShaderNodeBsdfTranslucent")
    links.new(mix.outputs["Result"], trans.inputs["Color"])
    shade = n.new("ShaderNodeMixShader")
    shade.inputs["Fac"].default_value = 0.35
    links.new(bsdf.outputs["BSDF"], shade.inputs[1])
    links.new(trans.outputs["BSDF"], shade.inputs[2])
    links.new(shade.outputs["Shader"], n["Material Output"].inputs["Surface"])
    mat.use_backface_culling = False
    return mat


def make_banana(seed: int, height: float) -> bpy.types.Collection:
    """Una platanera de jardín, como las de los renders del arquitecto (Poly Haven no tiene): una mata de la que salen
    en abanico tallos largos, cada uno con una hoja ancha de bordes paralelos, doblada sobre su nervadura y arqueada por
    su peso; las de afuera, más abiertas y caídas, las nuevas casi derechas."""
    rnd = random.Random(seed)
    coll = bpy.data.collections.new(f"platanera.{seed}")
    me = bpy.data.meshes.new("hojas de platanera")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    tone_layer = bm.verts.layers.float.new("tono")
    stems = bpy.data.curves.new("tallos de platanera", "CURVE")
    stems.dimensions = "3D"
    stems.bevel_depth = 1.0
    stems.bevel_resolution = 2
    n = rnd.randint(8, 11)
    for i in range(n):
        az = i * 2.39996 + rnd.uniform(-0.25, 0.25)
        d = Vector((math.cos(az), math.sin(az), 0))
        side = Vector((-d.y, d.x, 0))
        age = rnd.random()  # 0 = la hoja nueva, derecha; 1 = la vieja, abierta y caída
        tilt = 0.08 + 0.5 * age + rnd.uniform(0, 0.1)
        stem_len = height * rnd.uniform(0.4, 0.52) * (1 - 0.25 * age)
        blade = height * rnd.uniform(0.42, 0.55)
        width = blade * rnd.uniform(0.27, 0.33)
        curl = rnd.uniform(0.3, 0.7) + 1.2 * age
        roll = rnd.uniform(-0.6, 0.6)
        base = Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0))
        start = base + Vector((d.x * math.sin(tilt), d.y * math.sin(tilt), math.cos(tilt))) * stem_len
        spl = stems.splines.new("POLY")
        spl.points.add(1)
        spl.points[0].co = (*base, 1)
        spl.points[0].radius = 0.045 * height / 3
        spl.points[1].co = (*start, 1)
        spl.points[1].radius = 0.016 * height / 3
        tone = rnd.random()
        steps = 20
        p = start.copy()
        rows = []
        for s in range(steps + 1):
            t = s / steps
            ang = tilt + curl * t * t
            dirv = Vector((d.x * math.sin(ang), d.y * math.sin(ang), math.cos(ang)))
            if s:
                p = p + dirv * (blade / steps)
            w = width * 0.5 * max(0.0, 1 - abs(2 * t - 1) ** 4) ** 0.5
            r = roll * t
            sd = side * math.cos(r) + dirv.cross(side) * math.sin(r)
            up = dirv.cross(sd)  # la cara de arriba de la hoja
            fold = 0.28 * w
            row = []
            for u, sign in ((0.0, -1), (0.5, 0), (1.0, 1)):
                v = bm.verts.new(p + sd * (sign * w) - up * (fold if sign else 0.0))
                v[tone_layer] = tone
                row.append((v, (u, t)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for k in (0, 1):
                quad = [a[k], a[k + 1], b[k + 1], b[k]]
                face = bm.faces.new([q[0] for q in quad])
                for loop, (_, uv) in zip(face.loops, quad):
                    loop[uv_layer].uv = uv
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    leaves = bpy.data.objects.new("hojas de platanera", me)
    leaves.data.materials.append(banana_material())
    coll.objects.link(leaves)
    stem_ob = bpy.data.objects.new("tallos de platanera", stems)
    stem_ob.data.materials.append(flat_cached("tallo de platanera", (0.075, 0.12, 0.035), 0.5))
    coll.objects.link(stem_ob)
    return coll


def plant_patio(objs: list[bpy.types.Object]) -> None:
    """Siembra el jardín del patio central (PATIO_PLANTS). Su pasto se ve de cerca: entre las matas se asoma el suelo, y
    con el verde oscuro de los jardines de lejos se leía como grava; el del patio es más claro."""
    garden = next((o for o in objs if o.name == "3D-JARDIN"), None)
    if garden is not None:
        garden.data.materials.append(lawn("pasto del patio", (0.1, 0.16, 0.04), (0.17, 0.25, 0.07)))
        for poly in garden.data.polygons:
            if poly.center.z > PATIO_Z - 0.5:
                poly.material_index = len(garden.data.materials) - 1
    kinds = {
        "anturio": [c for c in append_plants("anthurium_botany_01") if c.name.endswith((".a", ".b", ".c"))],
        "calatea": [c for c in append_plants("calathea_orbifolia_01") if c.name.endswith((".a", ".b", ".c"))],
        "helecho": append_plants("fern_02"),
    }
    rnd = random.Random(5)
    for i, (kind, x, y, size, rot) in enumerate(PATIO_PLANTS):
        loc = Vector((x, y, PATIO_Z))
        if kind == "platanera":
            instance(make_banana(40 + i, size), loc, 1.0, math.radians(rot))
        elif kinds.get(kind):
            instance(rnd.choice(kinds[kind]), loc, size, math.radians(rot))


# ── El roof ─────────────────────────────────────────────────────────────────────────────────────────────────

# La terraza de amenidades (nivel 6, piso a +17.4): la mitad de +y del ala izquierda, de x 47.3 a 62 y de y 17.5 a
# 25.1. La alberca, elevada (el agua a +18.59), hacia el fondo (-x); la barra (la cara de los clientes hacia -x, en x 57.58)
# y la contrabarra (x 60 a 60.6) contra el muro de acento; el gimnasio y el coworking, cerrados, hacia -y. (El +x del
# modelo, la calle, mira al norte-noreste: ver `render/context.py`.)
ROOF_Z = 17.4
POOL = {"x": (49.19, 51.17), "y": (18.53, 23.58), "floor": 17.45, "water": 18.59}
# Del lado del fondo de la alberca (-x), entre su muro y el borde del edificio, va la jardinera de los renders del arquitecto: en el
# modelo es un hueco de 65 cm (x 47.93 a 48.58, hasta la escalera de la esquina en y 23.14) con su pretil a +17.1. Ahí
# van la tierra, las plantas y el barandal de vidrio que dibujan los renders, sobre el pretil.
PLANTER = {"x": (47.93, 48.58), "y": (17.32, 23.14), "soil": 16.95}
RAIL = {"x": 47.86, "y": (17.1, 25.09), "z": (17.1, 19.7)}
# (planta, x, y, escala o altura en m, giro en grados): palmas areca y plataneras que asoman sobre la alberca, como en los
# renders, y hoja ancha y helechos abajo (desde la terraza no se ven; desde el aire, sí).
ROOF_PLANTS = [
    ("areca", 48.2, 17.75, 3.0, 0),
    ("platanera", 48.3, 18.9, 3.2, 40),
    ("anturio", 48.4, 19.75, 1.7, 100),
    ("areca", 48.2, 20.4, 2.6, 0),
    ("calatea", 48.35, 21.05, 2.0, 200),
    ("platanera", 48.25, 21.7, 3.5, 250),
    ("helecho", 48.4, 22.3, 1.4, 30),
    ("areca", 48.2, 22.8, 3.2, 0),
]

# La luz de la hora azul sale de lámparas que se ven: con la barra encendida por dentro, la terraza salía pareja y crema,
# como un cuarto sin techo (13 dic). Así queda oscura, con charcos de luz cálida donde hay una lámpara.
WARM_LAMP = (1.0, 0.62, 0.34)  # unos 2700 K, la luz de exterior de un hotel
POOL_LIGHT = 120.0  # cada una de las tres luces de nicho de la alberca, en W
SCONCE_LIGHT = 40.0  # cada mitad (arriba y abajo) de un arbotante
BAR_LIGHT = 40.0  # la línea de luz al pie de la barra
STEP_LIGHT = 5.0  # bajo la nariz de cada escalón de la alberca
TABLE_LIGHT = 10.0  # la lámpara de cada mesa
PLANT_LIGHT = 100.0  # cada luz que sube a las plantas de la jardinera
# Arbotantes de luz arriba y abajo: (x, y, z de su centro, hacia dónde mira en grados). Tres en el muro de acento,
# detrás de la contrabarra, y dos en el muro del gimnasio, a los lados de sus puertas.
SCONCES = [(60.58, 19.4, 19.3, 180), (60.58, 21.0, 19.3, 180), (60.58, 22.6, 19.3, 180),
           (52.8, 17.32, 19.9, 90), (57.0, 17.32, 19.3, 90)]
# Los escalones de madera de la alberca suben hacia el sur: (y de la nariz de cada huella, su altura).
STEPS = [(19.72, 17.62), (19.42, 17.82), (19.12, 18.02), (18.82, 18.22), (18.52, 18.42), (18.22, 18.62)]
STEPS_X = (51.48, 52.63)


def _lamp(kind: str, loc, energy: float, size: float = 0.02, rot=(0.0, 0.0, 0.0), color=WARM_LAMP, **extra):
    """Una lámpara de la terraza que se ve por su luz, no por sí misma (el foco lo da la pieza que la lleva)."""
    data = bpy.data.lights.new("roof", kind)
    data.energy = energy
    data.color = color
    if kind == "AREA":
        data.shape = "RECTANGLE"
        data.size, data.size_y = size
    else:
        data.shadow_soft_size = size
    for k, v in extra.items():
        setattr(data, k, v)
    ob = bpy.data.objects.new("roof", data)
    ob.location = loc
    ob.rotation_euler = rot
    ob.visible_camera = False
    bpy.context.scene.collection.objects.link(ob)


def glow_material(name: str, strength: float, color=WARM_LAMP):
    """Lo que se ve encendido de una lámpara (su difusor): emisión pareja."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat, nt, bsdf = _nodes(name)
    bsdf.inputs["Base Color"].default_value = (0.9, 0.88, 0.85, 1)
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def _mesh(name: str, build, mats) -> bpy.types.Object:
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    for m in mats:
        ob.data.materials.append(m)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build_planter() -> None:
    """La tierra de la jardinera y el barandal de vidrio del borde, en paños de 1.6 m, como en los renders del
    arquitecto."""
    (x0, x1), (y0, y1), soil = PLANTER["x"], PLANTER["y"], PLANTER["soil"]
    _mesh("tierra de la jardinera",
          lambda bm: _box(bm, ((x0 + x1) / 2, (y0 + y1) / 2, soil - 0.05), (x1 - x0, y1 - y0, 0.1)),
          [flat_cached("tierra", (0.035, 0.028, 0.022), 0.95)])
    (r0, r1), (z0, z1) = RAIL["y"], RAIL["z"]
    panels = max(1, round((r1 - r0) / 1.6))
    step = (r1 - r0) / panels

    def rail(bm):
        for i in range(panels):
            _box(bm, (RAIL["x"], r0 + step * (i + 0.5), (z0 + z1) / 2), (0.015, step - 0.012, z1 - z0))

    _mesh("barandal de vidrio", rail, [bpy.data.materials["cristal"]])


def light_roof(time_of_day: str) -> None:
    """En hora azul se encienden la alberca (tres luces de nicho en su muro largo de +x, bajo el agua), los
    arbotantes de los muros, una línea al pie de la barra, la nariz de cada escalón de la alberca y las luces que suben
    a las plantas. Las lámparas de las mesas van con los muebles."""
    if time_of_day != "blue":
        return
    (x0, x1), (y0, y1) = POOL["x"], POOL["y"]
    for k in range(3):
        _lamp("POINT", (x1 - 0.1, y0 + (y1 - y0) * (k + 0.5) / 3, POOL["water"] - 0.45), POOL_LIGHT, 0.07,
              color=(0.72, 0.9, 1.0))
    bronze = flat_cached("bronce", (0.045, 0.036, 0.03), 0.4)
    lens = glow_material("lente encendida", 40.0)
    # Los arbotantes: un cilindro de bronce de 22 cm, separado del muro, con su luz arriba y abajo.
    for x, y, z, facing in SCONCES:
        d = Vector((math.cos(math.radians(facing)), math.sin(math.radians(facing)), 0))
        c = Vector((x, y, z)) + d * 0.07

        def sconce(bm, c=c, d=d):
            _tube(bm, [c - Vector((0, 0, 0.11)), c + Vector((0, 0, 0.11))], 0.04, 0, sides=16)
            _tube(bm, [c - d * 0.045, c - d * 0.07], 0.012, 0, sides=10)  # el brazo al muro
            for s in (-1, 1):
                _tube(bm, [c + Vector((0, 0, s * 0.108)), c + Vector((0, 0, s * 0.112))], 0.033, 1, sides=16)

        _mesh("arbotante", sconce, [bronze, lens])
        for s in (-1, 1):
            _lamp("SPOT", c + Vector((0, 0, s * 0.12)), SCONCE_LIGHT, 0.015, rot=(0.0 if s < 0 else math.pi, 0, 0),
                  spot_size=math.radians(50), spot_blend=0.6)
    # La barra: una línea de luz en su zoclo que baña el piso delante y las patas de los bancos.
    strip = glow_material("línea de luz", 12.0)
    bx, (by0, by1) = 57.58, (18.6, 23.25)
    _mesh("línea de la barra", lambda bm: _box(bm, (bx - 0.006, (by0 + by1) / 2, ROOF_Z + 0.02), (0.012, by1 - by0, 0.012)),
          [strip])
    _lamp("AREA", (bx - 0.04, (by0 + by1) / 2, ROOF_Z + 0.06), BAR_LIGHT, (0.05, by1 - by0), rot=(0, 0.5, 0))
    # Los escalones: una línea bajo la nariz de cada huella que alumbra la huella de abajo.
    (sx0, sx1) = STEPS_X
    for y, z in STEPS:
        _mesh("línea del escalón", lambda bm, y=y, z=z: _box(bm, ((sx0 + sx1) / 2, y + 0.005, z - 0.045),
                                                             (sx1 - sx0 - 0.1, 0.01, 0.012)), [strip])
        _lamp("AREA", ((sx0 + sx1) / 2, y + 0.03, z - 0.05), STEP_LIGHT, (sx1 - sx0 - 0.1, 0.02), rot=(0.5, 0, 0))
    # Las plantas: tres luces en la tierra que suben por las hojas.
    # Van en el borde de la jardinera del lado de la terraza y apuntan arriba y un poco hacia afuera: alumbran la cara de
    # las hojas que se ve desde la terraza.
    for y in (18.3, 20.4, 22.4):
        _lamp("SPOT", (48.55, y, PLANTER["soil"] + 0.05), PLANT_LIGHT, 0.03, rot=(0, math.pi - 0.35, 0),
              spot_size=math.radians(70), spot_blend=0.7)
    print("roof: alberca, arbotantes, barra, escalones y plantas encendidos")


def make_areca(seed: int, height: float) -> bpy.types.Collection:
    """Una palma areca de jardín, como las de los renders del arquitecto (Poly Haven no tiene palmas): una mata de cañas
    delgadas que se abren un poco, cada una con tres o cuatro hojas largas que suben y se arquean, de foliolos angostos
    que cuelgan."""
    rnd = random.Random(seed)
    coll = bpy.data.collections.new(f"areca.{seed}")
    canes = bpy.data.curves.new("cañas de areca", "CURVE")
    canes.dimensions = "3D"
    canes.bevel_depth = 1.0
    canes.bevel_resolution = 2
    me = bpy.data.meshes.new("hojas de areca")
    bm = bmesh.new()
    k = height / 3.0
    for i in range(rnd.randint(6, 9)):
        az = i * 2.39996 + rnd.uniform(-0.3, 0.3)
        d = Vector((math.cos(az), math.sin(az), 0))
        tilt = rnd.uniform(0.05, 0.25)
        cane = height * rnd.uniform(0.35, 0.62)
        base = Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0))
        top = base + Vector((d.x * math.sin(tilt), d.y * math.sin(tilt), math.cos(tilt))) * cane
        spl = canes.splines.new("POLY")
        spl.points.add(1)
        spl.points[0].co, spl.points[0].radius = (*base, 1), 0.024 * k
        spl.points[1].co, spl.points[1].radius = (*top, 1), 0.014 * k
        for _ in range(rnd.randint(3, 4)):
            faz = az + rnd.uniform(-1.1, 1.1)
            fd = Vector((math.cos(faz), math.sin(faz), 0))
            side = Vector((-fd.y, fd.x, 0))
            rise = rnd.uniform(0.7, 1.2)
            length = max(0.8, (height - cane) * rnd.uniform(0.9, 1.2) + 0.3)
            pts = []
            steps = 34
            for s in range(steps + 1):
                t = s / steps
                p = top + fd * (length * 0.85 * t) + Vector((0, 0, length * (rise * t - 1.05 * t * t)))
                pts.append(p)
                if t < 0.14:  # el pecíolo, sin foliolos
                    continue
                ll = 0.38 * k * math.sin(math.pi * min(1.0, 0.1 + t))
                w = 0.011 * k
                for sgn in (1, -1):
                    mid = p + side * sgn * ll * 0.45 + fd * ll * 0.2 - Vector((0, 0, ll * 0.12))
                    tip = p + side * sgn * ll * 0.8 + fd * ll * 0.32 - Vector((0, 0, ll * 0.5))
                    a = [bm.verts.new(p - fd * w), bm.verts.new(p + fd * w)]
                    b = [bm.verts.new(mid + fd * w * 0.8), bm.verts.new(mid - fd * w * 0.8)]
                    c = bm.verts.new(tip)
                    bm.faces.new((a[0], a[1], b[0], b[1]))
                    bm.faces.new((b[1], b[0], c))
            spl = canes.splines.new("POLY")
            spl.points.add(len(pts) - 1)
            for j, p in enumerate(pts):
                spl.points[j].co = (*p, 1)
                spl.points[j].radius = 0.008 * k * (1 - 0.7 * j / len(pts))
    bm.to_mesh(me)
    bm.free()
    leaves = bpy.data.objects.new("hojas de areca", me)
    leaves.data.materials.append(bpy.data.materials.get("hoja de areca") or palm_material("hoja de areca", (0.15, 0.23, 0.06)))
    coll.objects.link(leaves)
    cane_ob = bpy.data.objects.new("cañas de areca", canes)
    cane_ob.data.materials.append(flat_cached("caña de areca", (0.2, 0.24, 0.08), 0.5))
    coll.objects.link(cane_ob)
    return coll


def plant_roof() -> None:
    """Siembra la jardinera del roof (ROOF_PLANTS)."""
    kinds = {
        "anturio": [c for c in append_plants("anthurium_botany_01") if c.name.endswith((".a", ".b", ".c"))],
        "calatea": [c for c in append_plants("calathea_orbifolia_01") if c.name.endswith((".a", ".b", ".c"))],
        "helecho": append_plants("fern_02"),
    }
    rnd = random.Random(9)
    for i, (kind, x, y, size, rot) in enumerate(ROOF_PLANTS):
        loc = Vector((x, y, PLANTER["soil"]))
        if kind == "platanera":
            instance(make_banana(60 + i, size), loc, 1.0, math.radians(rot))
        elif kind == "areca":
            instance(make_areca(70 + i, size), loc, 1.0, math.radians(rot))
        elif kinds.get(kind):
            instance(rnd.choice(kinds[kind]), loc, size, math.radians(rot))


# Los muebles de la terraza, como en los renders del arquitecto (Poly Haven no tiene un juego de exterior así): mesas
# cuadradas de madera con patas delgadas de aluminio, sillones con un arco de madera por respaldo y brazos y la cuerda
# tejida, y bancos altos de madera en la barra. (x, y, giro en grados) de cada mesa; los sillones van alrededor.
ROOF_TABLES = [(54.2, 19.5, 0), (54.6, 22.3, 12), (55.9, 24.3, -8)]
ROOF_STOOLS = [(57.05, 20.15), (57.05, 21.0), (57.05, 21.85), (57.05, 22.7)]


def _box(bm: bmesh.types.BMesh, center, size, mat_index: int = 0) -> None:
    geom = bmesh.ops.create_cube(bm, size=1.0)
    verts = geom["verts"]
    bmesh.ops.scale(bm, vec=size, verts=verts)
    bmesh.ops.translate(bm, vec=center, verts=verts)
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def _tube(bm: bmesh.types.BMesh, pts, r: float, mat_index: int = 0, sides: int = 14) -> None:
    """Un tubo redondo de radio r a lo largo de una polilínea, con sus tapas: patas, travesaños y arcos."""
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * r)
                      for a in (j * math.tau / sides for j in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            bm.faces.new((a[j], a[(j + 1) % sides], b[(j + 1) % sides], b[j])).material_index = mat_index
    bm.faces.new(list(reversed(rings[0]))).material_index = mat_index
    bm.faces.new(rings[-1]).material_index = mat_index


def _panel(bm: bmesh.types.BMesh, point, uv_of, nu: int, nv: int, mat_index: int) -> None:
    """Un paño (asiento o respaldo) en rejilla de nu × nv: point(s, t) da cada punto (s y t de 0 a 1) y uv_of(punto,
    s, t) sus UV en metros, para la trama de la cuerda."""
    uv = bm.loops.layers.uv.verify()
    grid = [[bm.verts.new(point(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            idx = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = bm.faces.new([grid[a][b] for a, b in idx])
            f.material_index = mat_index
            for loop, (a, b) in zip(f.loops, idx):
                loop[uv].uv = uv_of(grid[a][b].co, a / nu, b / nv)


def teak_material():
    """La madera de los muebles: el mismo nogal, oscuro, apagado y menos rojo (con la luz cálida el claro salía
    naranja)."""
    mat = bpy.data.materials.get("madera muebles")
    return mat or textured("madera muebles", "european_walnut_veneer_04", 0.9, tint=(0.86, 0.8, 0.76), value=0.3,
                           rough_mul=0.8)


def weave_material():
    """La cuerda tejida de los sillones, como en los renders del arquitecto: cordones de 9 mm que pasan uno arriba y otro
    abajo, con su relieve y huecos chicos entre ellos por donde se ve a través."""
    mat = bpy.data.materials.get("cuerda tejida")
    if mat:
        return mat
    mat, nt, bsdf = _nodes("cuerda tejida")
    n, links = nt.nodes, nt.links

    def math_node(op, a, b=None, c=None):
        node = n.new("ShaderNodeMath")
        node.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                node.inputs[i].default_value = v
            else:
                links.new(v, node.inputs[i])
        return node.outputs[0]

    uv = n.new("ShaderNodeUVMap")
    sep = n.new("ShaderNodeSeparateXYZ")
    links.new(uv.outputs["UV"], sep.inputs["Vector"])
    freq = 1 / 0.009
    cells, profiles = [], []
    for axis in ("X", "Y"):
        m = math_node("MULTIPLY", sep.outputs[axis], freq)
        cells.append(math_node("FLOOR", m))
        edge = math_node("ABSOLUTE", math_node("SUBTRACT", math_node("FRACT", m), 0.5))  # 0 al centro, 0.5 al borde
        profiles.append(math_node("SUBTRACT", 1.0, math_node("MULTIPLY", edge, 2.0)))  # 1 al centro, 0 al borde
    over = math_node("MODULO", math_node("ADD", cells[0], cells[1]), 2.0)
    height = math_node("MULTIPLY_ADD", math_node("SUBTRACT", profiles[0], profiles[1]), over, profiles[1])
    shade = n.new("ShaderNodeMapRange")
    shade.inputs["To Min"].default_value = 0.4
    links.new(height, shade.inputs["Value"])
    tint = n.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs["A"].default_value = (0.58, 0.46, 0.3, 1)
    links.new(shade.outputs["Result"], tint.inputs["B"])
    links.new(tint.outputs["Result"], bsdf.inputs["Base Color"])
    holes = n.new("ShaderNodeMapRange")
    holes.inputs["From Min"].default_value = 0.08
    holes.inputs["From Max"].default_value = 0.22
    links.new(math_node("MAXIMUM", profiles[0], profiles[1]), holes.inputs["Value"])
    links.new(holes.outputs["Result"], bsdf.inputs["Alpha"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    bump.inputs["Distance"].default_value = 0.003
    links.new(height, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.85
    mat.use_backface_culling = False
    return mat


def _piece(name: str, build, mats, bevel: bool = True) -> bpy.types.Collection:
    coll = bpy.data.collections.get(name)
    if coll:
        return coll
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    for m in mats:
        ob.data.materials.append(m)
    if bevel:
        # Cantos redondeados: un mueble de aristas vivas se ve de maqueta; el bisel atrapa la luz en el borde.
        mod = ob.modifiers.new("canto", "BEVEL")
        mod.width = 0.004
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
    for poly in me.polygons:
        poly.use_smooth = True
    coll = bpy.data.collections.new(name)
    coll.objects.link(ob)
    return coll


def make_table() -> bpy.types.Collection:
    """Mesa de 0.8 × 0.8 m: cubierta de cinco tablones de madera de 3 cm con su junta, sobre un marco y cuatro patas de
    aluminio gris de 2.5 cm."""
    def build(bm):
        for i in range(5):
            _box(bm, (-0.32 + i * 0.16, 0, 0.735), (0.156, 0.8, 0.03), 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                _box(bm, (sx * 0.365, sy * 0.365, 0.36), (0.025, 0.025, 0.72), 1)
            _box(bm, (sx * 0.365, 0, 0.7), (0.02, 0.71, 0.04), 1)
            _box(bm, (0, sx * 0.365, 0.7), (0.71, 0.02, 0.04), 1)
    return _piece("mesa", build, [teak_material(), bpy.data.materials["acero"]])


def make_armchair() -> bpy.types.Collection:
    """Sillón de comedor de exterior como los de los renders del arquitecto: un arco de madera que es respaldo y brazos,
    cuatro patas redondas un poco abiertas, y el asiento y el respaldo de cuerda tejida. Mira hacia +x."""
    seat_z, rail_z, front = 0.43, 0.69, 0.2

    def horseshoe(s: float, r: float, z: float) -> Vector:
        """El contorno en U, de la punta del brazo izquierdo (s = 0) a la del derecho (s = 1), pasando por atrás."""
        arm = front / (front + math.pi * r / 2)  # la parte recta de cada lado, en fracción de la mitad
        h = 2 * s if s < 0.5 else 2 * (1 - s)
        sign = 1 if s < 0.5 else -1
        if h < arm:
            return Vector((front * (1 - h / arm), sign * r, z))
        a = (h - arm) / (1 - arm) * math.pi / 2
        return Vector((-r * math.sin(a), sign * r * math.cos(a), z))

    def build(bm):
        _tube(bm, [horseshoe(i / 40, 0.28, rail_z) for i in range(41)], 0.018, 0)
        seat = [horseshoe(i / 40, 0.235, seat_z) for i in range(41)]
        _tube(bm, seat + [seat[0]], 0.016, 0)
        for s in (0.0, 1.0, 0.36, 0.64):  # dos patas al frente, en la punta de los brazos, y dos atrás
            top = horseshoe(s, 0.28, rail_z)
            foot = Vector((top.x * 1.08, top.y * 1.08, 0.0))
            _tube(bm, [foot, top], 0.016, 0)
        # El asiento tejido, dentro de su marco; la trama va en el plano (x, y).
        def seat_point(s: float, t: float) -> Vector:
            x = -0.235 + (front + 0.235) * s
            w = 0.235 if x >= 0 else math.sqrt(max(0.0, 0.235 ** 2 - x * x))
            return Vector((x, (2 * t - 1) * w, seat_z))

        _panel(bm, seat_point, lambda co, s, t: (co.x, co.y), 20, 8, 1)
        # El respaldo y los lados: la cuerda va del marco del asiento al arco.
        _panel(bm, lambda s, t: horseshoe(s, 0.235, seat_z).lerp(horseshoe(s, 0.28, rail_z), t),
               lambda co, s, t: (s * 1.3, t * 0.27), 48, 4, 1)
    return _piece("sillón", build, [teak_material(), weave_material()], bevel=False)


def make_stool() -> bpy.types.Collection:
    """Banco alto de barra como los de los renders del arquitecto: de madera clara, con cuatro patas abiertas, su
    reposapiés y un asiento que se curva hacia atrás en un respaldo bajo. Mira hacia +x."""
    def build(bm):
        prof = [(0.19, 0.745), (0.12, 0.735), (0.0, 0.73), (-0.1, 0.74), (-0.16, 0.775), (-0.195, 0.85), (-0.21, 0.93)]
        w, th = 0.18, 0.024
        tops, bots = [], []
        for i, (x, z) in enumerate(prof):
            a = Vector(prof[max(i - 1, 0)])
            b = Vector(prof[min(i + 1, len(prof) - 1)])
            tan = (b - a).normalized()
            nrm = Vector((tan.y, -tan.x))  # la normal de arriba del perfil (x, z)
            tops.append([bm.verts.new((x, s * w, z)) for s in (-1, 1)])
            bots.append([bm.verts.new((x - nrm.x * th, s * w, z - nrm.y * th)) for s in (-1, 1)])
        for i in range(len(prof) - 1):
            bm.faces.new((tops[i][0], tops[i][1], tops[i + 1][1], tops[i + 1][0]))
            bm.faces.new((bots[i][0], bots[i + 1][0], bots[i + 1][1], bots[i][1]))
            for s in (0, 1):
                bm.faces.new((tops[i][s], tops[i + 1][s], bots[i + 1][s], bots[i][s]))
        for i in (0, len(prof) - 1):
            bm.faces.new((tops[i][0], bots[i][0], bots[i][1], tops[i][1]))
        legs = []
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            top = Vector((sx * 0.12, sy * 0.13, 0.725))
            foot = Vector((sx * 0.19, sy * 0.2, 0.0))
            _tube(bm, [foot, top], 0.016, 0)
            legs.append(foot.lerp(top, 0.28 / 0.725))
        for a, b in zip(legs, legs[1:] + legs[:1]):
            _tube(bm, [a, b], 0.011, 0)
    wood = bpy.data.materials.get("madera de bancos") or textured(
        "madera de bancos", "european_walnut_veneer_04", 0.9, tint=(1.0, 0.86, 0.68), value=0.62, rough_mul=0.8)
    return _piece("banco", build, [wood])


def make_table_lamp(lit: bool) -> bpy.types.Collection:
    """La lámpara de mesa inalámbrica, como las de terraza de hotel: base, tallo delgado y una pantalla de hongo de 17 cm
    que de noche se enciende por dentro."""
    def build(bm):
        _tube(bm, [(0, 0, 0), (0, 0, 0.012)], 0.055, 0, sides=24)
        _tube(bm, [(0, 0, 0.012), (0, 0, 0.295)], 0.007, 0, sides=10)
        rows = [(0.012, 0.3), (0.05, 0.295), (0.075, 0.282), (0.086, 0.262), (0.085, 0.248)]
        rings = [[bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in (j * math.tau / 24 for j in range(24))]
                 for r, z in rows]
        for a, b in zip(rings, rings[1:]):
            for j in range(24):
                bm.faces.new((a[j], a[(j + 1) % 24], b[(j + 1) % 24], b[j])).material_index = 0
        bm.faces.new(list(reversed(rings[0]))).material_index = 0
        bm.faces.new(rings[-1]).material_index = 1  # el difusor, abajo de la pantalla
    glow = glow_material("difusor encendido", 25.0, (1.0, 0.58, 0.3)) if lit else flat_cached("difusor", (0.85, 0.83, 0.8), 0.4)
    return _piece("lámpara de mesa" + (" encendida" if lit else ""), build,
                  [flat_cached("pintura de lámpara", (0.6, 0.58, 0.55), 0.45), glow])


def furnish_roof(time_of_day: str) -> None:
    """Pone las mesas con sus cuatro sillones y su lámpara, y los bancos de la barra (ROOF_TABLES y ROOF_STOOLS). En
    hora azul, las lámparas de las mesas se encienden."""
    lit = time_of_day == "blue"
    table, chair, stool, lamp = make_table(), make_armchair(), make_stool(), make_table_lamp(lit)
    rnd = random.Random(3)
    for x, y, rot in ROOF_TABLES:
        r = math.radians(rot)
        instance(table, Vector((x, y, ROOF_Z)), 1.0, r)
        instance(lamp, Vector((x + 0.08, y - 0.06, ROOF_Z + 0.75)), 1.0, 0.0)
        if lit:
            _lamp("POINT", (x + 0.08, y - 0.06, ROOF_Z + 0.75 + 0.22), TABLE_LIGHT, 0.04, color=(1.0, 0.58, 0.3))
        for k in range(4):
            a = r + k * math.pi / 2
            d = 0.66 + rnd.uniform(-0.03, 0.08)
            pos = Vector((x + math.cos(a) * d, y + math.sin(a) * d, ROOF_Z))
            instance(chair, pos, 1.0, a + math.pi + rnd.uniform(-0.12, 0.12))
    for x, y in ROOF_STOOLS:
        instance(stool, Vector((x, y, ROOF_Z)), 1.0, rnd.uniform(-0.1, 0.1))


# ── Personas ────────────────────────────────────────────────────────────────────────────────────────────────

PEOPLE_BLEND = HERE / "build" / "people.blend"
# Quién va en cada toma: (persona de people.blend, x, y, hacia dónde mira en grados, 0 = +x[, color de su ropa o SWIM,
# altura de sus pies]). Sin altura, va en la banqueta (+0.15).
# La banqueta del lado del edificio va de x 81.5 a 83.9, a 0.15 m; pocas personas y de paso, como en una foto de
# arquitectura. El color, si va, cambia el de people.blend: en tonos claros se leen sobre el pasto sin llamar la
# atención.
LINEN, STONE = (0.8, 0.77, 0.71), (0.34, 0.33, 0.31)  # lino y gris piedra, de la paleta de people.py
SWIM = "traje de baño"  # sin ropa, con un traje de baño (swimsuit)
PEOPLE = {
    "hero": [
        # una pareja que viene por la banqueta, en el sol y de ropa clara (13 dic: de marino y negro no se leían; la
        # arena, con el grado de la hora dorada, salía amarilla)
        ("persona.06.camina", 82.05, -5.6, -90, LINEN),
        ("persona.01.camina", 82.85, -5.2, -90, STONE),
        ("persona.07.camina", 82.2, 5.8, 90, LINEN),  # alguien que va hacia la entrada (su arena salía mostaza)
        ("persona.02.de pie", 82.7, 14.2, 0),  # alguien en la puerta, mirando a la calle
    ],
}
PEOPLE["hero-banqueta"] = PEOPLE["hero"]
# En el roof, una pareja en el extremo sur de la barra (de lejos: de cerca, MakeHuman se ve de juguete), él de pie en
# la barra y ella que llega, y alguien en la alberca, de espaldas, mirando la vista, como en los renders del arquitecto.
# (La persona 05 viste overol: no va en una barra.)
PEOPLE["roof"] = [
    ("persona.02.de pie", 57.2, 19.3, 0, STONE, ROOF_Z),
    ("persona.06.camina", 56.55, 18.8, 30, LINEN, ROOF_Z),
    ("persona.01.camina", 50.45, 21.9, 180, SWIM, POOL["floor"]),
]


def place_people(shot: str) -> None:
    """Trae las personas de MakeHuman (render/people.py) y las pone en la banqueta. Sin people.blend, la toma sale
    sin gente."""
    cast = PEOPLE.get(shot, [])
    if not cast:
        return
    if not PEOPLE_BLEND.exists():
        print("sin personas: falta render/build/people.blend (corre render/people.py)")
        return
    names = {name for name, *_ in cast}
    with bpy.data.libraries.load(str(PEOPLE_BLEND), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c in names]
    by_name = {c.name: c for c in dst.collections}
    for name, x, y, heading, *rest in cast:
        if name in by_name:
            wear = rest[0] if rest else None
            if wear == SWIM:
                swimsuit(by_name[name])
            elif wear:
                dress(by_name[name], wear)
            z = rest[1] if len(rest) > 1 else 0.15
            # MakeHuman mira hacia -y (-90°): se gira lo que falta para que mire a `heading`.
            instance(by_name[name], Vector((x, y, z)), 1.0, math.radians(heading + 90))
    print(f"personas: {len(cast)} en la toma {shot}")


def dress(coll: bpy.types.Collection, color) -> None:
    """Le da a la ropa de una persona (no a los zapatos) un color parejo; las arrugas (la normal) se quedan."""
    for o in coll.all_objects:
        if o.type != "MESH" or not any(k in o.name.lower() for k in ("suit", "casual", "elegant")):
            continue
        for slot in o.material_slots:
            if not slot.material or not slot.material.use_nodes:
                continue
            mat = slot.material = slot.material.copy()  # una copia: dos personas pueden compartir la prenda
            for node in mat.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    socket = node.inputs["Base Color"]
                    for link in list(socket.links):
                        mat.node_tree.links.remove(link)
                    socket.default_value = (*color, 1)


def swimsuit(coll: bpy.types.Collection, color=(0.03, 0.045, 0.08)) -> None:
    """Para la alberca: le quita la ropa y los zapatos a una persona y le pone un traje de baño corto, azul marino. El
    traje es una zona del cuerpo (de lo alto de los muslos a abajo del ombligo, sin brazos) marcada en la malla en
    reposo por el hueso que más la mueve; el material de la piel cambia a tela ahí."""
    parts = [o for o in coll.all_objects if o is not None and o.type == "MESH"]
    for o in parts:
        if any(k in o.name.lower() for k in ("suit", "casual", "elegant", "shoe")):
            o.hide_render = True
    body = next((o for o in parts if "body" in o.vertex_groups), None)
    if body is None:
        return
    names = {g.index: g.name for g in body.vertex_groups}
    skin = body.vertex_groups["body"].index
    me = body.data
    zs = [v.co.z for v in me.vertices if any(g.group == skin and g.weight > 0.5 for g in v.groups)]
    z0, h = min(zs), max(zs) - min(zs)
    torso = ("spine", "pelvis", "breast", "root")
    mask = me.attributes.new("traje", "FLOAT", "POINT")
    for v in me.vertices:
        bones = [(g.weight, names[g.group]) for g in v.groups if names[g.group][0].islower() and
                 not names[g.group].startswith(("helper", "body", "joint"))]
        bone = max(bones)[1] if bones else ""
        t = (v.co.z - z0) / h
        inside = 0.43 < t < 0.565 and bone.startswith((*torso, "upperleg01"))
        mask.data[v.index].value = 1.0 if inside else 0.0
    mat = me.materials[0].copy()
    me.materials[0] = mat
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    skin_shader = out.inputs["Surface"].links[0].from_socket
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "traje"
    cloth = nt.nodes.new("ShaderNodeBsdfPrincipled")
    cloth.inputs["Base Color"].default_value = (*color, 1)
    cloth.inputs["Roughness"].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(attr.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(skin_shader, mix.inputs[1])
    nt.links.new(cloth.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])


# ── El entorno real (la aérea) ──────────────────────────────────────────────────────────────────────────────

# render/context.json (de render/context.py): las calles y áreas verdes de OpenStreetMap y las huellas de Google Open
# Buildings alrededor del lote, ya en coordenadas del modelo, y el lote del plano de conjunto. La aérea lo usa en vez
# del jardín genérico del modelo: sus calles y banquetas miden 23 m y su jardín cubre a los vecinos, así que esas
# capas se recortan al lote y lo de afuera lo pone el entorno real (13 dic).
CONTEXT = HERE / "context.json"
SITE_LAYERS = ("3D-CALLE", "3D-BANQUETA", "3D-JARDIN", "3D-CONTEXTO")


def _inside(pt, poly) -> bool:
    x, y = pt
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _signed_area(pts) -> float:
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts))) / 2


def clip_to_lot(objs: list[bpy.types.Object], lot) -> None:
    """Deja de las capas del sitio solo lo que cae dentro del lote; las calles y bardas del modelo se quitan."""
    for o in objs:
        if o.name not in SITE_LAYERS:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        out = [f for f in bm.faces
               if o.name in ("3D-CALLE", "3D-CONTEXTO") or not _inside(f.calc_center_median().xy, lot)]
        bmesh.ops.delete(bm, geom=out, context="FACES")
        bm.to_mesh(o.data)
        bm.free()


def _new_object(name: str, bm: bmesh.types.BMesh, mats) -> bpy.types.Object:
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _ribbon(bm: bmesh.types.BMesh, pts, width: float, z: float) -> None:
    """Una franja de `width` m a lo largo de una polilínea, con esquinas a inglete y los extremos alargados medio
    ancho (así dos calles que se cruzan cierran la esquina)."""
    q = [Vector(pts[0])]
    for p in pts[1:]:
        if (Vector(p) - q[-1]).length > 0.05:
            q.append(Vector(p))
    if len(q) < 2:
        return
    half = width / 2
    q[0] = q[0] - (q[1] - q[0]).normalized() * half
    q[-1] = q[-1] + (q[-1] - q[-2]).normalized() * half
    left, right = [], []
    for i in range(len(q)):
        a = (q[i] - q[i - 1]).normalized() if i else (q[1] - q[0]).normalized()
        b = (q[i + 1] - q[i]).normalized() if i < len(q) - 1 else a
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        n = na + nb
        n = n.normalized() if n.length > 1e-6 else na
        k = min(1.0 / max(n.dot(na), 1e-3), 2.5)
        left.append(bm.verts.new((*(q[i] + n * half * k), z)))
        right.append(bm.verts.new((*(q[i] - n * half * k), z)))
    for i in range(len(q) - 1):
        bm.faces.new((right[i], right[i + 1], left[i + 1], left[i]))


def neighborhood_ground_material():
    """El suelo entre las casas, visto desde arriba: patios de concreto, tierra blanca de sascab y manchas de verde."""
    mat, nt, bsdf = _nodes("suelo del barrio")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    big = nt.nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.07
    big.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.38, (0.11, 0.135, 0.06, 1)
    els[1].position, els[1].color = 0.62, (0.42, 0.4, 0.36, 1)
    mid = els.new(0.5)
    mid.color = (0.3, 0.27, 0.21, 1)
    nt.links.new(coord.outputs["Object"], big.inputs["Vector"])
    nt.links.new(big.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    return mat


def toned_material(name: str, dark, light, rough=0.85):
    """Un color por edificio: el tono (0 a 1) de cada cara (atributo `tono`) va de `dark` a `light`."""
    mat, nt, bsdf = _nodes(name)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "tono"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(attr.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def build_neighbors(buildings) -> None:
    """Los vecinos como volúmenes claros y sencillos: cada huella levantada a su altura (estimada), con azotea plana,
    muros de yeso claro y un tono propio por casa, apenas distinto del de al lado."""
    bm = bmesh.new()
    tone = bm.faces.layers.float.new("tono")
    rnd = random.Random(23)
    for b in buildings:
        pts = b["pts"] if _signed_area(b["pts"]) > 0 else b["pts"][::-1]
        if len(pts) < 3:
            continue
        h = b["h"]
        low = [bm.verts.new((x, y, 0.0)) for x, y in pts]
        high = [bm.verts.new((x, y, h)) for x, y in pts]
        t = rnd.random()
        try:
            roof = bm.faces.new(high)
        except ValueError:
            continue
        roof.material_index = 1
        roof[tone] = t
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            f = bm.faces.new((low[i], low[j], high[j], high[i]))
            f[tone] = t
    # Un gris claro y frío, un punto abajo del chukum de Kalún: con el tono de su muro, los vecinos se confundían
    # con el edificio (13 dic).
    walls = toned_material("muro vecino", (0.47, 0.47, 0.46), (0.6, 0.6, 0.58))
    roofs = toned_material("azotea vecina", (0.42, 0.42, 0.41), (0.56, 0.56, 0.54), rough=0.9)
    _new_object("vecinos", bm, [walls, roofs])


def build_streets(streets) -> None:
    """Las calles de OSM: el arroyo de asfalto sobre su banqueta. El asfalto va siempre encima (en un cruce, la
    banqueta de una calle no tapa el arroyo de la otra) y cada calle a otra altura de medio milímetro, para que
    ningún par de caras quede en el mismo plano."""
    walk_bm, road_bm = bmesh.new(), bmesh.new()
    for i, st in enumerate(streets):
        dz = (i % 24) * 0.0005
        if st["walk"] > 0:
            _ribbon(walk_bm, st["pts"], st["road"] + 2 * st["walk"], 0.1 + dz)
        _ribbon(road_bm, st["pts"], st["road"], 0.14 + dz)
    _new_object("banquetas del barrio", walk_bm, [bpy.data.materials["banqueta"]])
    _new_object("calles del barrio", road_bm, [bpy.data.materials["calle"]])


def _polygons(name: str, polys, z: float, mat) -> None:
    bm = bmesh.new()
    for pts in polys:
        pts = pts if _signed_area(pts) > 0 else pts[::-1]
        try:
            bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])
        except ValueError:
            pass
    _new_object(name, bm, [mat])


class _Grid:
    """Un índice por celdas para preguntar rápido qué edificios o calles hay cerca de un punto."""

    def __init__(self, cell: float = 20.0):
        self.cell, self.cells = cell, {}

    def add(self, item, x0, y0, x1, y1) -> None:
        c = self.cell
        for i in range(int(math.floor(x0 / c)), int(math.floor(x1 / c)) + 1):
            for j in range(int(math.floor(y0 / c)), int(math.floor(y1 / c)) + 1):
                self.cells.setdefault((i, j), []).append(item)

    def near(self, x, y):
        return self.cells.get((int(math.floor(x / self.cell)), int(math.floor(y / self.cell))), ())


def _seg_dist(p: Vector, a: Vector, b: Vector) -> float:
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length


# Árboles del barrio: cuántos por metro cuadrado libre (patios y jardines) y en el monte de enfrente.
YARD_TREES = 1 / 95
MONTE_SPACING = 4.2
NEAR_LEAFY = 60


def plant_neighborhood(ctx: dict, radius: float = 600.0, seed: int = 31) -> None:
    """Los árboles: tupidos en el monte de enfrente (selva baja, más chica que un árbol de jardín) y sueltos en los
    patios y jardines, nunca sobre una casa, una calle, una cancha ni el lote. No hay un registro de cada árbol: su
    lugar es nuestro; su densidad, la del satélite."""
    rnd = random.Random(seed)
    leafy = [make_ficus(60 + s) for s in range(3)]
    canopies = [make_ficus(60 + s, leaves=False) for s in range(6)]
    airy = append_variants("island_tree_01", "LOD1") + append_variants("island_tree_02", "LOD1")
    near_lot = [0]

    def tree(x: float, y: float):
        """Con hojas solo los más cercanos al edificio (hasta NEAR_LEAFY), donde la cámara las alcanza a ver."""
        if math.dist((x, y), (64.0, 19.0)) < 70.0 and near_lot[0] < NEAR_LEAFY:
            near_lot[0] += 1
            return rnd.choice(leafy)
        return rnd.choice(canopies)
    palms = [make_palm(rnd.uniform(7.5, 10.5), rnd.uniform(-0.5, 0.5), 70 + s) for s in range(3)]
    bgrid, sgrid = _Grid(), _Grid()
    for b in ctx["buildings"]:
        xs, ys = [p[0] for p in b["pts"]], [p[1] for p in b["pts"]]
        bgrid.add(b["pts"], min(xs) - 1.5, min(ys) - 1.5, max(xs) + 1.5, max(ys) + 1.5)
    for st in ctx["streets"]:
        clear = st["road"] / 2 + st["walk"] + 1.2
        for a, b in zip(st["pts"], st["pts"][1:]):
            sgrid.add((Vector(a), Vector(b), clear), min(a[0], b[0]) - clear, min(a[1], b[1]) - clear,
                      max(a[0], b[0]) + clear, max(a[1], b[1]) + clear)
    monte = [g["pts"] for g in ctx["green"] if g["kind"] == "monte"]
    open_green = [g["pts"] for g in ctx["green"] if g["kind"] in ("pitch",)]
    lot = ctx["lot"]

    def free(x: float, y: float, gap: float = 1.5) -> bool:
        p = Vector((x, y))
        if any(_seg_dist(p, a, b) < c for a, b, c in sgrid.near(x, y)):
            return False
        if any(_inside((x, y), pts) for pts in bgrid.near(x, y)):
            return False
        if any(_inside((x + dx, y + dy), pts) for pts in bgrid.near(x, y)
               for dx, dy in ((gap, 0), (-gap, 0), (0, gap), (0, -gap))):
            return False
        return not _inside((x, y), lot) and not any(_inside((x, y), g) for g in open_green)

    cx, cy = 48.0, 20.0
    count = 0
    for pts in monte:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x = min(xs)
        while x < max(xs):
            y = min(ys)
            while y < max(ys):
                px, py = x + rnd.uniform(-1.6, 1.6), y + rnd.uniform(-1.6, 1.6)
                if _inside((px, py), pts) and free(px, py, 0.5):
                    if airy and rnd.random() < 0.25:
                        instance(rnd.choice(airy), Vector((px, py, 0.02)), rnd.uniform(1.2, 1.7))
                    else:
                        instance(tree(px, py), Vector((px, py, 0.02)), rnd.uniform(0.5, 0.85))
                    count += 1
                y += MONTE_SPACING
            x += MONTE_SPACING
    step = 5.0
    p_tree = YARD_TREES * step * step
    x = cx - radius
    while x < cx + radius:
        y = cy - radius
        while y < cy + radius:
            px, py = x + rnd.uniform(0, step), y + rnd.uniform(0, step)
            if math.dist((px, py), (cx, cy)) < radius and rnd.random() < p_tree and \
                    not any(_inside((px, py), m) for m in monte) and free(px, py):
                r = rnd.random()
                if r < 0.15:
                    instance(rnd.choice(palms), Vector((px, py, 0.0)), rnd.uniform(0.8, 1.1))
                elif r < 0.35 and airy:
                    instance(rnd.choice(airy), Vector((px, py, 0.0)), rnd.uniform(1.4, 2.0))
                else:
                    instance(tree(px, py), Vector((px, py, 0.0)), rnd.uniform(0.85, 1.3))
                count += 1
            y += step
        x += step
    print(f"entorno: {count} árboles")


def build_real_context(objs: list[bpy.types.Object]) -> None:
    ctx = json.loads(CONTEXT.read_text(encoding="utf-8"))
    clip_to_lot(objs, ctx["lot"])
    me = bpy.data.meshes.new("suelo del barrio")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1100.0)
    bmesh.ops.translate(bm, vec=(48.0, 20.0, -0.03), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(neighborhood_ground_material())
    ground = bpy.data.objects.new("suelo del barrio", me)
    bpy.context.scene.collection.objects.link(ground)
    _polygons("monte", [g["pts"] for g in ctx["green"] if g["kind"] == "monte"], 0.0,
              flat("monte", (0.05, 0.065, 0.025), rough=0.95))
    _polygons("canchas y parques", [g["pts"] for g in ctx["green"] if g["kind"] != "monte"], 0.02,
              lawn("pasto de cancha", (0.08, 0.12, 0.035), (0.13, 0.18, 0.06)))
    build_streets(ctx["streets"])
    build_neighbors(ctx["buildings"])
    plant_neighborhood(ctx)


# ── Cámaras ─────────────────────────────────────────────────────────────────────────────────────────────────

# Cada toma: posición, punto al que mira, lente (mm), el azimut del sol que le conviene (grados, 0 = +x), si la
# pide, la altura mínima del sol (`sun_el`, grados; si no, 9) y, si cambia con la hora, el azimut de cada una
# (`sun_by_time`).
_CURRENT_SHOT = "hero"
SHOTS = {
    # El hero: la fachada de la calle (+x) y el costado largo con la celosía, en 3/4 desde la calle, como la foto
    # actual del sitio. El sol entra de lado por la izquierda: el costado largo dorado y rasante, la fachada de la
    # calle en sombra fresca con los cuartos encendidos, y las nubes del lado del sol encendidas. A 17° (no a 9°)
    # la luz alcanza el pasto, la banqueta y la calle entre las sombras de los árboles (13 dic).
    # En la mañana el sol entra por la calle (340°): la fachada de la calle al sol y el costado con luz rasante, con la
    # sombra de la palmera; con el sol del otro lado (35°), el costado en sombra salía gris. De día (285°), alto y casi
    # de frente al costado, blanco y nítido contra el azul.
    "hero": dict(
        loc=(102.0, -17.0, 4.5), target=(68.0, 17.0, 11.0), lens=26, sun=215, sun_el=17,
        sun_by_time={"morning": 340, "day": 285},
    ),
    "hero-banqueta": dict(loc=(87.5, -22.0, 1.6), target=(70.0, 15.0, 11.0), lens=24, sun=215),
    "hero-alto": dict(loc=(104.0, -20.0, 14.0), target=(66.0, 20.0, 9.0), lens=26, sun=215),
    "frente": dict(loc=(64.5, 70.0, 6.0), target=(64.5, 20.0, 10.0), lens=32, sun=110),
    # La aérea, con el entorno real (`context`): alta, sobre la esquina del monte de enfrente, de frente a la fachada de
    # la calle (en sombra, con los cuartos encendidos) y con el costado de la celosía al sol, el monte abajo y el barrio
    # de casas bajas detrás, que se pierde en la bruma. De las tres cámaras que se probaron, la única que enseña la
    # fachada principal. El sol es el de verdad para esa luz: una mañana de diciembre en Mérida, a 17° sobre el
    # horizonte por el este-sureste (rumbo 122°, que en el modelo son 256°: el +x del modelo mira a 18° del norte), y
    # alumbra el mismo costado que en el hero (13 dic).
    "aerea": dict(loc=(180.0, -36.0, 72.0), target=(64.0, 18.0, 8.0), lens=35, sun=256, sun_el=17, context="real",
                  haze=(170.0, 650.0, 0.55)),
    # El giro (`--orbit`): la luz y el entorno de la aérea, más cerca y con lente más largo, para que el edificio llene
    # el cuadro de cualquier lado. Gira alrededor del centro de la torre (entre sus cuatro palmeras), a 100 m y 25°
    # arriba; el cuadro 0 mira desde donde la aérea (13 dic).
    "giro": dict(loc=(155.4, -22.1, 46.0), target=(64.7, 20.1, 11.0), lens=50, sun=256, sun_el=17, context="real",
                 haze=(140.0, 650.0, 0.55)),
    "acceso": dict(loc=(25.0, 20.0, 1.6), target=(55.0, 20.0, 6.5), lens=24, sun=150),
    # El roof en hora azul, desde el extremo +y de la barra a la altura de los ojos, como el render del arquitecto:
    # la barra de mármol a la izquierda, las mesas, la alberca encendida al fondo con la jardinera y el barandal de
    # vidrio, y el resplandor del horizonte detrás. La terraza ve todo el cielo, así que la cámara ve el cielo más claro
    # de lo que alumbra (`sky_seen`), como el cielo de otra toma en una foto de crepúsculo (13 dic).
    "roof": dict(
        loc=(59.9, 24.75, 19.35), target=(49.5, 19.0, 18.6), lens=20, sun=225, exposure=-1.8, sky_seen=1.7,
        white=(4600.0, 0.0), interior=0.3,
        grade={"blue": (1.2, 2.2)},
    ),
    # El patio central, desde el jardín (nivel 01) a la altura de los ojos, de frente a la celosía. El sol alto (71°,
    # el de mediodía en primavera o verano) baja por la celosía hasta las plataneras: la madera se enciende y el
    # jardín queda en sombra suave. Con el sol más alto el pasto salía blanco y su rebote verdeaba los muros; con el
    # de lado (el pozo mide 4.4 m de ancho) no entraba. La exposición, para la sombra, como haría el fotógrafo; el
    # tinte quita lo verde que el jardín le da a los muros, y el pasto, de cerca, va fino y tupido (13 dic).
    "patio": dict(
        loc=(64.4, 15.6, 4.45), target=(64.4, 21.6, 6.0), lens=14, sun=270, sun_el=71, exposure=3.6,
        look="Base Contrast", white=(6500.0, 10.0),
        grass=dict(radius=7.0, density=5000.0, scale=(0.08, 0.13)),
    ),
}


def setup_camera(shot: str) -> None:
    s = SHOTS[shot]
    cam_data = bpy.data.cameras.new(shot)
    cam_data.lens = s["lens"]
    cam_data.sensor_width = 36
    cam = bpy.data.objects.new(shot, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = s["loc"]
    direction = Vector(s["target"]) - Vector(s["loc"])
    # Verticales rectas, como en la fotografía de arquitectura: la cámara va nivelada (mira en horizontal hacia el
    # punto) y el encuadre se corre hacia arriba o abajo con el desplazamiento del lente, en vez de inclinarse.
    heading = math.atan2(direction.y, direction.x)
    cam.rotation_euler = (math.pi / 2, 0, heading - math.pi / 2)
    pitch = math.atan2(direction.z, direction.xy.length)
    cam_data.shift_y = math.tan(pitch) * cam_data.lens / cam_data.sensor_width
    bpy.context.scene.camera = cam


def orbit(shot: str, n: int, frames: list[int], out: str) -> None:
    """El giro: la cámara da la vuelta al punto de la toma a su misma distancia y altura, con el sol quieto, y cada
    cuadro sale con su número (`giro-000.png`…). El cuadro 0 es la toma; los demás avanzan en sentido antihorario."""
    s = SHOTS[shot]
    cam = bpy.context.scene.camera
    target, loc = Vector(s["target"]), Vector(s["loc"])
    r = (loc - target).xy.length
    a0 = math.atan2(loc.y - target.y, loc.x - target.x)
    base = Path(out)
    for i in frames:
        a = a0 + 2 * math.pi * i / n
        cam.location = (target.x + r * math.cos(a), target.y + r * math.sin(a), loc.z)
        cam.rotation_euler = (math.pi / 2, 0, a + math.pi / 2)  # nivelada, de frente al punto
        bpy.context.scene.render.filepath = str(base.with_name(f"{base.stem}-{i:03d}{base.suffix}"))
        bpy.ops.render.render(write_still=True)


# ── Render ──────────────────────────────────────────────────────────────────────────────────────────────────


def setup_render(res: str, samples: int, out: str, exposure: float = 0.0, look: str = "Medium High Contrast", white=None) -> None:
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                break
        except TypeError:
            continue
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 10
    sc.cycles.transmission_bounces = 10
    w, h = (int(v) for v in res.split("x"))
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = f"AgX - {look}"
    sc.view_settings.exposure = exposure
    if white:  # el blanco de la escena (temperatura, tinte): lo que se corrige a neutro
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature, sc.view_settings.white_balance_tint = white
    sc.render.filepath = out
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"


# El grado de cada hora: cuánto se saturan lo naranja y lo azul antes de AgX (1 = nada). AgX lleva al blanco los colores
# claros y saturados. En hora dorada, la pared de chukum al sol salía crema: el cielo, que es de día, la alumbra casi
# tanto como el sol y con luz neutra, y ni un sol más naranja, ni bajar ese relleno, ni el balance de blancos la
# doraban sin apagar las sombras o volver café el pasto. Saturar solo los naranjas (de rojo a ámbar) sí: la pared se
# dora y el cielo, el pasto y las sombras se quedan igual; a 1.6 el edificio parece pintado de naranja. En hora azul,
# el cielo salía gris: un poco de azul lo vuelve azul profundo y un poco de naranja calienta los cuartos (13 dic).
GRADE = {"golden": (1.4, 1.0), "blue": (1.2, 1.5)}


# La bruma de la aérea: el color del aire lejano por hora (lineal, antes de AgX).
HAZE_COLOR = {"golden": (0.62, 0.54, 0.46), "morning": (0.62, 0.64, 0.66), "day": (0.6, 0.66, 0.74),
              "blue": (0.05, 0.07, 0.12)}


def setup_grade(warm: float, cool: float, haze=None, time_of_day: str = "golden") -> None:
    """El grado de la hora en el compositor: más saturación solo en los naranjas y en los azules, con la curva de Hue
    Correct. Con `haze` (inicio y profundidad en metros, y cuánto), la bruma: lo lejano se funde en el color del aire,
    con el pase de niebla."""
    if warm == 1.0 and cool == 1.0 and not haze:
        return
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("grado", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = ng.nodes.new("CompositorNodeRLayers")
    hue = ng.nodes.new("CompositorNodeHueCorrect")
    out = ng.nodes.new("NodeGroupOutput")
    sat = hue.mapping.curves[1]  # H, S, V: la de saturación, por tono (0.5 = sin cambio)
    while len(sat.points) > 2:
        sat.points.remove(sat.points[1])
    sat.points[0].location = (0.0, 0.5)
    sat.points[1].location = (1.0, 0.5)
    # Lo naranja, con la cima en la pared al sol (tono 0.065), se apaga antes del amarillo verdoso del pasto (0.125); lo
    # azul, con la cima en el cielo (0.62), se apaga antes del cian y del violeta.
    bumps = ((warm, ((0.025, 0.5), (0.065, 1.0), (0.1, 0.4), (0.125, 0.0))),
             (cool, ((0.5, 0.0), (0.56, 0.6), (0.62, 1.0), (0.68, 0.6), (0.75, 0.0))))
    for factor, shape in bumps:
        if factor != 1.0:
            for x, share in shape:
                sat.points.new(x, 0.5 + 0.5 * (factor - 1.0) * share)
    hue.mapping.update()
    ng.links.new(layers.outputs["Image"], hue.inputs["Image"])
    result = hue.outputs["Image"]
    if haze:
        start, depth, amount = haze
        bpy.context.view_layer.use_pass_mist = True
        mist = sc.world.mist_settings
        mist.start, mist.depth, mist.falloff = start, depth, "LINEAR"
        weight = ng.nodes.new("ShaderNodeMath")
        weight.operation = "MULTIPLY"
        weight.inputs[1].default_value = amount
        ng.links.new(layers.outputs["Mist"], weight.inputs[0])
        air = ng.nodes.new("ShaderNodeMix")
        air.data_type = "RGBA"
        air.inputs["B"].default_value = (*HAZE_COLOR[time_of_day], 1)
        ng.links.new(weight.outputs["Value"], air.inputs["Factor"])
        ng.links.new(result, air.inputs["A"])
        result = air.outputs["Result"]
    ng.links.new(result, out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--obj", default=str(HERE / "build" / "kalun.obj"))
    ap.add_argument("--shot", default="hero", choices=sorted(SHOTS))
    ap.add_argument("--time", default="golden", choices=sorted(HDRI))
    ap.add_argument("--res", default="1600x900")
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--out", default=str(HERE / "build" / "hero.png"))
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--no-plants", action="store_true")
    ap.add_argument("--no-people", action="store_true")
    ap.add_argument("--sun", type=float, help="azimut del sol en grados (por defecto, el de la toma)")
    ap.add_argument("--sun-el", type=float, help="altura mínima del sol en grados (por defecto, la de la toma o 9)")
    ap.add_argument("--sky", type=float, default=1.0, help="multiplica la luz del cielo (el relleno de las sombras)")
    ap.add_argument("--exposure", type=float, help="exposición (por defecto, la de la toma o 0)")
    ap.add_argument("--look", help="look de AgX: Punchy, High Contrast… (por defecto, el de la toma o Medium High Contrast)")
    ap.add_argument("--white", help="balance de blancos, temperatura,tinte (por defecto, el de la toma o ninguno)")
    ap.add_argument("--warm", type=float, help="cuánto se satura lo naranja (1 = nada; por defecto, el de la hora)")
    ap.add_argument("--cool", type=float, help="cuánto se satura lo azul (1 = nada; por defecto, el de la hora)")
    ap.add_argument("--orbit", type=int, help="el giro: N cuadros alrededor del punto de la toma (ver `orbit`)")
    ap.add_argument("--frames", help="los cuadros del giro que se hacen: 0-35 o 0,18,36 (por defecto, todos)")
    args = ap.parse_args(argv)
    # Blender resuelve una ruta relativa desde la raíz del disco (en Windows, C:\render\…): se resuelve aquí,
    # desde la carpeta de trabajo, igual en todas las máquinas.
    args.out = str(Path(args.out).resolve())

    bpy.ops.wm.read_factory_settings(use_empty=True)
    global _CURRENT_SHOT
    _CURRENT_SHOT = args.shot
    objs = load_model(Path(args.obj))
    real = SHOTS[args.shot].get("context") == "real"
    if real:
        build_real_context(objs)
    dress_windows(objs, args.time, SHOTS[args.shot].get("interior", 1.0))
    build_planter()
    light_roof(args.time)
    shot = SHOTS[args.shot]
    sun_az = args.sun if args.sun is not None else shot.get("sun_by_time", {}).get(args.time, shot["sun"])
    sun_el = args.sun_el if args.sun_el is not None else shot.get("sun_el", 9.0)
    setup_world(args.time, sun_az, args.sky, sun_el, shot.get("sky_seen"))
    furnish_roof(args.time)
    if not args.no_plants:
        plant(objs, real=real)
        plant_patio(objs)
        plant_roof()
    if not args.no_people:
        place_people(args.shot)
    setup_camera(args.shot)
    exposure = args.exposure if args.exposure is not None else shot.get("exposure", 0.0)
    look = args.look or shot.get("look", "Medium High Contrast")
    white = tuple(float(v) for v in args.white.split(",")) if args.white else shot.get("white")
    setup_render(args.res, args.samples, args.out, exposure, look, white)
    warm, cool = shot.get("grade", {}).get(args.time) or GRADE.get(args.time, (1.0, 1.0))
    setup_grade(args.warm if args.warm is not None else warm, args.cool if args.cool is not None else cool,
                shot.get("haze"), args.time)
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.out).with_suffix(".blend")))
    if args.orbit:
        frames = []
        for part in (args.frames or f"0-{args.orbit - 1}").split(","):
            first, _, last = part.partition("-")
            frames += range(int(first), int(last or first) + 1)
        orbit(args.shot, args.orbit, frames, args.out)
    else:
        bpy.ops.render.render(write_still=True)


# Con la guarda, corte.py importa los materiales y las piezas sin armar la escena.
if __name__ == "__main__":
    main()
