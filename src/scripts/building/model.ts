// La maqueta de Kalún, hecha por código a partir de sus renders y sus planos: la torre con las bandas de
// madera al frente, los balcones con barandal de vidrio y el costado con ventanas verticales y celosías.
// Como en los planos, son planta baja y seis niveles: en el 5 y el 6, el ala de la calle (al frente) es el
// penthouse, con su terraza, su alberca privada y su pérgola en el 6; el ala del jardín (al fondo) tiene
// departamentos en el 5 y las amenidades en el 6 (la terraza con alberca y barra, y el gimnasio y el
// coworking). Nada va encima del penthouse. Es una maqueta de estudio: proporciones y carácter, no un
// levantamiento. Cada nivel (o medio nivel) es un grupo con su vidrio, que se enciende.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export type LevelKey = 'pb' | '1' | '2' | '3' | '4' | '5' | 'ph' | 'roof';

export interface Level {
  key: LevelKey;
  group: THREE.Group;
  /** El material que se enciende: el vidrio del nivel (en el roof, el del gimnasio y el coworking). */
  glow: THREE.MeshStandardMaterial;
  /** Intensidad de reposo del brillo (la recepción siempre tiene luz). */
  rest: number;
  hit: THREE.Mesh;
  baseY: number;
  height: number;
  /** Dónde va su marcador redondo, en las coordenadas del grupo. */
  tag: THREE.Vector3;
}

// Metros. El frente (balcones, calle) mira a +z; el costado largo a -x.
const W = 15;
const D = 24;
const PB = 3.6;
const LV = 3.1;
const SLAB = 0.32;
/** Donde se parten los niveles 5 y 6: el ala de la calle (el penthouse) de aquí al frente; el jardín, atrás. */
const ZS = -0.6;
const STRIP = 2.6; // ancho de cada banda de madera del frente
const BAL = 1.9; // fondo de los balcones

const mat = {
  stone: new THREE.MeshStandardMaterial({ color: '#efede9', roughness: 0.86 }),
  concrete: new THREE.MeshStandardMaterial({ color: '#d9d4cd', roughness: 0.93 }),
  wood: new THREE.MeshStandardMaterial({ color: '#7a4a32', roughness: 0.68 }),
  woodDark: new THREE.MeshStandardMaterial({ color: '#3f2619', roughness: 0.8 }),
  frame: new THREE.MeshStandardMaterial({ color: '#2b2b29', roughness: 0.4, metalness: 0.4 }),
  rail: new THREE.MeshStandardMaterial({ color: '#e4eef0', roughness: 0.04, transparent: true, opacity: 0.26, depthWrite: false }),
  plinth: new THREE.MeshStandardMaterial({ color: '#f1eeea', roughness: 0.97 }),
  plinthEdge: new THREE.MeshStandardMaterial({ color: '#cfc8bf', roughness: 0.9 }),
  lawn: new THREE.MeshStandardMaterial({ color: '#d9dccb', roughness: 1 }),
  tree: new THREE.MeshStandardMaterial({ color: '#cdd1bf', roughness: 0.95 }),
  trunk: new THREE.MeshStandardMaterial({ color: '#bfb7aa', roughness: 0.9 }),
  plant: new THREE.MeshStandardMaterial({ color: '#8e9a60', roughness: 0.9, flatShading: true }),
  door: new THREE.MeshStandardMaterial({ color: '#33312d', roughness: 0.75 }),
  deck: new THREE.MeshStandardMaterial({ color: '#9c6d4c', roughness: 0.8 }),
};

const glass = () =>
  new THREE.MeshStandardMaterial({
    color: '#4d5964',
    roughness: 0.14,
    metalness: 0.35,
    emissive: new THREE.Color('#ffbf7a'),
    emissiveIntensity: 0,
  });
const water = () =>
  new THREE.MeshStandardMaterial({ color: '#6fb2b8', roughness: 0.06, metalness: 0.1, emissive: new THREE.Color('#3f9aa6'), emissiveIntensity: 0.2 });

/**
 * Junta las cajas de un grupo por material: pocas llamadas de dibujo aunque haya cientos de piezas. Con
 * `clip`, recorta en z cada caja a ese tramo (así un nivel entero se vuelve el de una sola ala).
 */
class Builder {
  private parts = new Map<THREE.Material, THREE.BufferGeometry[]>();

