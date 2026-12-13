"""Las personas de los renders: adultos de MakeHuman (la extensión MPFB y sus assets CC0), vestidos, de pie o
caminando, guardados en render/build/people.blend como una colección por persona (origen en los pies).

    blender -b -P render/people.py -- --count 8 --out render/build/people.blend

Pide la extensión MPFB instalada en Blender y los assets de sistema de MakeHuman en su carpeta de datos
(render/README.md). Las poses se ponen por código (MPFB no trae poses): cada hueso se apunta a la dirección que
debe tener, en el espacio del esqueleto, sin depender de cómo esté orientado. La ropa pierde su textura (algunas
playeras traen el logo de MakeHuman) y toma un color de una paleta sobria.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from bl_ext.user_default.mpfb.services.randomizationservice import RandomizationService
from bl_ext.user_default.mpfb.ui.new_human.randomize import characterbuilder, randomizeproperties
from mathutils import Matrix, Vector


def make_spec() -> dict:
    spec = randomizeproperties.scene_to_spec(bpy.context.scene)
    spec["creation"]["rig"] = "default"
    spec["creation"]["auto_generate_rigify"] = False
    age = spec["phenotype"]["attributes"]["age"]
    age["neutral"], age["deviation"] = 0.56, 0.1  # adultos de unos 25 a 45 años
    age["allowed"] = ["young", "middleage"]
    clothes = spec["assets"]["clothes"]
    for slot in clothes.values():
        slot["enabled"] = False
    # En los assets de sistema la ropa es de conjunto completo (casual, elegante, deportiva) más zapatos.
    clothes["full_body"].update(enabled=True, chance=100, exclude="worksuit sportsuit special")
    clothes["feet"].update(enabled=True, chance=100)
    return spec


# Colores de ropa: lino, arena, marino, negro, olivo y gris piedra.
PALETTE = [(0.8, 0.77, 0.71), (0.5, 0.42, 0.31), (0.035, 0.05, 0.1), (0.02, 0.02, 0.02), (0.16, 0.18, 0.1), (0.34, 0.33, 0.31)]


def aim(rig: bpy.types.Object, bone: str, direction: Vector) -> None:
    """Gira el hueso sobre su cabeza hasta que apunte a `direction` (espacio del esqueleto)."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    m = pb.matrix.copy()
    current = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    rot = current.rotation_difference(direction.normalized()).to_matrix().to_4x4()
    h = m.to_translation()
    pb.matrix = Matrix.Translation(h) @ rot @ Matrix.Translation(-h) @ m


def pose(rig: bpy.types.Object, walking: bool, rnd: random.Random) -> None:
    """De pie: brazos colgando, apenas despegados. Caminando: una pierna adelante, la otra atrás con la rodilla
    doblada y los brazos al revés de las piernas. MakeHuman mira hacia -y."""
    def d(x, y, z):
        return Vector((x, y, z))

    stride = math.radians(rnd.uniform(15, 21)) if walking else 0.0
    lead = rnd.choice(("L", "R"))
    for side in ("L", "R"):
        out = 0.1 if side == "L" else -0.1  # .L está en +x
        swing = 0.0
        if walking:
            swing = -0.32 if side != lead else 0.26  # brazo contrario a la pierna que va adelante
        aim(rig, f"upperarm01.{side}", d(out, swing * 0.55, -1))
        aim(rig, f"lowerarm01.{side}", d(out * 0.6, swing - 0.18, -1))
    if walking:
        back = "R" if lead == "L" else "L"
        aim(rig, f"upperleg01.{lead}", d(0, -math.sin(stride), -math.cos(stride)))
        aim(rig, f"lowerleg01.{lead}", d(0, -math.sin(stride * 0.4), -1))
        aim(rig, f"upperleg01.{back}", d(0, math.sin(stride * 0.8), -math.cos(stride * 0.8)))
        aim(rig, f"lowerleg01.{back}", d(0, math.sin(stride * 2.1), -math.cos(stride * 2.1)))


def recolor_clothes(objects: list[bpy.types.Object], rnd: random.Random) -> None:
    """Quita la textura de color de la ropa (y con ella cualquier logo) y le da un tono de la paleta; las arrugas
    (la normal) se quedan."""
    for o in objects:
        if o.type != "MESH" or not any(k in o.name.lower() for k in ("suit", "shoe", "casual", "elegant")):
            continue
        color = rnd.choice(PALETTE) if "shoe" not in o.name.lower() else rnd.choice(PALETTE[2:4])
        for slot in o.material_slots:
            mat = slot.material
            if not mat or not mat.use_nodes:
                continue
            for node in mat.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    socket = node.inputs["Base Color"]
                    for link in list(socket.links):
                        mat.node_tree.links.remove(link)
                    socket.default_value = (*color, 1)


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=8)
    ap.add_argument("--seed", type=int, default=12)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "build" / "people.blend"))
    args = ap.parse_args(argv)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = make_spec()
    discovery = characterbuilder.build_discovery_context()
    rnd = random.Random(args.seed)
    for i in range(args.count):
        before = set(bpy.data.objects)
        macro = RandomizationService.randomize_macro_info_dict(spec, rnd)
        characterbuilder.build_character(spec, macro, rnd, lambda level, msg: print("MPFB:", msg), discovery)
        new = [o for o in bpy.data.objects if o not in before]
        rig = next(o for o in new if o.type == "ARMATURE")
        walking = i % 3 != 2  # dos de cada tres caminan
        pose(rig, walking, rnd)
        recolor_clothes(new, rnd)
        coll = bpy.data.collections.new(f"persona.{i:02d}.{'camina' if walking else 'de pie'}")
        bpy.context.scene.collection.children.link(coll)
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
        rig.location.x = i * 1.2
        coll.instance_offset = (i * 1.2, 0, 0)
        print(f"persona {i}: {coll.name}, {len(new)} objetos")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=args.out, compress=True)
    print("guardado", args.out)


main()
