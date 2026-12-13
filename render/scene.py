"""La escena de Kalún para Blender 5.2 + Cycles: el modelo del arquitecto con sus materiales, el cielo de la hora
del día, la vegetación y las cámaras con nombre. Corre sin interfaz:

    blender -b -P render/scene.py -- --shot hero --time golden --res 1600x900 --samples 128 --out render/build/hero.png

--time   golden (hora dorada) · morning (mañana suave) · day (día soleado) · blue (hora azul, con luces)
--save   además guarda el .blend armado (para revisarlo a mano).
Lee render/build/kalun.obj (de convert_dwg.py) y render/assets/ (de assets.py).
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"

# El terreno útil: lo que cae fuera (piezas sueltas del dibujo del arquitecto) se borra.
SITE = {"x": (-12.0, 110.0), "y": (-22.0, 64.0)}
# La huella del edificio (para no plantar encima ni pegado a los muros).
TOWER = {"x": (47.3, 82.3), "y": (12.6, 27.6)}

HDRI = {
    "golden": ("qwantani_late_afternoon_puresky", 0.55),
    "morning": ("qwantani_morning_puresky", 1.0),
    "day": ("kloofendal_48d_partly_cloudy_puresky", 1.0),
    "blue": ("qwantani_dusk_2_puresky", 1.6),
}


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


def lawn(name: str):
    """El pasto de los jardines visto de lejos: verde con manchas suaves (de cerca lo cubren las matas)."""
    mat, nt, bsdf = _nodes(name)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.085, 0.02, 1)
    ramp.color_ramp.elements[1].color = (0.11, 0.15, 0.045, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat


def asphalt(name: str):
    """Asfalto nuevo de calle residencial: gris carbón parejo con su grano fino, sin grietas."""
    mat, nt, bsdf = _nodes(name)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 180.0
    grain.inputs["Detail"].default_value = 4.0
    patch = nt.nodes.new("ShaderNodeTexNoise")
    patch.inputs["Scale"].default_value = 0.08
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.035, 0.035, 0.036, 1)
    ramp.color_ramp.elements[1].color = (0.075, 0.074, 0.072, 1)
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
        "3d-barra_cajones": walnut,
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
        "3D-ONIX": flat("ónix", (0.92, 0.82, 0.62), rough=0.12, **{"Subsurface Weight": 0.4}),
        "3d-amarillo": flat("amarillo", (0.85, 0.62, 0.08), rough=0.6),
        "3D-JARDIN": lawn("pasto"),
        "3d-mural": textured("mural", "plaster_grey_04", 2.0, value=0.9),
        "3D-CONTEXTO": textured("barda vecina", "grey_plaster_02", 2.4, value=1.05),
        "0": textured("varios", "grey_plaster_02", 2.4, value=1.1),
    }


# ── Modelo ──────────────────────────────────────────────────────────────────────────────────────────────────


def load_model(obj_path: Path) -> list[bpy.types.Object]:
    bpy.ops.wm.obj_import(filepath=str(obj_path))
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
    mats = build_materials()
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mats.get(o.name) or mats["0"])
    return objs


# ── Cielo y sol ─────────────────────────────────────────────────────────────────────────────────────────────


def sun_in_hdri(img: bpy.types.Image) -> tuple[float, float]:
    """La dirección del sol en el HDRI (azimut y elevación en radianes): el píxel más brillante."""
    import numpy as np

    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    bi = int(np.argmax(px[:, 0] * 0.2126 + px[:, 1] * 0.7152 + px[:, 2] * 0.0722))
    x, y = bi % w, bi // w
    # Blender lee un equirectangular con u = atan2(y, -x) / 2π + 0.5: de ahí el azimut (desde +x, antihorario).
    phi = (x / w - 0.5) * 2 * math.pi
    azimuth = math.pi - phi
    elevation = (y / h - 0.5) * math.pi
    return azimuth, elevation


def setup_world(time_of_day: str, sun_azimuth_deg: float) -> None:
    name, strength = HDRI[time_of_day]
    world = bpy.data.worlds.new(time_of_day)
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / "hdri" / f"{name}_4k.exr"))
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    az, el = sun_in_hdri(env.image)
    # Gira el cielo para que su sol quede en el azimut que pide la toma (el mapeo gira el vector de lectura, así
    # que el cielo se mueve al revés del ángulo).
    rot = az - math.radians(sun_azimuth_deg)
    mapping.inputs["Rotation"].default_value = (0, 0, rot)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    if time_of_day != "blue" and el > math.radians(1):
        sun = bpy.data.lights.new("sol", "SUN")
        sun.angle = math.radians(0.6)
        sun.energy = {"golden": 3.6, "morning": 3.0, "day": 4.6}[time_of_day]
        sun.color = {"golden": (1.0, 0.66, 0.4), "morning": (1.0, 0.9, 0.8), "day": (1.0, 0.97, 0.93)}[time_of_day]
        ob = bpy.data.objects.new("sol", sun)
        bpy.context.scene.collection.objects.link(ob)
        a = math.radians(sun_azimuth_deg)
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
    sub.levels = sub.render_levels = 3
    sub.subdivision_type = "SIMPLE"
    tex = bpy.data.textures.new(f"{name}.hojas", "VORONOI")
    tex.noise_scale = 0.09
    disp = ob.modifiers.new("hojas", "DISPLACE")
    disp.texture = tex
    disp.strength = 0.07
    disp.mid_level = 0.5
    ob.data.materials.append(foliage_material("seto"))


def foliage_material(name: str):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat, nt, bsdf = _nodes(name)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 28.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.025, 0.06, 0.015, 1)
    ramp.color_ramp.elements[1].color = (0.09, 0.16, 0.035, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Subsurface Weight"].default_value = 0.0
    return mat


def scatter_grass(ground: bpy.types.Object, grass: list[bpy.types.Collection], center: Vector, radius: float) -> None:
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
    dist_pts.inputs["Density"].default_value = 26.0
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
    rnd_scale.inputs[2].default_value = 1.6
    rnd_scale.inputs[3].default_value = 2.8
    rnd_pick = n.new("FunctionNodeRandomValue")
    rnd_pick.data_type = "INT"
    rnd_pick.inputs[4].default_value = 0
    rnd_pick.inputs[5].default_value = 999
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
    links.new(rnd_scale.outputs[1], inst.inputs["Scale"])
    links.new(rnd_pick.outputs[2], inst.inputs["Instance Index"])
    links.new(gin.outputs[0], join.inputs[0])
    links.new(inst.outputs[0], join.inputs[0])
    links.new(join.outputs[0], gout.inputs[0])
    mod = ground.modifiers.new("pasto", "NODES")
    mod.node_group = gn


def near_tower(x: float, y: float, margin: float) -> bool:
    (x0, x1), (y0, y1) = TOWER["x"], TOWER["y"]
    return x0 - margin <= x <= x1 + margin and y0 - margin <= y <= y1 + margin


def plant(objs: list[bpy.types.Object], seed: int = 7) -> None:
    """Planta árboles y arbustos en el jardín a nivel de suelo (capa 3D-JARDIN) y palmeras junto a la torre."""
    rnd = random.Random(seed)
    random.seed(seed)
    garden = next((o for o in objs if o.name == "3D-JARDIN"), None)
    trees = append_variants("island_tree_01", "LOD1") + append_variants("island_tree_03", "LOD1")
    shrubs = []
    for o_name in ("pachira_aquatica_01",):
        path = ASSETS / "models" / o_name / f"{o_name}_2k.blend"
        if path.exists():
            with bpy.data.libraries.load(str(path), link=False) as (src, dst):
                dst.objects = list(src.objects)
            # La pachira trae cuatro ejemplares (tronco + hojas) en fila: uno por colección, centrado.
            groups: dict[str, list] = {}
            for o in dst.objects:
                groups.setdefault(o.name.rsplit("_", 1)[-1], []).append(o)
            for key, objs_ in groups.items():
                c = bpy.data.collections.new(f"{o_name}_{key}")
                off = Vector(objs_[0].location)
                for o in objs_:
                    o.location = Vector(o.location) - off
                    c.objects.link(o)
                shrubs.append(c)
    grass = append_variants("grass_medium_01", "LOD1")
    palms = [make_palm(rnd.uniform(8.5, 11.0), rnd.uniform(-0.6, 0.6), s) for s in range(4)]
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

    # Jardines vecinos: árboles maduros a 9 m o más de la torre (no tapan las fachadas) y matas tropicales.
    for region in (((16, 78), (-18, 2)), ((16, 104), (37, 60))):
        for pt in sample(region, 50):
            if trees and free(pt, 10.0):
                instance(rnd.choice(trees), pt, rnd.uniform(1.25, 1.6))
        for pt in sample(region, 90):
            if shrubs and free(pt, 3.5):
                instance(rnd.choice(shrubs), pt, rnd.uniform(1.4, 2.2))
    # Setos recortados en los linderos y al pie de la torre: el jardín cuidado de Campestre.
    hedge("seto lindero sur", Vector((16, 11.2, 0)), Vector((82.2, 11.2, 0)), 1.6, 0.9)
    hedge("seto lindero norte", Vector((16, 29.4, 0)), Vector((82.2, 29.4, 0)), 1.6, 0.9)
    hedge("seto calle sur", Vector((83.2, 3.0, 0)), Vector((83.2, 10.6, 0)), 1.1, 0.8)
    hedge("seto calle norte", Vector((83.2, 29.8, 0)), Vector((83.2, 37.0, 0)), 1.1, 0.8)
    scatter_grass(garden, grass, Vector(SHOTS.get(_CURRENT_SHOT, SHOTS["hero"])["loc"]), 34.0)
    # Palmeras junto a las esquinas de la torre, como en el proyecto.
    for i, (x, y) in enumerate([(46.0, 29.5), (83.5, 29.8), (45.6, 10.4), (83.8, 10.6)]):
        instance(palms[i % len(palms)], Vector((x, y, 0)), 1.0)


# ── Cámaras ─────────────────────────────────────────────────────────────────────────────────────────────────

# Cada toma: posición, punto al que mira, lente (mm) y el azimut del sol que le conviene (grados, 0 = +x).
_CURRENT_SHOT = "hero"
SHOTS = {
    # El hero: la fachada de los balcones y el muro de acento, en 3/4 desde el jardín, a la altura de los ojos.
    # El hero: la fachada de la calle (+x) y el costado largo con la celosía, en 3/4 desde la banqueta de enfrente,
    # como la foto actual del sitio. El sol entra rasante por el costado largo.
    "hero": dict(loc=(96.5, -9.0, 1.7), target=(66.0, 20.0, 11.0), lens=24, sun=335),
    "hero-alto": dict(loc=(104.0, -20.0, 14.0), target=(66.0, 20.0, 9.0), lens=26, sun=215),
    "frente": dict(loc=(64.5, 70.0, 6.0), target=(64.5, 20.0, 10.0), lens=32, sun=110),
    "aerea": dict(loc=(10.0, 75.0, 42.0), target=(60.0, 20.0, 6.0), lens=30, sun=130),
    "acceso": dict(loc=(25.0, 20.0, 1.6), target=(55.0, 20.0, 6.5), lens=24, sun=150),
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


# ── Render ──────────────────────────────────────────────────────────────────────────────────────────────────


def setup_render(res: str, samples: int, out: str) -> None:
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
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.0
    sc.render.filepath = out
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"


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
    args = ap.parse_args(argv)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    global _CURRENT_SHOT
    _CURRENT_SHOT = args.shot
    objs = load_model(Path(args.obj))
    setup_world(args.time, SHOTS[args.shot]["sun"])
    if not args.no_plants:
        plant(objs)
    setup_camera(args.shot)
    setup_render(args.res, args.samples, args.out)
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.out).with_suffix(".blend")))
    bpy.ops.render.render(write_still=True)


main()