  constructor(private clip?: readonly [number, number]) {}

  box(m: THREE.Material, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) {
    if (this.clip) {
      const lo = Math.max(Math.min(z0, z1), this.clip[0]);
      const hi = Math.min(Math.max(z0, z1), this.clip[1]);
      if (hi - lo < 0.01) return;
      z0 = lo;
      z1 = hi;
    }
    const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0));
    g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    this.add(m, g);
  }

  add(m: THREE.Material, g: THREE.BufferGeometry) {
    const list = this.parts.get(m) ?? [];
    list.push(g);
    this.parts.set(m, list);
  }

  into(group: THREE.Group) {
    for (const [m, list] of this.parts) {
      const merged = mergeGeometries(list);
      for (const g of list) g.dispose();
      const mesh = new THREE.Mesh(merged, m);
      const see = m !== mat.rail;
      mesh.castShadow = see;
      mesh.receiveShadow = true;
      group.add(mesh);
    }
    this.parts.clear();
  }
}

/** Celosía de madera: un respaldo oscuro y listones verticales delante. */
function slats(b: Builder, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, axis: 'x' | 'z') {
  const along0 = axis === 'x' ? x0 : z0;
  const along1 = axis === 'x' ? x1 : z1;
  const back = 0.5;
  if (axis === 'x') b.box(mat.woodDark, x0, x1, y0, y1, z0, z0 + (z1 - z0) * back);
  else b.box(mat.woodDark, x0, x0 + (x1 - x0) * back, y0, y1, z0, z1);
  const step = 0.2;
  for (let a = along0 + 0.06; a < along1 - 0.06; a += step) {
    if (axis === 'x') b.box(mat.wood, a, a + 0.09, y0, y1, z0 + (z1 - z0) * back, z1);
    else b.box(mat.wood, x0 + (x1 - x0) * back, x1, y0, y1, a, a + 0.09);
  }
}

/** Un ventanal en el costado largo con manguetes cada 1.2 m, para que se lea como ventana y no como placa. */
function sideGlass(b: Builder, g: THREE.Material, y0: number, y1: number, z0: number, z1: number) {
  b.box(g, -W / 2 - 0.03, -W / 2 + 0.05, y0, y1, z0, z1);
  for (let z = z0; z <= z1 + 0.01; z += (z1 - z0) / Math.round((z1 - z0) / 1.2)) {
    b.box(mat.frame, -W / 2 - 0.07, -W / 2 - 0.02, y0, y1, z - 0.04, z + 0.04);
  }
  b.box(mat.frame, -W / 2 - 0.07, -W / 2 - 0.02, y0 - 0.05, y0, z0, z1);
  b.box(mat.frame, -W / 2 - 0.07, -W / 2 - 0.02, y1, y1 + 0.05, z0, z1);
}

/** Ventanas verticales del costado largo (x = -W/2) y del opuesto: vidrio apenas salido del muro. */
const SIDE_SLITS = [-10.6, -9.8, -7.2, 1.6, 2.4, 5.4, 6.2, 9.2];

