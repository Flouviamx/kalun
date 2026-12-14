"""El corte isométrico de un modelo: su planta en 3D, sin techo y amueblada, vista desde arriba con luz de día.

Los muros salen del plano redibujado (`src/assets/planos/<id>.svg`, de planos.py): cada rectángulo relleno sube
hasta la altura del corte y su cara de arriba va en el negro de los planos del sitio, así el corte se lee como la
planta que se levanta. Lo demás va a mano en `MODELS`, leído de la misma planta (en metros, con x a la derecha y
y hacia abajo, como el SVG): los pisos, los vidrios y barandales, y los muebles con su huella y hacia dónde miran.
Los materiales son los de los renders del arquitecto: porcelanato claro, cocina olivo con granito negro, nogal,
mármol y tela clara. Sale en PNG con fondo transparente y su sombra suave, para ponerlo sobre la tarjeta del sitio.

    blender -b -P render/corte.py -- --model t04 --out render/build/corte-t04.png
    blender -b -P render/corte.py -- --model t04 --preview          # rápido, para encuadrar

Usa los materiales y piezas de scene.py y las plantas de render/assets/ (de assets.py).
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene as S  # noqa: E402

ROOT = HERE.parent
CUT = 1.9  # la altura del corte de los muros (m): lo alto (closets, alacenas) llega hasta ahí
SLAB = 0.16  # el grueso de la losa que se ve en el borde
LEVEL = 3.15  # de piso a piso (N1 +2.95 … N6 +18.70)
FACING = {"down": 0.0, "right": 90.0, "up": 180.0, "left": -90.0}  # hacia dónde mira el frente, en el plano

# Cada modelo, leído de su planta (DEM-ARQ-110 a 115) en el marco del SVG: x a la derecha y y hacia abajo, en m.
# `floors`: (x0, y0, x1, y1, material); `glass`: (x0, y0, x1, y1, desde, hasta; None = hasta el corte) con su cancel; `rails`: barandales de
# vidrio; `walls`: muros bajos que el plano deja abiertos (el pretil bajo una ventana alta); `items`: (pieza, x0, x1,
# y0, y1, hacia dónde mira el frente).
MODELS = {
    "t04": {
        "floors": [
            (1.75, 0.30, 13.90, 8.475, "piso"),
            (13.90, 0.30, 14.70, 6.55, "exterior"),
            (0.30, 4.325, 1.75, 8.475, "exterior"),
        ],
        "glass": [
            (13.80, 0.45, 13.90, 4.25, 0.0, None),  # la sala al balcón
            (13.80, 4.55, 13.90, 6.45, 0.0, None),  # la recámara de la derecha a su balcón
            (1.75, 4.55, 1.85, 6.45, 0.0, None),  # la de la izquierda al suyo
            (4.625, 8.325, 5.225, 8.475, 0.0, None),  # las ventanas de ranura de las recámaras
            (10.425, 8.325, 11.025, 8.475, 0.0, None),
            (6.025, 8.325, 6.575, 8.475, 1.6, None),  # las de los baños, altas
            (9.075, 8.325, 9.625, 8.475, 1.6, None),
        ],
        "walls": [(6.025, 8.325, 6.575, 8.475, 1.6), (9.075, 8.325, 9.625, 8.475, 1.6)],
        "rails": [
            (14.62, 0.45, 14.66, 4.33),
            (14.62, 4.47, 14.66, 6.51),
            (13.90, 6.47, 14.66, 6.51),
            (0.34, 4.47, 0.38, 8.43),
            (0.34, 8.39, 1.75, 8.43),
        ],
        "door": (1.78, 3.27, 1.86, 4.23),  # la de la entrada, cerrada
        "items": [
            ("lavadora", 2.06, 2.74, 0.45, 1.25, "down"),
            ("lavadero", 2.82, 3.34, 0.45, 0.99, "down"),
            ("cocina", 1.85, 3.55, 2.55, 3.10, "up"),  # la barra del cuarto de lavado
            ("refrigerador", 3.76, 4.54, 0.47, 1.24, "down"),
            ("cocina", 4.60, 6.35, 0.45, 1.15, "down", {"tarja": (5.79, 0.78)}),
            ("alacena", 4.60, 6.35, 0.45, 0.80, "down"),
            ("isla", 3.70, 6.35, 2.55, 3.25, "down", {"parrilla": (5.0, 2.9)}),
            ("comedor", 8.22, 9.21, 1.37, 3.22, "down"),
            ("sofa", 10.49, 13.01, 0.97, 1.89, "down"),
            ("lampara", 10.0, 10.4, 1.1, 1.5, "down"),
            ("tapete", 10.70, 12.80, 2.05, 3.70, "down"),
            ("mesa-centro", 11.25, 12.25, 2.74, 3.24, "down"),
            ("mueble-tv", 10.90, 12.60, 3.88, 4.33, "up"),
            ("planta", 13.20, 13.70, 0.55, 1.05, "down"),
            ("planta-chica", 10.35, 10.8, 3.85, 4.3, "down"),
            ("cama", 2.83, 4.35, 6.29, 8.32, "up"),
            ("buro", 2.32, 2.77, 7.87, 8.32, "up"),
            ("buro", 4.40, 4.86, 7.87, 8.32, "up"),
            ("comoda", 2.74, 4.44, 4.47, 4.92, "down"),
            ("closet", 5.33, 5.875, 5.725, 8.325, "left"),
            ("cama", 11.30, 12.82, 6.29, 8.32, "up"),
            ("buro", 10.79, 11.25, 7.87, 8.32, "up"),
            ("buro", 12.88, 13.33, 7.87, 8.32, "up"),
            ("comoda", 11.21, 12.91, 4.50, 4.95, "down"),
            ("closet", 9.775, 10.32, 5.725, 8.325, "right"),
            ("lavabo", 7.15, 7.75, 5.72, 6.63, "left"),
            ("wc", 7.03, 7.75, 6.73, 7.29, "left"),
            ("regadera", 6.025, 7.75, 7.38, 8.325, "up"),
            ("lavabo", 7.90, 8.50, 5.72, 6.63, "right"),
            ("wc", 7.90, 8.62, 6.73, 7.29, "right"),
            ("regadera", 7.90, 9.625, 7.38, 8.325, "up"),
        ],
    },
    # El loft (DEM-ARQ-110): un solo espacio, con el balcón a la izquierda y el baño a la derecha.
    "t01": {
        "floors": [
            (1.10, 0.30, 13.25, 4.425, "piso"),
            (0.30, 0.30, 1.10, 2.40, "piso"),
            (0.30, 2.40, 1.10, 4.425, "exterior"),
        ],
        "glass": [
            (1.10, 2.40, 1.18, 4.275, 0.0, None),  # al balcón
            (8.55, 0.30, 9.55, 0.45, 1.05, None),  # sobre la tarja
            (11.45, 0.30, 11.90, 0.45, 1.6, None),  # la del baño, alta
        ],
        "walls": [(8.55, 0.30, 9.55, 0.45, 1.05), (11.45, 0.30, 11.90, 0.45, 1.6)],
        "rails": [(0.32, 2.40, 0.36, 4.275)],
        "door": (13.16, 3.29, 13.24, 4.26),
        "items": [
            ("closet", 0.45, 1.10, 0.45, 2.25, "right"),
            ("buro", 1.62, 2.08, 0.45, 0.91, "down"),
            ("cama", 2.13, 3.65, 0.45, 2.48, "down"),
            ("buro", 3.70, 4.16, 0.45, 0.91, "down"),
            ("closet", 4.40, 5.10, 0.45, 1.10, "down"),
            ("mueble-tv", 5.13, 7.025, 0.45, 1.10, "down"),
            ("tapete", 5.20, 7.35, 1.35, 2.75, "down"),
            ("mesa-centro", 5.72, 6.72, 1.57, 2.08, "down"),
            ("sofa", 5.03, 7.54, 2.57, 3.49, "up"),
            ("cocina", 7.325, 9.55, 0.45, 1.10, "down", {"tarja": (9.05, 0.78), "parrilla": (7.9, 0.78)}),
            ("alacena", 7.325, 8.55, 0.45, 0.80, "down"),
            ("refrigerador", 9.64, 10.41, 0.47, 1.24, "down"),
            ("despensa", 10.45, 11.30, 0.45, 1.34, "down"),
            ("comedor-4", 8.66, 9.66, 2.05, 3.05, 45),
            ("planta", 1.25, 1.75, 3.65, 4.15, "down"),
            ("regadera", 11.45, 13.10, 0.45, 1.40, "down"),
            ("wc", 12.37, 13.10, 1.57, 2.13, "left"),
            ("lavabo", 12.50, 13.10, 2.27, 3.13, "left"),
        ],
    },
    # 1 recámara (DEM-ARQ-111): la sala y el comedor a la izquierda, la cocina contra el baño y la recámara con
    # su balcón a la derecha.
    "t02": {
        "floors": [
            (0.30, 0.30, 12.45, 4.425, "piso"),
            (12.45, 0.30, 13.25, 2.40, "piso"),
            (12.45, 2.40, 13.25, 4.425, "exterior"),
        ],
        "glass": [
            (12.37, 2.40, 12.45, 4.275, 0.0, None),  # al balcón
            (3.45, 0.30, 4.45, 0.45, 0.9, None),  # la de la sala
            (7.63, 0.30, 8.18, 0.45, 1.6, None),  # la del baño, alta
        ],
        "walls": [(3.45, 0.30, 4.45, 0.45, 0.9), (7.63, 0.30, 8.18, 0.45, 1.6)],
        "rails": [(13.17, 2.40, 13.21, 4.275)],
        "door": (0.31, 3.27, 0.39, 4.26),
        "items": [
            ("sofa", 0.45, 1.36, 0.60, 3.12, "right"),
            ("tapete", 1.55, 2.75, 0.95, 2.75, "down"),
            ("mesa-centro", 1.81, 2.31, 1.29, 2.29, "right"),
            ("comedor-4", 3.47, 4.47, 1.295, 2.295, 45),
            ("planta", 4.70, 5.20, 0.55, 1.05, "down"),
            ("refrigerador", 5.40, 6.10, 0.46, 1.24, "left"),
            ("cocina", 5.60, 6.30, 1.30, 3.25, "left", {"tarja": (5.95, 1.76), "parrilla": (5.94, 2.80)}),
            ("regadera", 6.45, 8.175, 0.45, 1.40, "down"),
            ("wc", 6.47, 7.20, 1.57, 2.13, "right"),
            ("lavabo", 6.45, 7.05, 2.25, 3.10, "right"),
            ("closet", 8.325, 8.875, 0.45, 3.10, "right"),
            ("buro", 9.34, 9.80, 0.45, 0.91, "down"),
            ("cama", 9.85, 11.38, 0.45, 2.48, "down"),
            ("buro", 11.43, 11.88, 0.45, 0.91, "down"),
            ("sillon", 11.98, 12.58, 1.06, 1.66, "left"),
            ("closet", 12.65, 13.10, 0.45, 2.25, "left"),
            ("comoda", 9.76, 11.46, 3.85, 4.30, "up"),
        ],
    },
    # 2 recámaras con terraza (DEM-ARQ-112): el mismo reparto del de balcón, con la terraza a la izquierda.
    "t03": {
        "floors": [
            (4.05, 0.30, 16.20, 8.475, "piso"),
            (16.20, 0.30, 17.00, 6.55, "exterior"),
            (0.30, 4.325, 4.05, 8.475, "exterior"),
        ],
        "glass": [
            (16.10, 0.45, 16.20, 4.25, 0.0, None),
            (16.10, 4.55, 16.20, 6.45, 0.0, None),
            (4.05, 4.55, 4.15, 6.45, 0.0, None),  # la recámara a la terraza
            (6.925, 8.325, 7.525, 8.475, 0.0, None),
            (12.725, 8.325, 13.325, 8.475, 0.0, None),
            (8.325, 8.325, 8.875, 8.475, 1.6, None),
            (11.375, 8.325, 11.925, 8.475, 1.6, None),
        ],
        "walls": [(8.325, 8.325, 8.875, 8.475, 1.6), (11.375, 8.325, 11.925, 8.475, 1.6)],
        "rails": [
            (16.92, 0.45, 16.96, 4.33),
            (16.92, 4.47, 16.96, 6.51),
            (16.20, 6.47, 16.96, 6.51),
            (0.45, 8.39, 4.05, 8.43),
        ],
        "door": (4.08, 3.27, 4.16, 4.23),
        "items": [
            ("lavadora", 4.36, 5.04, 0.45, 1.25, "down"),
            ("lavadero", 5.12, 5.64, 0.45, 0.99, "down"),
            ("cocina", 4.15, 5.80, 2.55, 3.10, "up"),
            ("refrigerador", 6.01, 6.79, 0.47, 1.24, "down"),
            ("cocina", 6.85, 8.65, 0.45, 1.15, "down", {"tarja": (8.09, 0.78)}),
            ("alacena", 6.85, 8.65, 0.45, 0.80, "down"),
            ("isla", 5.95, 8.65, 2.55, 3.25, "down", {"parrilla": (7.3, 2.9)}),
            ("comedor", 10.33, 11.33, 1.37, 3.22, "down"),
            ("sofa", 12.84, 15.36, 0.97, 1.89, "down"),
            ("tapete", 13.05, 15.15, 2.05, 3.70, "down"),
            ("mesa-centro", 13.60, 14.60, 2.74, 3.24, "down"),
            ("mueble-tv", 13.25, 14.95, 3.88, 4.33, "up"),
            ("planta", 15.55, 16.05, 0.55, 1.05, "down"),
            ("cama", 5.13, 6.65, 6.29, 8.32, "up"),
            ("buro", 4.62, 5.08, 7.87, 8.32, "up"),
            ("buro", 6.70, 7.16, 7.87, 8.32, "up"),
            ("comoda", 5.04, 6.74, 4.47, 4.92, "down"),
            ("closet", 7.63, 8.175, 5.725, 8.325, "left"),
            ("lavabo", 9.47, 10.05, 5.72, 6.55, "left"),
            ("wc", 9.33, 10.05, 6.68, 7.24, "left"),
            ("regadera", 8.325, 10.05, 7.38, 8.325, "up"),
            ("lavabo", 10.20, 10.78, 5.72, 6.55, "right"),
            ("wc", 10.20, 10.92, 6.68, 7.24, "right"),
            ("regadera", 10.20, 11.925, 7.38, 8.325, "up"),
            ("closet", 12.075, 12.63, 5.725, 8.325, "right"),
            ("cama", 13.60, 15.13, 6.29, 8.32, "up"),
            ("buro", 13.09, 13.55, 7.87, 8.32, "up"),
            ("buro", 15.18, 15.63, 7.87, 8.32, "up"),
            ("comoda", 13.51, 15.21, 4.47, 4.92, "down"),
            ("sillon-terraza", 2.93, 3.49, 7.465, 8.215, -123),  # mira hacia la terraza, de espaldas a la recámara
            ("mesa-lateral", 3.375, 3.825, 7.155, 7.605, "down"),
            ("planta", 0.65, 1.15, 4.65, 5.15, "down"),
        ],
    },
    # El penthouse, nivel 5 (DEM-ARQ-114), en el marco que comparte con el 6; `frame` encuadra solo su planta. La escalera es la de la lámina: 18 peraltes de 17.5 cm, el primer tramo
    # desde la sala y el segundo, después del descanso, sube al 6 (lo que pasa del corte sale cortado, en negro). La
    # cocina en línea con su isla y tres bancos; la sala y el comedor redondo bajo la doble altura; la recámara
    # principal con su vestidor y su baño. La alberca es elevada: la terraza y la alberca tienen el mismo N.P.T. y
    # sus seis escalones suben a la caja de concreto, como en el render del arquitecto; la jardinera va contra el
    # barandal.
    "ph-pb": {
        "frame": (6.35, 0.30, 19.80, 13.88),
        "floors": [
            (6.35, 0.30, 15.15, 9.88, "piso"),
            (6.35, 9.73, 18.50, 13.88, "piso"),
            (15.15, 1.73, 19.30, 9.73, "exterior"),
            (18.50, 9.73, 19.80, 13.88, "exterior"),
        ],
        "cut_walls": [(6.37, 4.15, 6.55, 8.15)],  # el muro del pasillo del edificio: la lámina no lo rellena
        "glass": [
            (15.05, 2.03, 15.15, 9.73, 0.0, None),  # el ventanal de la sala a la terraza
            (18.40, 9.95, 18.50, 13.58, 0.0, None),  # la recámara a su balcón
            (6.35, 12.18, 6.45, 13.18, 1.6, None),  # la del baño, alta
        ],
        "walls": [(6.35, 12.18, 6.45, 13.18, 1.6)],
        "rails": [(19.20, 1.80, 19.24, 9.73), (15.15, 1.78, 19.24, 1.82), (19.73, 9.88, 19.77, 13.73)],
        "door": (6.38, 8.20, 6.48, 9.68),  # la de la entrada, cerrada
        # (x donde arranca, hacia dónde, y0, y1, número del primer peralte, cuántas huellas, peralte, huella, material)
        "stairs": [
            (13.75, -1, 0.45, 1.73, 1, 8, 0.175, 0.30, "piso"),
            (10.15, -1, 0.45, 1.73, 10, 8, 0.175, 0.30, "piso"),
            (15.70, 1, 2.03, 2.63, 1, 4, 0.18, 0.30, "exterior"),
        ],
        "landings": [(10.15, 0.45, 11.35, 1.73, 9 * 0.175)],
        "pool": {"box": (16.90, 1.82, 18.80, 9.65), "water": (17.20, 4.43, 18.70, 9.35), "top": 0.9, "steps": 4,
                 "planter": (18.80, 1.82, 19.18, 9.65)},
        "items": [
            ("lavadero", 6.55, 7.09, 2.33, 2.85, "right"),
            ("lavadora", 6.55, 7.35, 3.05, 3.73, "right"),
            ("refrigerador", 8.25, 9.03, 2.94, 3.71, "right"),
            ("cocina", 8.25, 8.95, 3.85, 8.15, "right", {"tarja": (8.6, 6.0)}),
            ("alacena", 8.25, 8.60, 3.85, 8.15, "right"),
            ("isla", 9.95, 10.65, 3.85, 8.15, "left", {"parrilla": (10.29, 4.70)}),
            ("banco", 10.70, 11.16, 5.61, 6.07, "left"),
            ("banco", 10.70, 11.16, 6.40, 6.86, "left"),
            ("banco", 10.70, 11.16, 7.24, 7.70, "left"),
            ("sofa", 11.52, 13.55, 2.03, 2.82, "down"),
            ("tapete", 11.45, 14.05, 2.95, 4.75, "down"),
            ("mesa-redonda", 12.45, 13.05, 3.27, 3.87, "down"),
            ("sillon", 11.48, 12.18, 4.015, 4.715, 135),
            ("sillon", 13.33, 14.03, 4.015, 4.715, -135),
            ("comedor-redondo", 12.28, 13.68, 6.40, 7.80, "down"),
            ("wc", 6.55, 7.45, 4.45, 5.01, "right"),
            ("lavabo", 6.55, 7.15, 5.33, 6.53, "right"),
            ("closet", 6.55, 7.10, 6.70, 8.15, "right"),
            ("regadera", 6.50, 8.15, 9.88, 11.12, "down"),
            ("wc", 6.50, 7.40, 11.54, 12.10, "right"),
            ("lavabo", 6.60, 8.15, 13.18, 13.73, "up"),
            ("closet", 8.30, 8.90, 9.88, 12.18, "right"),
            ("closet", 8.90, 11.75, 9.88, 10.45, "down"),
            ("closet", 11.75, 12.35, 9.88, 12.18, "left"),
            ("closet", 8.25, 12.37, 13.18, 13.73, "up"),
            ("isla-vestidor", 9.70, 10.95, 11.25, 12.18, "down"),
            ("closet", 12.50, 13.52, 11.03, 11.58, "down"),
            ("closet", 12.50, 13.52, 13.18, 13.73, "up"),
            ("cama", 15.07, 17.00, 11.70, 13.73, "up"),
            ("buro", 14.56, 15.02, 13.27, 13.73, "up"),
            ("buro", 17.05, 17.51, 13.27, 13.73, "up"),
            ("mueble-tv", 15.19, 16.89, 9.88, 10.33, "down"),
            # en la cabecera de la alberca, sobre la caja
            ("mesa-lateral", 17.00, 17.44, 2.48, 2.92, "down", {"z": 0.9}),
            ("sillon-terraza", 17.47, 18.03, 2.685, 3.415, -35, {"z": 0.9}),
        ],
    },
    # El penthouse, nivel 6 (DEM-ARQ-115), cortado encima del 5 (`below`, con sus muros de piso a techo): el piso del 6
    # se abre en la doble altura sobre la sala, en el cubo de la escalera y sobre la terraza, y por ahí se ve el 5. La
    # sala de TV con su sala esquinera, el cuarto de blancos, las dos recámaras con su baño y el baño largo de la
    # recámara 02. Lo que el 6 tiene encima del resto del edificio (ese baño y el cuarto de blancos) descansa en un
    # bloque liso (`mass`). La lámina no rellena algunos tramos de muro entre ventanas (`cut_walls`) y uno lo achura en
    # piezas encimadas, que en el render salen en rayas: ese se levanta como un solo bloque (`solid`).
    "ph-pa": {
        "below": "ph-pb",
        "frame": (0.30, 0.30, 19.80, 13.88),
        "floors": [
            (6.55, 0.30, 7.75, 1.88, "piso"),
            (6.55, 1.73, 11.09, 9.88, "piso"),
            (11.09, 8.52, 15.15, 9.88, "piso"),
            (4.90, 5.25, 6.55, 9.88, "piso"),
            (4.90, 9.73, 18.50, 13.88, "piso"),
            (0.30, 11.84, 5.05, 13.78, "piso"),
            (18.50, 9.73, 19.80, 13.88, "exterior"),
        ],
        "mass": [(0.30, 11.84, 6.35, 13.88), (4.90, 5.25, 6.35, 11.84)],
        "solid": [(0.30, 13.63, 6.35, 13.88)],  # el muro del baño, que la lámina achura en piezas encimadas
        "cut_walls": [(9.82, 13.72, 10.63, 13.88), (14.22, 13.72, 15.03, 13.88), (12.28, 13.72, 12.58, 13.88)],
        "glass": [
            (6.53, 0.45, 6.57, 5.19, 0.0, None),  # la sala de TV al patio del edificio
            (6.55, 0.30, 7.75, 0.45, 0.0, None),  # la ventana donde llega la escalera
            (10.15, 0.30, 11.35, 0.45, -SLAB, None),  # la del descanso
            (15.05, 2.02, 15.15, 9.72, 0.0, None),  # el ventanal de la doble altura
            (18.40, 9.95, 18.50, 13.57, 0.0, None),  # la recámara 01 a su balcón
            (9.22, 13.72, 9.82, 13.88, 0.0, None),  # las ventanas de ranura de las recámaras
            (15.03, 13.72, 15.63, 13.88, 0.0, None),
            (10.63, 13.72, 11.18, 13.88, 1.6, None),  # las de los baños, altas
            (13.68, 13.72, 14.22, 13.88, 1.6, None),
        ],
        "walls": [(10.63, 13.72, 11.18, 13.88, 1.6), (13.68, 13.72, 14.22, 13.88, 1.6)],
        "rails": [(11.09, 1.88, 11.13, 8.52), (11.09, 8.48, 15.05, 8.52), (19.73, 9.88, 19.77, 13.72)],
        "items": [
            ("consola", 7.75, 11.05, 1.88, 2.48, "down"),
            ("sofa-l", 7.96, 9.93, 3.75, 7.00, "left"),
            ("mesa-centro", 7.78, 8.49, 5.17, 6.52, "left"),
            ("puf", 8.08, 8.60, 7.45, 7.97, 45),
            ("mueble-tv", 6.55, 6.95, 3.76, 7.81, "right"),
            ("closet", 5.05, 5.45, 5.40, 9.73, "right"),  # el cuarto de blancos
            ("closet", 5.45, 6.35, 5.40, 6.00, "down"),
            ("escritorio", 5.05, 5.65, 9.88, 11.85, "right"),
            ("silla-escritorio", 5.68, 6.20, 10.55, 11.07, "left"),
            ("cama", 7.16, 9.09, 11.69, 13.72, "up"),
            ("buro", 6.65, 7.11, 13.27, 13.72, "up"),
            ("buro", 9.14, 9.60, 13.27, 13.72, "up"),
            ("mueble-tv", 7.27, 8.97, 9.88, 10.32, "down"),
            ("closet", 9.93, 10.47, 11.10, 13.72, "left"),
            ("regadera", 0.45, 1.50, 12.00, 13.63, "right"),
            ("wc", 2.09, 2.66, 12.00, 12.90, "down"),
            ("lavabo", 3.20, 4.90, 12.00, 12.60, "down"),
            ("lavabo", 11.75, 12.35, 11.13, 11.97, "left"),
            ("wc", 11.45, 12.35, 12.08, 12.64, "left"),
            ("regadera", 10.62, 12.35, 12.78, 13.72, "up"),
            ("lavabo", 12.50, 13.10, 11.13, 11.97, "right"),
            ("wc", 12.50, 13.40, 12.08, 12.64, "right"),
            ("regadera", 12.50, 14.22, 12.78, 13.72, "up"),
            ("cama", 15.90, 17.43, 11.69, 13.72, "up"),
            ("buro", 15.39, 15.85, 13.27, 13.72, "up"),
            ("buro", 17.48, 17.93, 13.27, 13.72, "up"),
            ("mueble-tv", 15.81, 17.51, 9.88, 10.32, "down"),
            ("closet", 14.37, 14.93, 11.05, 13.72, "right"),
        ],
    },
}


# ---------------------------------------------------------------------------------------------------------- materiales


def porcelain(name: str, light, dark, grout, tile: float, rough: float):
    """Porcelanato en placas de `tile` m con su junta fina y apenas variación entre placas."""
    mat, nt, bsdf = S._nodes(name)
    n, links = nt.nodes, nt.links
    coord = n.new("ShaderNodeTexCoord")
    brick = n.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = tile
    brick.inputs["Row Height"].default_value = tile
    brick.inputs["Mortar Size"].default_value = 0.0025
    brick.inputs["Mortar Smooth"].default_value = 0.2
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Color1"].default_value = (*light, 1)
    brick.inputs["Color2"].default_value = (*dark, 1)
    brick.inputs["Mortar"].default_value = (*grout, 1)
    links.new(coord.outputs["Object"], brick.inputs["Vector"])
    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.002
    bump.invert = True
    links.new(brick.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def granite(name: str):
    """El granito negro de la cocina: casi negro, pulido, con grano fino."""
    mat, nt, bsdf = S._nodes(name)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 260.0
    noise.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.55
    ramp.color_ramp.elements[0].color = (0.012, 0.012, 0.012, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.09, 0.085, 0.08, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.18
    return mat


def materials() -> dict[str, bpy.types.Material]:
    return {
        # El aplanado blanco cálido de los renders del arquitecto (el gris de antes apagaba el corte).
        "muro": S.flat("muro", (0.8, 0.775, 0.735), rough=0.9),
        # El corte de muros y losa: el negro de los planos del sitio (#1d1d1a).
        "corte": S.flat("corte", (0.012, 0.012, 0.011), rough=0.85),
        "piso": porcelain("porcelanato", (0.72, 0.65, 0.54), (0.69, 0.62, 0.52), (0.55, 0.5, 0.43), 0.6, 0.28),
        "exterior": porcelain("exterior", (0.56, 0.5, 0.42), (0.54, 0.48, 0.4), (0.42, 0.38, 0.33), 0.6, 0.6),
        "olivo": S.flat("olivo", (0.135, 0.13, 0.08), rough=0.5),
        "granito": granite("granito"),
        "acero": S.flat("acero", (0.6, 0.585, 0.56), rough=0.4, metallic=1.0),
        "nogal": S.teak_material(),
        # Mármol blanco: la veta de la textura sobre un blanco parejo (sola, la textura sale beige).
        "marmol": S.textured("mármol", "marble_01", 1.4, rough_mul=0.4, base=(0.82, 0.81, 0.79), detail=0.35),
        "tela": S.flat("tela clara", (0.56, 0.53, 0.48), rough=0.95),
        "cojin": S.flat("cojín", (0.2, 0.16, 0.12), rough=0.95),
        "lino": S.flat("lino", (0.8, 0.79, 0.77), rough=0.95),
        "edredon": S.flat("edredón", (0.5, 0.48, 0.45), rough=0.95),
        "cabecera": S.flat("cabecera", (0.3, 0.26, 0.22), rough=0.95),
        "manta": S.flat("manta", (0.12, 0.105, 0.09), rough=0.95),
        "tapete": S.flat("tapete", (0.5, 0.46, 0.4), rough=1.0),
        "negro": S.flat("negro", (0.02, 0.02, 0.02), rough=0.35, metallic=0.6),
        "pantalla": S.flat("pantalla", (0.01, 0.01, 0.012), rough=0.08),
        "ceramica": S.flat("cerámica", (0.84, 0.84, 0.83), rough=0.08),
        "vidrio": S.glass("vidrio corte"),
        "espejo": S.flat("espejo", (0.9, 0.9, 0.9), rough=0.02, metallic=1.0),
        "cancel": S.flat("cancel", (0.03, 0.03, 0.03), rough=0.4, metallic=0.7),
        "maceta": S.flat("maceta", (0.42, 0.36, 0.3), rough=0.8),
        "laton": S.flat("latón", (0.62, 0.47, 0.25), rough=0.3, metallic=1.0),
        "barro": S.flat("barro", (0.24, 0.16, 0.11), rough=0.7),
        "chukum": S.flat("chukum", (0.66, 0.62, 0.55), rough=0.9),
        "mosaico": S.mosaic("mosaico corte"),
        "agua": S.water("agua corte"),
        "tierra": S.flat("tierra", (0.05, 0.04, 0.03), rough=1.0),
        "gris": S.flat("tela gris", (0.16, 0.16, 0.165), rough=0.95),
        "libro": S.flat("libro", (0.36, 0.3, 0.24), rough=0.9),
    }


# ------------------------------------------------------------------------------------------------------------ armado


class Kit:
    """Junta la geometría por material y por qué tan suave es su canto: al final, un objeto por par, con su bisel."""

    def __init__(self, H: float, mats):
        self.H = H
        self.mats = mats
        self.bms: dict[tuple[str, float], bmesh.types.BMesh] = {}
        self.no_shadow: set[str] = {"vidrio", "agua"}

    def bm(self, mat: str, bevel: float) -> bmesh.types.BMesh:
        return self.bms.setdefault((mat, bevel), bmesh.new())

    def world(self, x: float, y: float) -> Vector:
        """Del plano (x a la derecha, y hacia abajo) al mundo (y hacia arriba)."""
        return Vector((x, self.H - y, 0.0))

    def box(self, m: Matrix, center, size, mat: str, bevel: float = 0.004) -> None:
        bm = self.bm(mat, bevel)
        geom = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=geom["verts"])
        bmesh.ops.translate(bm, vec=center, verts=geom["verts"])
        bmesh.ops.transform(bm, matrix=m, verts=geom["verts"])

    def cyl(self, m: Matrix, center, r: float, h: float, mat: str, r2: float | None = None, bevel: float = 0.0,
            sides: int = 32) -> None:
        bm = self.bm(mat, bevel)
        geom = bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r if r2 is None else r2,
                                     depth=h)
        bmesh.ops.translate(bm, vec=Vector(center) + Vector((0, 0, h / 2)), verts=geom["verts"])
        bmesh.ops.transform(bm, matrix=m, verts=geom["verts"])

    def finish(self) -> None:
        for (mat, bevel), bm in self.bms.items():
            me = bpy.data.meshes.new(f"{mat}.{bevel}")
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(me.name, me)
            ob.data.materials.append(self.mats[mat])
            if bevel:
                mod = ob.modifiers.new("canto", "BEVEL")
                mod.width = bevel
                mod.segments = 4 if bevel >= 0.02 else 2
                mod.limit_method = "ANGLE"
                mod.angle_limit = math.radians(40)
                mod.harden_normals = True
                for poly in me.polygons:
                    poly.use_smooth = True
            if mat in self.no_shadow:
                # El vidrio no tapa el sol (sin cáusticas, Cycles lo vuelve sombra dura).
                ob.visible_shadow = False
            bpy.context.scene.collection.objects.link(ob)


def placement(kit: Kit, x0, x1, y0, y1, facing):
    """La matriz de una pieza puesta en su huella del plano y su ancho y fondo locales (el frente mira a -y local).
    `facing` es una de las cuatro direcciones o un giro en grados: entonces la huella es la de la pieza antes de
    girarla, con su centro donde la pone la lámina (la mesa a 45° del loft, el sillón de la terraza)."""
    c = kit.world((x0 + x1) / 2, (y0 + y1) / 2)
    if isinstance(facing, (int, float)):
        rot = facing
        w, d = x1 - x0, y1 - y0
    else:
        rot = FACING[facing]
        w, d = (x1 - x0, y1 - y0) if facing in ("down", "up") else (y1 - y0, x1 - x0)
    return Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot), 4, "Z"), w, d


# ------------------------------------------------------------------------------------------------------------- piezas
# Cada pieza se arma en su sistema: centro de la huella en el origen, x a lo ancho, y al fondo (el frente en -y) y z
# desde el piso.


def p_cama(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.14), (w, d, 0.28), "nogal")  # base
    k.box(m, (0, -0.02, 0.37), (w - 0.06, d - 0.1, 0.2), "lino", 0.05)  # colchón
    # El edredón cae por los lados y los pies, y se dobla bajo las almohadas.
    k.box(m, (0, -0.22, 0.4), (w + 0.03, d - 0.42, 0.2), "edredon", 0.045)
    k.box(m, (0, d / 2 - 0.62, 0.5), (w - 0.02, 0.16, 0.05), "lino", 0.025)  # el doblez de la sábana
    k.box(m, (0, -d / 2 + 0.36, 0.45), (w + 0.05, 0.5, 0.16), "manta", 0.035)  # la manta a los pies
    for s in (-1, 1):
        k.box(m, (s * w / 4.2, d / 2 - 0.3, 0.56), (w / 2 - 0.1, 0.4, 0.17), "lino", 0.08)  # almohadas
    k.box(m, (0, d / 2 - 0.04, 0.55), (w + 0.1, 0.08, 1.1), "cabecera", 0.02)  # cabecera
    for s in (-1, 1):  # dos cojines delante de las almohadas
        k.box(m, (s * 0.2, d / 2 - 0.5, 0.6), (0.4, 0.12, 0.3), "cojin", 0.05)
    k.box(m, (0, -0.35, 0.006), (w + 0.9, d - 0.2, 0.012), "tapete", 0.004)  # el tapete asoma por los lados y al pie


def p_buro(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.27), (w, d, 0.5), "nogal")
    k.cyl(m, (0.04, 0.05, 0.52), 0.06, 0.18, "ceramica")
    k.cyl(m, (0.04, 0.05, 0.7), 0.13, 0.17, "lino", r2=0.1)


def p_comoda(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.38), (w, d, 0.76), "nogal")
    fronts(k, m, w, -d / 2, 0.02, 0.76, drawer=0.5)
    k.box(m, (0, -d / 2 - 0.002, 0.26), (w, 0.006, 0.005), "corte", 0.0)
    k.box(m, (0, 0.08, 0.76 + 0.32), (1.0, 0.04, 0.6), "pantalla")


def p_closet(k: Kit, m, w, d):
    k.box(m, (0, 0, (CUT - 0.05) / 2), (w, d, CUT - 0.05), "nogal")
    n = round(w / 0.6)
    for i in range(1, n):
        x = -w / 2 + i * w / n
        k.box(m, (x, -d / 2, (CUT - 0.05) / 2), (0.006, 0.01, CUT - 0.05), "corte")
        if i % 2:  # las puertas abren de dos en dos: una jaladera a cada lado de la junta del par
            for s in (-1, 1):
                k.box(m, (x + s * 0.04, -d / 2 - 0.012, 1.0), (0.014, 0.016, 0.5), "laton", 0.002)


def p_sofa(k: Kit, m, w, d):
    k.box(m, (0, 0.02, 0.22), (w, d - 0.04, 0.3), "tela", 0.03)  # base
    k.box(m, (0, d / 2 - 0.12, 0.5), (w, 0.24, 0.5), "tela", 0.06)  # respaldo
    for s in (-1, 1):
        k.box(m, (s * (w / 2 - 0.1), 0, 0.42), (0.2, d, 0.38), "tela", 0.05)  # brazos
    n = 3
    seat = (w - 0.4) / n
    for i in range(n):
        x = -w / 2 + 0.2 + seat * (i + 0.5)
        k.box(m, (x, -0.08, 0.43), (seat - 0.02, d - 0.36, 0.14), "tela", 0.05)
        k.box(m, (x, d / 2 - 0.3, 0.66), (seat - 0.04, 0.16, 0.36), "tela", 0.07)
    for s, c in ((-1, "cojin"), (1, "manta")):
        k.box(m, (s * (w / 2 - 0.42), d / 2 - 0.42, 0.62), (0.4, 0.13, 0.34), c, 0.06)


def p_mesa_centro(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.37), (w, d, 0.04), "marmol")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(m, (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), 0.175), (0.025, 0.025, 0.35), "negro")
    books(k, m, -0.18, 0.02, 0.39)
    vase(k, m, 0.2, 0.04, 0.39, 0.06, 0.2)


def p_mueble_tv(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.24), (w, d, 0.4), "nogal")
    k.box(m, (0, 0.12, 0.44 + 0.36), (1.25, 0.04, 0.72), "pantalla")
    if w > 1.6:
        books(k, m, -w / 2 + 0.17, -0.02, 0.44)
        vase(k, m, w / 2 - 0.12, 0.0, 0.44, 0.07, 0.28)


def books(k: Kit, m, x, y, z):
    """Tres libros apilados, cada uno un poco girado."""
    for i, (mat, w, d) in enumerate((("libro", 0.26, 0.2), ("lino", 0.24, 0.18), ("cabecera", 0.2, 0.15))):
        bm = m @ Matrix.Translation((x, y, z + 0.018 + i * 0.036)) @ Matrix.Rotation(math.radians(6 * i - 4), 4, "Z")
        k.box(bm, (0, 0, 0), (w, d, 0.034), mat, 0.003)


def vase(k: Kit, m, x, y, z, r, h, mat="ceramica"):
    """Un florero con boca angosta, de cerámica clara o de barro."""
    k.cyl(m, (x, y, z), r * 0.7, h * 0.15, mat, r2=r, bevel=0.0)
    k.cyl(m, (x, y, z + h * 0.15), r, h * 0.6, mat, r2=r * 0.55)
    k.cyl(m, (x, y, z + h * 0.75), r * 0.32, h * 0.25, mat)


def p_tapete(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.006), (w, d, 0.012), "tapete", 0.004)


def p_comedor(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.74), (w, d, 0.03), "marmol", 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(m, (sx * (w / 2 - 0.08), sy * (d / 2 - 0.12), 0.365), (0.04, 0.04, 0.73), "negro")
    vase(k, m, 0, 0, 0.755, 0.08, 0.26, "barro")  # el centro de mesa
    # Seis sillas: una en cada cabecera y dos por lado (el frente de cada silla mira a la mesa).
    chairs = [((0, -d / 2 - 0.2), 180), ((0, d / 2 + 0.2), 0)]
    chairs += [((s * (w / 2 + 0.2), y), 90 if s < 0 else -90) for s in (-1, 1) for y in (-0.45, 0.45)]
    for (x, y), rot in chairs:
        cm = m @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
        p_silla(k, cm)


def p_silla(k: Kit, m):
    k.box(m, (0, 0, 0.46), (0.44, 0.44, 0.06), "pantalla", 0.02)
    k.box(m, (0, 0.2, 0.68), (0.42, 0.05, 0.38), "pantalla", 0.02)  # respaldo, atrás
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(m, (sx * 0.18, sy * 0.18, 0.215), (0.02, 0.02, 0.43), "negro")


def fronts(k: Kit, m, w, y, z0, z1, drawer=None, pulls=True):
    """El frente de un mueble en y local: una junta cada ~60 cm, la línea del cajón y una jaladera de latón por
    puerta (en el cajón si lo hay)."""
    n = max(1, round(w / 0.6))
    step = w / n
    for i in range(1, n):
        k.box(m, (-w / 2 + i * step, y - 0.002, (z0 + z1) / 2), (0.005, 0.006, z1 - z0), "corte", 0.0)
    if drawer:
        k.box(m, (0, y - 0.002, drawer), (w, 0.006, 0.005), "corte", 0.0)
    if pulls:
        z = (drawer + z1) / 2 if drawer else z1 - 0.08
        for i in range(n):
            k.box(m, (-w / 2 + (i + 0.5) * step, y - 0.012, z), (min(0.28, step * 0.45), 0.014, 0.012), "laton", 0.002)


def base_cabinet(k: Kit, m, w, d, y0=0.01):
    """Gabinete bajo olivo con su zoclo remetido y su frente; regresa la y del frente."""
    k.box(m, (0, y0 + 0.04, 0.05), (w, d - 0.14, 0.1), "corte", 0.0)  # zoclo
    k.box(m, (0, y0, 0.48), (w, d - 0.06, 0.76), "olivo")
    front = y0 - (d - 0.06) / 2
    fronts(k, m, w, front, 0.1, 0.86, drawer=0.7)
    return front


def oven(k: Kit, m, x, front):
    """El horno bajo la parrilla: un frente de vidrio negro con su jaladera."""
    k.box(m, (x, front - 0.004, 0.38), (0.58, 0.008, 0.56), "pantalla", 0.0)
    k.box(m, (x, front - 0.02, 0.62), (0.46, 0.016, 0.014), "acero", 0.002)


def p_cocina(k: Kit, m, w, d, tarja=None, parrilla=None):
    """Cubierta de granito sobre gabinetes olivo; la tarja y la parrilla van donde las pone la lámina (x local)."""
    front = base_cabinet(k, m, w, d)
    k.box(m, (0, 0, 0.88), (w, d, 0.04), "granito")
    if tarja is not None:
        k.box(m, (tarja, 0.0, 0.89), (0.5, 0.38, 0.02), "acero")
        k.cyl(m, (tarja, 0.24, 0.9), 0.015, 0.28, "acero")
        k.box(m, (tarja, 0.17, 1.17), (0.025, 0.16, 0.025), "acero")  # el cuello de la llave
    if parrilla is not None:
        k.box(m, (parrilla, 0.0, 0.902), (0.6, 0.5, 0.006), "pantalla")
        oven(k, m, parrilla, front)


def p_alacena(k: Kit, m, w, d):
    z0, z1 = 1.4, CUT - 0.05
    k.box(m, (0, 0, (z0 + z1) / 2), (w, d, z1 - z0), "olivo")
    fronts(k, m, w, -d / 2, z0, z1, pulls=False)


def p_isla(k: Kit, m, w, d, parrilla=None):
    front = base_cabinet(k, m, w - 0.04, d, y0=0.0)
    k.box(m, (0, 0, 0.88), (w, d, 0.04), "granito")
    if parrilla is not None:
        k.box(m, (parrilla, 0.0, 0.902), (0.6, 0.5, 0.006), "pantalla")
        oven(k, m, parrilla, front)


def p_comedor4(k: Kit, m, w, d):
    """Mesa cuadrada de mármol (la huella es la mesa) con una silla por lado; el loft y 1 recámara la ponen a 45°."""
    t = w
    k.box(m, (0, 0, 0.74), (t, t, 0.03), "marmol", 0.006)
    k.cyl(m, (0, 0, 0.0), 0.05, 0.73, "negro")
    k.cyl(m, (0, 0, 0.0), 0.25, 0.02, "negro")
    vase(k, m, 0, 0, 0.755, 0.07, 0.22, "barro")
    for rot in (0, 90, 180, 270):
        cm = m @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Translation((0, -t / 2 - 0.2, 0))
        p_silla(k, cm @ Matrix.Rotation(math.radians(180), 4, "Z"))


def p_despensa(k: Kit, m, w, d):
    k.box(m, (0, 0, (CUT - 0.05) / 2), (w, d, CUT - 0.05), "olivo")
    k.box(m, (0, -d / 2, (CUT - 0.05) / 2), (0.006, 0.01, CUT - 0.1), "corte")
    for s in (-1, 1):
        k.box(m, (s * 0.04, -d / 2 - 0.012, 1.05), (0.014, 0.016, 0.45), "laton", 0.002)


def p_sillon(k: Kit, m, w, d):
    """Sillón tapizado de recámara: base, respaldo curvo de cajas y cojín."""
    k.box(m, (0, 0.02, 0.2), (w, d - 0.04, 0.26), "cabecera", 0.04)
    k.box(m, (0, d / 2 - 0.08, 0.45), (w, 0.16, 0.5), "cabecera", 0.05)
    for s in (-1, 1):
        k.box(m, (s * (w / 2 - 0.06), 0.02, 0.38), (0.12, d - 0.04, 0.3), "cabecera", 0.04)
    k.box(m, (0, -0.04, 0.37), (w - 0.2, d - 0.24, 0.1), "lino", 0.04)


def p_sillon_terraza(k: Kit, m, w, d):
    """Sillón de terraza: los costados de nogal hacen de brazos, con asiento y respaldo de cojín claro."""
    for s in (-1, 1):
        k.box(m, (s * (w / 2 - 0.025), 0, 0.29), (0.05, d, 0.58), "nogal", 0.008)
    k.box(m, (0, 0.02, 0.27), (w - 0.1, d - 0.08, 0.04), "nogal")
    k.box(m, (0, d / 2 - 0.025, 0.36), (w - 0.1, 0.05, 0.56), "nogal")
    k.box(m, (0, -0.06, 0.35), (w - 0.12, d - 0.2, 0.12), "lino", 0.04)
    k.box(m, (0, d / 2 - 0.12, 0.58), (w - 0.12, 0.14, 0.42), "lino", 0.05)


def p_mesa_lateral(k: Kit, m, w, d):
    k.cyl(m, (0, 0, 0.0), 0.025, 0.45, "negro")
    k.cyl(m, (0, 0, 0.45), w / 2, 0.025, "nogal", bevel=0.004)


def p_lampara(k: Kit, m, w, d):
    """Lámpara de pie: base de mármol, poste negro y pantalla de lino."""
    k.cyl(m, (0, 0, 0), 0.14, 0.025, "marmol", bevel=0.004)
    k.cyl(m, (0, 0, 0.025), 0.012, 1.3, "negro")
    k.cyl(m, (0, 0, 1.28), 0.2, 0.3, "lino", r2=0.17)


def p_banco(k: Kit, m, w, d):
    """Banco alto de barra: asiento redondo tapizado sobre un pie negro."""
    k.cyl(m, (0, 0, 0.0), 0.16, 0.015, "negro")
    k.cyl(m, (0, 0, 0.015), 0.022, 0.6, "negro")
    k.cyl(m, (0, 0, 0.6), 0.19, 0.07, "cabecera", bevel=0.012)


def p_mesa_redonda(k: Kit, m, w, d):
    """Mesa de centro redonda: cubierta de mármol sobre un pie de nogal, con libros."""
    k.cyl(m, (0, 0, 0.0), w * 0.28, 0.34, "nogal", bevel=0.004)
    k.cyl(m, (0, 0, 0.34), w / 2, 0.03, "marmol", bevel=0.004, sides=48)
    books(k, m, -0.06, 0.02, 0.37)


def p_comedor_redondo(k: Kit, m, w, d):
    """Mesa redonda de mármol con pie negro y seis sillas alrededor (la huella es la cubierta), con un frutero de barro."""
    r = w / 2
    k.cyl(m, (0, 0, 0.0), 0.3, 0.03, "negro")
    k.cyl(m, (0, 0, 0.03), 0.06, 0.71, "negro")
    k.cyl(m, (0, 0, 0.74), r, 0.03, "marmol", bevel=0.006, sides=64)
    k.cyl(m, (0, 0, 0.77), 0.12, 0.07, "barro", r2=0.2)
    for i in range(6):
        cm = m @ Matrix.Rotation(math.radians(60 * i), 4, "Z") @ Matrix.Translation((0, -(r + 0.12), 0))
        p_silla(k, cm @ Matrix.Rotation(math.radians(180), 4, "Z"))


def p_isla_vestidor(k: Kit, m, w, d):
    """La isla del vestidor: cajonera de nogal con cubierta de mármol y cajones por los dos lados."""
    k.box(m, (0, 0, 0.45), (w, d, 0.86), "nogal")
    k.box(m, (0, 0, 0.9), (w + 0.02, d + 0.02, 0.03), "marmol", 0.004)
    for rot in (0, 180):
        sm = m @ Matrix.Rotation(math.radians(rot), 4, "Z")
        fronts(k, sm, w, -d / 2, 0.02, 0.88, drawer=0.6)
        k.box(sm, (0, -d / 2 - 0.002, 0.32), (w, 0.006, 0.005), "corte", 0.0)


def p_sofa_l(k: Kit, m, w, d):
    """Sala esquinera gris, como la del render del arquitecto: el ala larga atrás (+y) y la corta a lo largo de -x,
    las dos de 95 cm con respaldo por fuera, un brazo al final del ala larga y cojines sueltos."""
    s = 0.95
    k.box(m, (0, d / 2 - s / 2, 0.21), (w, s, 0.3), "gris", 0.03)
    k.box(m, (-w / 2 + s / 2, -s / 2, 0.21), (s, d - s, 0.3), "gris", 0.03)
    k.box(m, (0, d / 2 - 0.1, 0.5), (w, 0.2, 0.58), "gris", 0.05)
    k.box(m, (-w / 2 + 0.1, 0, 0.5), (0.2, d, 0.58), "gris", 0.05)
    k.box(m, (w / 2 - 0.1, d / 2 - s / 2, 0.42), (0.2, s, 0.42), "gris", 0.05)
    n = 3
    seat = (w - s - 0.2) / n
    for i in range(n):
        x = -w / 2 + s + seat * (i + 0.5)
        k.box(m, (x, d / 2 - s / 2 - 0.05, 0.43), (seat - 0.02, s - 0.28, 0.14), "gris", 0.05)
    k.box(m, (-w / 2 + s / 2 + 0.05, d / 2 - s / 2 - 0.05, 0.43), (s - 0.28, s - 0.28, 0.14), "gris", 0.05)
    k.box(m, (-w / 2 + s / 2 + 0.05, -s / 2, 0.43), (s - 0.28, d - s - 0.04, 0.14), "gris", 0.05)
    k.box(m, (-w / 2 + 0.32, d / 2 - 0.32, 0.66), (0.42, 0.42, 0.14), "cojin", 0.06)  # en la esquina
    k.box(m, (w / 2 - 0.42, d / 2 - 0.3, 0.64), (0.4, 0.13, 0.34), "manta", 0.06)


def p_puf(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.21), (w, d, 0.42), "lino", 0.05)


def p_escritorio(k: Kit, m, w, d):
    """Escritorio contra el muro: cubierta de nogal sobre patas negras, con libros y una lámpara."""
    k.box(m, (0, 0, 0.74), (w, d, 0.03), "nogal", 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(m, (sx * (w / 2 - 0.04), sy * (d / 2 - 0.04), 0.36), (0.025, 0.025, 0.72), "negro")
    books(k, m, w / 2 - 0.25, 0.05, 0.755)
    k.cyl(m, (-w / 2 + 0.2, d / 2 - 0.15, 0.755), 0.07, 0.015, "negro")
    k.cyl(m, (-w / 2 + 0.2, d / 2 - 0.15, 0.77), 0.008, 0.35, "negro")
    k.cyl(m, (-w / 2 + 0.2, d / 2 - 0.15, 1.08), 0.09, 0.14, "lino", r2=0.07)


def p_silla_escritorio(k: Kit, m, w, d):
    p_silla(k, m)  # el respaldo atrás: el frente mira al escritorio


def p_consola(k: Kit, m, w, d):
    """Consola baja de nogal contra el muro de la escalera, con cajones, libros y floreros."""
    k.box(m, (0, 0, 0.36), (w, d - 0.1, 0.62), "nogal")
    fronts(k, m, w, -(d - 0.1) / 2, 0.05, 0.67, drawer=0.5)
    books(k, m, -w / 2 + 0.4, 0.0, 0.67)
    vase(k, m, w / 2 - 0.35, 0.0, 0.67, 0.08, 0.34, "barro")
    vase(k, m, w / 2 - 0.6, 0.05, 0.67, 0.06, 0.22)


def p_refrigerador(k: Kit, m, w, d):
    h = min(1.84, CUT - 0.06)
    k.box(m, (0, 0, h / 2), (w - 0.04, d - 0.04, h), "acero")
    k.box(m, (0, -d / 2 + 0.02, h / 2), (0.006, 0.01, h - 0.1), "corte")


def p_lavadora(k: Kit, m, w, d):
    k.box(m, (0, 0.04, 0.43), (w - 0.04, d - 0.12, 0.86), "ceramica", 0.02)
    door = m @ Matrix.Translation((0, -d / 2 + 0.08, 0.42)) @ Matrix.Rotation(math.radians(90), 4, "X")
    k.cyl(door, (0, 0, 0), 0.2, 0.02, "pantalla")


def p_lavadero(k: Kit, m, w, d):
    k.box(m, (0, 0, 0.43), (w, d, 0.86), "ceramica", 0.02)


def p_lavabo(k: Kit, m, w, d):
    k.box(m, (0, 0.02, 0.62), (w, d - 0.04, 0.4), "nogal")  # flotado
    k.box(m, (0, 0, 0.84), (w, d, 0.04), "marmol")
    k.box(m, (0, -0.02, 0.86), (0.42, 0.34, 0.01), "ceramica")
    k.box(m, (0, d / 2 - 0.01, 1.45), (w - 0.1, 0.01, 0.8), "espejo")
    for i in range(2):  # dos toallas dobladas en la esquina de la cubierta
        k.box(m, (w / 2 - 0.15, 0.02, 0.885 + i * 0.05), (0.2, 0.26, 0.05), "lino", 0.02)


def p_wc(k: Kit, m, w, d):
    k.box(m, (0, d / 2 - 0.1, 0.42), (0.38, 0.18, 0.4), "ceramica", 0.02)  # tanque
    oval = m @ Matrix.Translation((0, -0.08, 0)) @ Matrix.Diagonal((0.85, 1.15, 1, 1))
    k.cyl(oval, (0, 0, 0.0), 0.16, 0.36, "ceramica", r2=0.18, bevel=0.01)
    k.cyl(oval, (0, 0, 0.36), 0.19, 0.03, "ceramica", bevel=0.008)  # asiento


def p_regadera(k: Kit, m, w, d):
    k.box(m, (-0.2, -d / 2 + 0.005, 1.0), (w - 0.5, 0.01, 2.0), "vidrio")
    k.box(m, (0, d / 2 - 0.05, 1.95), (0.25, 0.1, 0.01), "acero")


# Las plantas de interior de Poly Haven: el archivo, qué piezas tomar (la variante d de la pachira, la más alta, que
# va en una maceta nuestra; la planta chica ya trae la suya) y su altura en el corte.
PLANTS = {
    "planta": ("pachira_aquatica_01", ("_d",), 1.7, True),
    "planta-chica": ("potted_plant_02", ("_pot", "_leaves", "_dirt"), 0.75, False),
}


def plants() -> dict[str, bpy.types.Collection]:
    """Cada planta como una colección con sus piezas juntas, centrada en el origen y con la base en z = 0."""
    out = {}
    for key, (name, parts, _, _) in PLANTS.items():
        path = S.ASSETS / "models" / name / f"{name}_2k.blend"
        if not path.exists():
            print(f"falta {name}")
            continue
        with bpy.data.libraries.load(str(path), link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n.endswith(parts)]
        objs = [o for o in dst.objects if o is not None and o.type == "MESH"]
        pts = [o.matrix_basis @ v.co for o in objs for v in o.data.vertices]
        cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
        cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        z0 = min(p.z for p in pts)
        coll = bpy.data.collections.new(f"{name}.corte")
        for o in objs:
            o.location = (o.location.x - cx, o.location.y - cy, o.location.z - z0)
            coll.objects.link(o)
        coll["alto"] = max(p.z for p in pts) - z0
        out[key] = coll
    return out


def p_planta(k: Kit, m, w, d, coll, height: float):
    if not coll:
        return
    scale = height / coll["alto"]
    e = bpy.data.objects.new(f"{coll.name}.corte", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = coll
    e.matrix_world = m @ Matrix.Diagonal((scale, scale, scale, 1))
    bpy.context.scene.collection.objects.link(e)


PIECES = {
    "cama": p_cama, "buro": p_buro, "comoda": p_comoda, "closet": p_closet, "sofa": p_sofa,
    "mesa-centro": p_mesa_centro, "mueble-tv": p_mueble_tv, "tapete": p_tapete, "comedor": p_comedor,
    "cocina": p_cocina, "alacena": p_alacena, "isla": p_isla, "refrigerador": p_refrigerador,
    "lavadora": p_lavadora, "lavadero": p_lavadero, "lavabo": p_lavabo, "wc": p_wc, "regadera": p_regadera,
    "comedor-4": p_comedor4, "despensa": p_despensa, "sillon": p_sillon, "sillon-terraza": p_sillon_terraza,
    "mesa-lateral": p_mesa_lateral, "lampara": p_lampara, "banco": p_banco, "mesa-redonda": p_mesa_redonda,
    "comedor-redondo": p_comedor_redondo, "isla-vestidor": p_isla_vestidor, "sofa-l": p_sofa_l, "puf": p_puf,
    "escritorio": p_escritorio, "silla-escritorio": p_silla_escritorio, "consola": p_consola,
}


# -------------------------------------------------------------------------------------------------------------- planta


def wall_rects(model_id: str) -> tuple[float, float, list[tuple[float, float, float, float]]]:
    """El tamaño del plano (m) y sus muros: los rectángulos rellenos del SVG de planos.py."""
    svg = (ROOT / "src" / "assets" / "planos" / f"{model_id}.svg").read_text(encoding="utf-8")
    W, H = (float(v) / 100 for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    fill = re.search(r'class="muro-relleno"[^>]*d="([^"]*)"', svg).group(1)
    rects = []
    for a, top, c, bottom, _ in re.findall(r"M([\d.]+) ([\d.]+)H([\d.]+)V([\d.]+)H([\d.]+)Z", fill):
        rects.append((float(a) / 100, float(top) / 100, float(c) / 100, float(bottom) / 100))
    return W, H, rects


def prism(kit: Kit, x0, y0, x1, y1, z0, z1, top: str, side: str) -> None:
    """Un bloque del plano con su cara de arriba en un material y sus lados en otro (muros y losas)."""
    for mat, faces in ((top, "top"), (side, "sides")):
        bm = kit.bm(mat, 0.0)
        a, b = kit.world(x0, y1), kit.world(x1, y0)
        v = [bm.verts.new((x, y, z)) for z in (z0, z1) for x, y in ((a.x, a.y), (b.x, a.y), (b.x, b.y), (a.x, b.y))]
        if faces == "top":
            bm.faces.new((v[4], v[5], v[6], v[7]))
        else:
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((v[i], v[j], v[4 + j], v[4 + i]))
            if z0 < 0:
                bm.faces.new((v[3], v[2], v[1], v[0]))


def stair(kit: Kit, x0, sign, y0, y1, first, n, rise, tread, mat, top: float) -> None:
    """Un tramo recto a lo largo de x: cada huella es un bloque macizo hasta su altura; lo que pasa de `top` (el
    corte) sale cortado, con la cara de arriba en negro, como los muros."""
    for i in range(n):
        a, b = x0 + sign * tread * i, x0 + sign * tread * (i + 1)
        z = (first + i) * rise
        prism(kit, min(a, b), y0, max(a, b), y1, 0.0, min(z, top), mat if z <= top else "corte", "muro")


def pool(kit: Kit, spec: dict) -> None:
    """La alberca elevada: la caja de concreto con su borde, el veneciano por dentro, los escalones para entrar en la
    cabecera, el agua y la jardinera contra el barandal, con sus palmas."""
    bx0, by0, bx1, by1 = spec["box"]
    wx0, wy0, wx1, wy1 = spec["water"]
    top, floor, skin = spec["top"], 0.08, 0.02
    for x0, y0, x1, y1 in ((bx0, by0, bx1, wy0), (bx0, wy1, bx1, by1), (bx0, wy0, wx0, wy1), (wx1, wy0, bx1, wy1)):
        prism(kit, x0, y0, x1, y1, 0.0, top, "exterior", "chukum")
    prism(kit, wx0, wy0, wx1, wy1, 0.0, floor, "mosaico", "mosaico")
    for x0, y0, x1, y1 in ((wx0, wy0, wx1, wy0 + skin), (wx0, wy1 - skin, wx1, wy1), (wx0, wy0, wx0 + skin, wy1),
                           (wx1 - skin, wy0, wx1, wy1)):
        prism(kit, x0, y0, x1, y1, floor, top - 0.04, "mosaico", "mosaico")
    n = spec["steps"]
    for i in range(n):
        z = top - 0.04 - (i + 1) * (top - 0.04 - floor) / (n + 1)
        prism(kit, wx0 + skin, wy0 + skin, wx1 - skin, wy0 + 0.3 * (i + 1), floor, z, "mosaico", "mosaico")
    c = kit.world((wx0 + wx1) / 2, (wy0 + wy1) / 2)
    kit.box(Matrix.Identity(4), (c.x, c.y, top - 0.1), (wx1 - wx0 - 0.03, wy1 - wy0 - 0.03, 0.01), "agua", 0.0)
    if planter := spec.get("planter"):
        px0, py0, px1, py1 = planter
        prism(kit, px0, py0, px1, py1, 0.0, top - 0.3, "tierra", "chukum")
        for i, y in enumerate((2.9, 4.9, 6.9, 8.9)):
            p = kit.world((px0 + px1) / 2, y)
            S.instance(S.make_areca(80 + i, 1.3), Vector((p.x, p.y, top - 0.3)), 1.0, math.radians(37 * i))


def build(model_id: str, mats, top: float | None = None) -> tuple[Kit, float, float]:
    """Levanta un modelo. `top` es hasta dónde suben los muros: el corte, o el techo cuando el nivel va abajo de otro."""
    top = CUT if top is None else top
    spec = MODELS[model_id]
    W, H, rects = wall_rects(model_id)
    kit = Kit(H, mats)
    for x0, y0, x1, y1, mat in spec["floors"]:
        prism(kit, x0, y0, x1, y1, -SLAB, 0.0, mat, "corte")
    for x0, y0, x1, y1 in spec.get("mass", []):
        prism(kit, x0, y0, x1, y1, -LEVEL, -SLAB, "corte", "muro")
    solid = spec.get("solid", [])
    inside = lambda r, z: z[0] - 1e-3 <= r[0] and z[1] - 1e-3 <= r[1] and r[2] <= z[2] + 1e-3 and r[3] <= z[3] + 1e-3
    for x0, y0, x1, y1 in [r for r in rects if not any(inside(r, z) for z in solid)] + solid:
        prism(kit, x0, y0, x1, y1, 0.0, top, "corte", "muro")
    for x0, y0, x1, y1 in spec.get("cut_walls", []):
        prism(kit, x0, y0, x1, y1, 0.0, top, "corte", "muro")
    for x0, y0, x1, y1, z in spec.get("walls", []):
        prism(kit, x0, y0, x1, y1, 0.0, z, "muro", "muro")
    for flight in spec.get("stairs", []):
        stair(kit, *flight, top)
    for x0, y0, x1, y1, z in spec.get("landings", []):
        prism(kit, x0, y0, x1, y1, 0.0, min(z, top), "piso" if z <= top else "corte", "muro")
    if "pool" in spec:
        pool(kit, spec["pool"])
    ident = Matrix.Identity(4)
    for x0, y0, x1, y1, z0, z1 in spec["glass"]:
        z1 = top if z1 is None else z1
        c = kit.world((x0 + x1) / 2, (y0 + y1) / 2)
        along_x = (x1 - x0) > (y1 - y0)
        L = (x1 - x0) if along_x else (y1 - y0)
        size = (L, 0.012, z1 - z0) if along_x else (0.012, L, z1 - z0)
        kit.box(ident, (c.x, c.y, (z0 + z1) / 2), size, "vidrio", 0.0)
        # El cancel: el riel de abajo y un parteluz cada 1.3 m como mucho.
        rail = (L, 0.05, 0.03) if along_x else (0.05, L, 0.03)
        kit.box(ident, (c.x, c.y, z0 + 0.015), rail, "cancel", 0.0)
        n = max(1, math.ceil(L / 1.3))
        for i in range(n + 1):
            t = -L / 2 + i * L / n
            p = (c.x + t, c.y) if along_x else (c.x, c.y + t)
            kit.box(ident, (*p, (z0 + z1) / 2), (0.04, 0.05, z1 - z0) if along_x else (0.05, 0.04, z1 - z0),
                    "cancel", 0.0)
    for x0, y0, x1, y1 in spec["rails"]:
        c = kit.world((x0 + x1) / 2, (y0 + y1) / 2)
        along_x = (x1 - x0) > (y1 - y0)
        L = (x1 - x0) if along_x else (y1 - y0)
        kit.box(ident, (c.x, c.y, 0.52), (L, 0.012, 1.0) if along_x else (0.012, L, 1.0), "vidrio", 0.0)
        kit.box(ident, (c.x, c.y, 0.02), (L, 0.05, 0.04) if along_x else (0.05, L, 0.04), "cancel", 0.0)
    if door := spec.get("door"):
        x0, y0, x1, y1 = door
        c = kit.world((x0 + x1) / 2, (y0 + y1) / 2)
        kit.box(ident, (c.x, c.y, 1.07), (x1 - x0, y1 - y0, 2.14), "nogal")
    pots = plants()
    for kind, x0, x1, y0, y1, facing, *extra in spec["items"]:
        m, w, d = placement(kit, x0, x1, y0, y1, facing)
        # Las opciones son puntos del plano (la tarja, la parrilla): a la pieza le llega su x local. `z` sube la pieza
        # sobre lo que la carga (el sillón y la mesa sobre la caja de la alberca).
        raw = dict(extra[0]) if extra else {}
        if z := raw.pop("z", 0.0):
            m = Matrix.Translation((0, 0, z)) @ m
        opts = {k_: (m.inverted() @ kit.world(*pt)).x for k_, pt in raw.items()}
        if kind in PLANTS:
            _, _, height, pot = PLANTS[kind]
            lift = 0.0
            if pot:
                r = min(w, d) * 0.42
                kit.cyl(m, (0, 0, 0), r, 0.4, "maceta", r2=r * 0.82, bevel=0.01)
                lift = 0.34
            p_planta(kit, m @ Matrix.Translation((0, 0, lift)), w, d, pots.get(kind), height - lift)
        else:
            PIECES[kind](kit, m, w, d, **opts)
    kit.finish()
    return kit, W, H


# ---------------------------------------------------------------------------------------------------- luz y cámara


def light(sun_az: float, sun_el: float, ground: float = 0.0) -> None:
    """Sol de mañana clara, suave, más el cielo de Poly Haven bajo, que llena las sombras sin azularlas."""
    world = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(S.ASSETS / "hdri" / "kloofendal_48d_partly_cloudy_puresky_4k.exr"))
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    sun = bpy.data.lights.new("sol", "SUN")
    sun.energy = 3.4
    sun.angle = math.radians(12.0)
    sun.color = (1.0, 0.9, 0.78)
    ob = bpy.data.objects.new("sol", sun)
    ob.rotation_euler = (math.radians(90 - sun_el), 0, math.radians(sun_az))
    bpy.context.scene.collection.objects.link(ob)
    # El piso donde cae la sombra: solo la sombra se ve; el fondo queda transparente.
    me = bpy.data.meshes.new("sombra")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
    bm.to_mesh(me)
    bm.free()
    catcher = bpy.data.objects.new("sombra", me)
    catcher.location = (0, 0, ground - SLAB - 0.002)
    catcher.is_shadow_catcher = True
    bpy.context.scene.collection.objects.link(catcher)
    bpy.context.scene.render.film_transparent = True


def camera(bounds, elev: float, az: float, aspect: float, ground: float = 0.0) -> None:
    """Cámara ortográfica que mira desde arriba con la elevación y el giro dados, y encuadra `bounds` (x0, y0, x1, y1
    en el mundo)."""
    cam = bpy.data.cameras.new("corte")
    cam.type = "ORTHO"
    ob = bpy.data.objects.new("corte", cam)
    ob.rotation_euler = (math.radians(90 - elev), 0, math.radians(az))
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    rot = ob.rotation_euler.to_matrix()
    right, up, fwd = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0)), rot @ Vector((0, 0, -1))
    bx0, by0, bx1, by1 = bounds
    corners = [Vector((x, y, z)) for x in (bx0, bx1) for y in (by0, by1) for z in (ground - SLAB, CUT)]
    xs = [c.dot(right) for c in corners]
    ys = [c.dot(up) for c in corners]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    center = right * cx + up * cy
    ob.location = center - fwd * 40
    cam.clip_end = 200
    cam.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * aspect) * 1.06


def main() -> None:
    global CUT
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="t04", choices=sorted(MODELS))
    ap.add_argument("--res", default="2400x1600")
    ap.add_argument("--samples", type=int, default=256)
    ap.add_argument("--cut", type=float, default=CUT, help="altura del corte de los muros (m)")
    ap.add_argument("--elev", type=float, default=66.0, help="elevación de la cámara en grados (90 = planta)")
    ap.add_argument("--az", type=float, default=-18.0, help="giro de la cámara en grados (0 = desde abajo del plano)")
    # El sol entra por la izquierda: los muros dan sombra hacia la derecha y la del corte cae atrás y a un lado.
    ap.add_argument("--sun-az", type=float, default=-75.0)
    ap.add_argument("--sun-el", type=float, default=62.0)
    ap.add_argument("--exposure", type=float, default=-0.4)
    ap.add_argument("--preview", action="store_true", help="1200 × 800 y pocas muestras")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    if args.preview:
        args.res, args.samples = "1200x800", 48
    out = str(Path(args.out or HERE / "build" / f"corte-{args.model}.png").resolve())

    CUT = args.cut
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = materials()
    spec = MODELS[args.model]
    ground = 0.0
    if below := spec.get("below"):
        # El nivel de abajo, completo y de piso a techo, un piso más abajo: se ve por donde el de arriba se abre.
        build(below, mats, top=LEVEL - SLAB)
        for ob in bpy.context.scene.objects:
            ob.location.z -= LEVEL
        ground = -LEVEL
    _, W, H = build(args.model, mats)
    light(args.sun_az, args.sun_el, ground)
    w, h = (int(v) for v in args.res.split("x"))
    fx0, fy0, fx1, fy1 = MODELS[args.model].get("frame", (0.0, 0.0, W, H))
    camera((fx0, H - fy1, fx1, H - fy0), args.elev, args.az, w / h, ground)
    S.setup_render(args.res, args.samples, out, args.exposure, "Medium High Contrast")
    sc = bpy.context.scene
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