function typicalLevel(b: Builder, g: THREE.Material, h: number) {
  const zFront = D / 2;
  const zGlass = zFront - BAL;
  const xi0 = -W / 2 + STRIP;
  const xi1 = W / 2 - STRIP;
  // Losa y su canto en los balcones
  b.box(mat.stone, -W / 2, W / 2, 0, SLAB, -D / 2, zFront - 0.4);
  b.box(mat.stone, xi0, xi1, 0, SLAB, zFront - 0.4, zFront);
  // Muros: costados (el largo con su celosía) y fondo
  b.box(mat.stone, -W / 2, -W / 2 + 0.35, SLAB, h, -D / 2, -5.4);
  slats(b, -W / 2 + 0.02, -W / 2 + 0.32, SLAB, h, -5.4, -0.6, 'z');
  b.box(mat.stone, -W / 2, -W / 2 + 0.35, SLAB, h, -0.6, zFront - 0.4);
  b.box(mat.stone, W / 2 - 0.35, W / 2, SLAB, h, -D / 2, zFront - 0.4);
  b.box(mat.stone, -W / 2, W / 2, SLAB, h, -D / 2, -D / 2 + 0.35);
  for (const z of SIDE_SLITS) {
    b.box(g, -W / 2 - 0.03, -W / 2 + 0.05, SLAB + 0.55, h - 0.35, z, z + 0.48);
    b.box(g, W / 2 - 0.05, W / 2 + 0.03, SLAB + 0.55, h - 0.35, z, z + 0.48);
  }
  for (const x of [-4.6, 0.2, 4.4]) b.box(g, x, x + 0.5, SLAB + 0.55, h - 0.35, -D / 2 - 0.03, -D / 2 + 0.05);
  // Bandas de madera del frente, a todo lo alto del nivel para que se lean continuas
  slats(b, -W / 2, xi0, 0, h, zFront - 0.4, zFront, 'x');
  slats(b, xi1, W / 2, 0, h, zFront - 0.4, zFront, 'x');
  b.box(mat.stone, -W / 2 + 0.35, xi0, SLAB, h, zGlass, zFront - 0.4);
  b.box(mat.stone, xi1, W / 2 - 0.35, SLAB, h, zGlass, zFront - 0.4);
  // Ventanal remetido, sus manguetes y los muretes que separan los tres balcones
  b.box(g, xi0, xi1, SLAB, h, zGlass - 0.06, zGlass);
  const bay = (xi1 - xi0) / 3;
  for (let k = 0; k <= 6; k++) {
    const x = xi0 + (bay / 2) * k;
    const wide = k % 2 === 0;
    b.box(mat.frame, x - (wide ? 0.06 : 0.025), x + (wide ? 0.06 : 0.025), SLAB, h, zGlass, zGlass + 0.05);
  }
  for (const k of [1, 2]) {
    const x = xi0 + bay * k;
    b.box(mat.stone, x - 0.14, x + 0.14, SLAB, h, zGlass, zFront - 0.05);
  }
  // Barandal de vidrio con su pasamanos
  b.box(mat.rail, xi0, xi1, SLAB, SLAB + 1.05, zFront - 0.1, zFront - 0.04);
  b.box(mat.frame, xi0, xi1, SLAB + 1.03, SLAB + 1.08, zFront - 0.11, zFront - 0.03);
}

function groundLevel(b: Builder, g: THREE.Material) {
  b.box(mat.concrete, -W / 2 - 0.4, W / 2 + 0.4, 0, PB, -D / 2 - 0.4, D / 2 - 0.6);
  // Acceso al estacionamiento y recepción iluminada
  b.box(mat.door, -6.2, -0.8, 0, 2.7, D / 2 - 0.62, D / 2 - 0.55);
  for (let y = 0.4; y < 2.7; y += 0.42) b.box(mat.frame, -6.2, -0.8, y, y + 0.05, D / 2 - 0.56, D / 2 - 0.53);
  b.box(g, 1.2, 5.6, 0, 2.9, D / 2 - 0.62, D / 2 - 0.56);
  b.box(mat.stone, -W / 2 - 0.4, W / 2 + 0.4, PB - 0.35, PB, D / 2 - 0.6, D / 2 + 0.6);
}

/** Cierra un ala en el corte de los niveles 5 y 6: el muro entre el penthouse y el ala del jardín. */
function seam(b: Builder, h: number, side: 'calle' | 'jardin') {
  const [z0, z1] = side === 'calle' ? [ZS, ZS + 0.3] : [ZS - 0.3, ZS];
  b.box(mat.stone, -W / 2, W / 2, SLAB, h, z0, z1);
}

/** El nivel alto del penthouse (ala de la calle): un volumen a la izquierda y la terraza con alberca privada y pérgola. */
function penthouseUpper(b: Builder, g: THREE.Material, pool: THREE.Material, h: number) {
  const zFront = D / 2;
  const xT = 1.4; // donde empieza la terraza
  const zT = 1.5;
  b.box(mat.stone, -W / 2, W / 2, 0, SLAB, -D / 2, zFront);
  // Volumen cerrado: la parte izquierda completa y el fondo de la derecha
  b.box(mat.stone, -W / 2, -W / 2 + 0.35, SLAB, h, -D / 2, zFront - 0.6);
  b.box(mat.stone, -W / 2, W / 2, SLAB, h, -D / 2, -D / 2 + 0.35);
  b.box(mat.stone, W / 2 - 0.35, W / 2, SLAB, h, -D / 2, zT);
  b.box(g, -W / 2 + 0.35, xT, SLAB, h, zFront - 0.66, zFront - 0.6);
  b.box(mat.stone, xT - 0.3, xT, SLAB, h, zT, zFront - 0.6);
  b.box(g, xT, W / 2 - 0.35, SLAB, h, zT - 0.06, zT);
  sideGlass(b, g, SLAB + 0.2, h - 0.2, -8, 6);
  // Terraza: deck, alberca, jardineras y la pérgola de listones
  b.box(mat.deck, xT, W / 2, SLAB, SLAB + 0.06, zT, zFront);
  b.box(pool, xT + 0.8, W / 2 - 0.9, SLAB, SLAB + 0.12, zT + 0.8, zT + 5.6);
  b.box(mat.stone, xT + 0.6, W / 2 - 0.7, SLAB, SLAB + 0.5, zT + 0.6, zT + 0.8);
  b.box(mat.stone, xT, W / 2, SLAB, SLAB + 0.8, zFront - 0.7, zFront);
  b.box(mat.stone, W / 2 - 0.3, W / 2, SLAB, SLAB + 0.8, zT, zFront);
  for (let x = xT + 0.5; x < W / 2 - 0.5; x += 1.1) {
    const s = new THREE.SphereGeometry(0.55, 14, 10);
    s.scale(1, 0.7, 1);
    s.translate(x, SLAB + 1.0, zFront - 0.35);
    b.add(mat.plant, s);
  }
  for (const [x, z] of [
    [W / 2 - 0.2, zFront - 0.2],
    [xT + 0.2, zFront - 0.2],
  ] as const) b.box(mat.stone, x - 0.18, x + 0.18, SLAB, h, z - 0.18, z + 0.18);
  b.box(mat.stone, xT, W / 2, h - 0.3, h, zFront - 0.4, zFront);
  for (let x = xT + 0.3; x < W / 2; x += 0.42) b.box(mat.wood, x, x + 0.12, h - 0.26, h - 0.06, zT, zFront - 0.4);
  // Su techo: nada va encima del penthouse
  b.box(mat.stone, -W / 2, xT, h - 0.3, h, -D / 2, zFront);
  b.box(mat.stone, xT, W / 2, h - 0.3, h, -D / 2, zT);
}

/**
 * Las amenidades del nivel 6, en el ala del jardín: al fondo, el gimnasio y el coworking, cerrados y con
 * ventanal; adelante, la terraza abierta con la alberca, la barra y jardineras, tras un pretil con barandal.
 */
function amenities(b: Builder, g: THREE.Material, pool: THREE.Material, h: number) {
  const zBack = -D / 2;
  const zGym = zBack + 5.2; // donde termina el gimnasio y empieza la terraza
  const t = 0.3;
  const p = 1.15;
  b.box(mat.stone, -W / 2, W / 2, 0, SLAB, zBack, ZS);
  // Gimnasio y coworking: muros, techo y un ventanal corrido hacia el costado largo y hacia la terraza
  b.box(mat.stone, -W / 2, W / 2, SLAB, h, zBack, zBack + 0.35);
  b.box(mat.stone, W / 2 - 0.35, W / 2, SLAB, h, zBack, zGym);
  b.box(mat.stone, -W / 2, -W / 2 + 0.35, SLAB, SLAB + 0.6, zBack, zGym);
  b.box(mat.stone, -W / 2, -W / 2 + 0.35, h - 0.45, h, zBack, zGym);
  sideGlass(b, g, SLAB + 0.6, h - 0.45, zBack + 0.35, zGym);
  b.box(g, -W / 2 + 0.35, W / 2 - 0.35, SLAB, h - 0.3, zGym - 0.06, zGym);
  b.box(mat.stone, -W / 2, W / 2, h - 0.3, h, zBack, zGym);
  // La terraza: pretil con barandal de vidrio al costado largo, deck, alberca, barra y jardineras
  b.box(mat.stone, -W / 2, -W / 2 + t, SLAB, p, zGym, ZS - 0.3);
  b.box(mat.rail, -W / 2 + 0.02, -W / 2 + 0.1, p, p + 0.75, zGym, ZS - 0.3);
  b.box(mat.stone, W / 2 - t, W / 2, SLAB, p, zGym, ZS - 0.3);
  b.box(mat.deck, -W / 2 + t, W / 2 - t, SLAB, SLAB + 0.05, zGym, ZS - 0.3);
  b.box(pool, -W / 2 + 0.9, -0.6, SLAB, SLAB + 0.16, zGym + 0.9, ZS - 1.4);
  b.box(mat.stone, -W / 2 + 0.7, -0.4, SLAB, SLAB + 0.28, zGym + 0.7, zGym + 0.9);
  b.box(mat.stone, 2.4, 5.6, SLAB, SLAB + 1.1, zGym + 1.4, zGym + 2.3);
  b.box(mat.woodDark, 2.4, 5.6, SLAB, SLAB + 1.0, zGym + 2.3, zGym + 2.38);
  b.box(mat.frame, 2.2, 5.8, SLAB + 1.1, SLAB + 1.16, zGym + 1.2, zGym + 2.5);
  for (const [x, z] of [
    [-W / 2 + 1.0, ZS - 0.95],
    [W / 2 - 1.0, ZS - 0.95],
    [W / 2 - 1.0, zGym + 0.9],
  ] as const) {
    b.box(mat.stone, x - 0.6, x + 0.6, SLAB, SLAB + 0.6, z - 0.55, z + 0.55);
    const s = new THREE.SphereGeometry(0.75, 14, 10);
    s.scale(1, 0.85, 1);
    s.translate(x, SLAB + 1.15, z);
    b.add(mat.plant, s);
  }
}

function hitBox(h: number, z0: number, z1: number) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(W + 1, h, z1 - z0), new THREE.MeshBasicMaterial({ visible: false }));
  m.position.set(0, h / 2, (z0 + z1) / 2);
  return m;
}

export interface Building {
  root: THREE.Group;
  turntable: THREE.Group;
  levels: Level[];
  trees: THREE.Object3D[];
  /** Las albercas (la privada del penthouse y la del roof): se encienden de noche. */
  pools: THREE.MeshStandardMaterial[];
  height: number;
}

/** El frente: el marcador de cada nivel entero va en la esquina del frente que mira la cámara. */
const FRONT_TAG = [-7.9, 12.4] as const;
/** El ala del jardín: sus marcadores van en el costado largo, a la altura del corte. */
const GARDEN_TAG = [-7.9, ZS - 0.4] as const;

export function buildKalun(): Building {
  const root = new THREE.Group();
  const turntable = new THREE.Group();
  root.add(turntable);

  // La tornamesa: un disco de maqueta con su canto
  const plinth = new THREE.Mesh(new THREE.CylinderGeometry(26, 26, 0.7, 128), mat.plinth);
  plinth.position.y = -0.35;
  plinth.receiveShadow = true;
  turntable.add(plinth);
  const edge = new THREE.Mesh(new THREE.CylinderGeometry(26.05, 25.6, 1.6, 128, 1, true), mat.plinthEdge);
  edge.position.y = -1.5;
  turntable.add(edge);

  const levels: Level[] = [];
  let top = 0;
  const add = (
    key: LevelKey,
    base: number,
    h: number,
    glow: THREE.MeshStandardMaterial,
    rest: number,
    span: readonly [number, number],
    tag: readonly [number, number, number],
    draw: (b: Builder) => void,
  ) => {
    const group = new THREE.Group();
    const whole = span[0] <= -D / 2 && span[1] >= D / 2;
    const b = new Builder(whole ? undefined : span);
    draw(b);
    b.into(group);
    const hit = hitBox(h, Math.max(span[0], -D / 2 - 0.5), Math.min(span[1], D / 2 + 0.5));
    group.add(hit);
    group.position.y = base;
    turntable.add(group);
    levels.push({ key, group, glow, rest, hit, baseY: base, height: h, tag: new THREE.Vector3(...tag) });
    top = Math.max(top, base + h);
  };
  const ALL = [-Infinity, Infinity] as const;
  const CALLE = [ZS, Infinity] as const;
  const JARDIN = [-Infinity, ZS] as const;
  const front = (h: number, at = 0.5) => [FRONT_TAG[0], h * at, FRONT_TAG[1]] as const;
  const back = (h: number) => [GARDEN_TAG[0], h * 0.5, GARDEN_TAG[1]] as const;

  const lobby = glass();
  lobby.emissiveIntensity = 0.9;
  add('pb', 0, PB, lobby, 0.9, ALL, front(PB), (b) => groundLevel(b, lobby));
  for (const n of ['1', '2', '3', '4'] as const) {
    const g = glass();
    add(n, PB + LV * (Number(n) - 1), LV, g, 0, ALL, front(LV), (b) => typicalLevel(b, g, LV));
  }
  const y5 = PB + LV * 4;
  const y6 = y5 + LV;
  const g5 = glass();
  add('5', y5, LV, g5, 0, JARDIN, back(LV), (b) => {
    typicalLevel(b, g5, LV);
    seam(b, LV, 'jardin');
  });
  // El penthouse: el nivel 5 del ala de la calle (como los demás, con balcones) y encima su nivel alto.
  const phGlass = glass();
  const phPool = water();
  add('ph', y5, LV * 2, phGlass, 0, CALLE, front(LV * 2, 0.75), (b) => {
    typicalLevel(b, phGlass, LV);
    seam(b, LV, 'calle');
    const up = new Builder(CALLE);
    penthouseUpper(up, phGlass, phPool, LV);
    seam(up, LV, 'calle');
    // El nivel alto va encima del bajo dentro del mismo grupo
    const tmp = new THREE.Group();
    up.into(tmp);
    for (const child of [...tmp.children]) {
      const mesh = child as THREE.Mesh;
      mesh.geometry.translate(0, LV, 0);
      b.add(mesh.material as THREE.Material, mesh.geometry);
    }
  });
  const gymGlass = glass();
  const roofPool = water();
  add('roof', y6, LV, gymGlass, 0, JARDIN, back(LV), (b) => amenities(b, gymGlass, roofPool, LV));

  // Jardín: un pasto apenas levantado alrededor del edificio, con el acceso libre al frente.
  const lawn = new Builder();
  lawn.box(mat.lawn, -20, -W / 2 - 1.2, 0, 0.06, -18, 16);
  lawn.box(mat.lawn, W / 2 + 1.2, 19, 0, 0.06, -17, 15);
  lawn.box(mat.lawn, -W / 2 - 1.2, W / 2 + 1.2, 0, 0.06, -19, -D / 2 - 1.2);
  const garden = new THREE.Group();
  lawn.into(garden);
  turntable.add(garden);

  // Árboles de maqueta: copas de espuma (cuatro esferas juntas) sobre troncos cortos,
  // lejos de la esquina que mira la cámara para no tapar el frente.
  const trees: THREE.Object3D[] = [];
  const tree = (x: number, z: number, r: number, seed: number) => {
    const t = new THREE.Group();
    const trunkH = r * 1.15;
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.28, trunkH, 10), mat.trunk);
    trunk.position.y = trunkH / 2;
    trunk.castShadow = true;
    t.add(trunk);
    const blobs: THREE.BufferGeometry[] = [];
    const rand = (k: number) => {
      const s = Math.sin(seed * 12.9898 + k * 78.233) * 43758.5453;
      return s - Math.floor(s);
    };
    for (let k = 0; k < 4; k++) {
      const rr = r * (0.62 + rand(k) * 0.3);
      const g = new THREE.IcosahedronGeometry(rr, 4);
      const a = rand(k + 9) * Math.PI * 2;
      g.translate(Math.cos(a) * r * 0.42 * (k ? 1 : 0), trunkH + r * 0.55 + rand(k + 4) * r * 0.45, Math.sin(a) * r * 0.42 * (k ? 1 : 0));
      blobs.push(g);
    }
    const crown = new THREE.Mesh(mergeGeometries(blobs), mat.tree);
    crown.castShadow = true;
    crown.receiveShadow = true;
    t.add(crown);
    t.position.set(x, 0.06, z);
    turntable.add(t);
    trees.push(t);
  };
  tree(-14, -9, 3.1, 1);
  tree(-15.5, 2.5, 2.4, 2);
  tree(-12.5, -16.5, 2.7, 3);
  tree(13.5, -6, 3.2, 4);
  tree(14.5, 6.5, 2.5, 5);
  tree(11, -16, 2.6, 6);
  tree(1.5, -17.5, 2.2, 7);
  tree(15.5, 13.5, 2, 8);

  return { root, turntable, levels, trees, pools: [phPool, roofPool], height: top };
}
