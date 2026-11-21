// El dibujo de la pantalla de carga y del concepto: la fachada de Kalún como un croquis de arquitecto (la idea
// del dibujo de fondo de Horizonte). Está trazado sobre el render frontal de noche
// (src/assets/fotos/fachada-noche.webp, 1364 × 768): cada medida es la de la foto, así el dibujo y el edificio
// coinciden. El oficio del croquis: tres grosores (contorno, detalle y sombreado), líneas que se pasan un poco
// de las esquinas y se curvan apenas, como a mano, sombras con achurado bajo las losas, reflejos en los vidrios
// y vegetación de dibujante (palmeras con foliolos, árboles de contorno irregular, cipreses) con una persona a
// escala. Es determinista (un generador con semilla fija): el mismo dibujo en el servidor y en cada visita.
// Va en el orden en que se dibuja: el suelo, la base, la torre, sus pisos, los detalles y la vegetación.

/** Toda la escena, con la torre (eje en x = 620) al centro y cielo arriba para el monograma: la pantalla de carga. */
export const sketchViewBox = '-100 30 1440 750';
/** La torre con sus palmeras y un árbol entero a cada lado: para cuando el dibujo va en una columna. */
export const sketchTowerViewBox = '170 120 900 650';

/** El grosor del trazo: contorno, detalle, línea fina, sombreado y vegetación. */
export type SketchKind = 'main' | 'detail' | 'fine' | 'hatch' | 'veg';
export interface SketchPath {
  d: string;
  k: SketchKind;
}

function mulberry32(seed: number) {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261121);
const jit = (a: number) => (rnd() * 2 - 1) * a;
const f = (n: number) => n.toFixed(1);
const range = (from: number, to: number, step: number) => {
  const out: number[] = [];
  for (let x = from; x <= to + 1e-6; x += step) out.push(x);
  return out;
};

const paths: SketchPath[] = [];
const add = (k: SketchKind, ...ds: string[]) => {
  const d = ds.join('');
  if (d) paths.push({ d, k });
};

/** Un trazo recto a mano: se pasa un poco de sus extremos, como en un croquis, y se curva apenas. */
const ln = (x1: number, y1: number, x2: number, y2: number, over = 3) => {
  const L = Math.hypot(x2 - x1, y2 - y1) || 1;
  const ux = (x2 - x1) / L;
  const uy = (y2 - y1) / L;
  const o1 = over * (0.3 + rnd() * 0.9);
  const o2 = over * (0.3 + rnd() * 0.9);
  const ax = x1 - ux * o1;
  const ay = y1 - uy * o1;
  const bx = x2 + ux * o2;
  const by = y2 + uy * o2;
  const bend = jit(Math.min(1.1, L / 120));
  return `M${f(ax)} ${f(ay)}Q${f((ax + bx) / 2 - uy * bend)} ${f((ay + by) / 2 + ux * bend)} ${f(bx)} ${f(by)}`;
};
const rect = (x: number, y: number, w: number, h: number, over = 3) =>
  ln(x, y, x + w, y, over) + ln(x + w, y, x + w, y + h, over) + ln(x + w, y + h, x, y + h, over) + ln(x, y + h, x, y, over);
const hl = (x1: number, x2: number, y: number, over = 2) => ln(x1, y, x2, y, over);
const vl = (x: number, y1: number, y2: number, over = 1.5) => ln(x, y1, x, y2, over);

/** Sombreado a 45° dentro de un rectángulo, recortado a sus bordes. */
const hatch = (x: number, y: number, w: number, h: number, gap: number) => {
  let d = '';
  for (let c = -h; c < w; c += gap) {
    let x1 = x + c;
    let y1 = y + h;
    let x2 = x + c + h;
    let y2 = y;
    if (x1 < x) {
      y1 -= x - x1;
      x1 = x;
    }
    if (x2 > x + w) {
      y2 += x2 - (x + w);
      x2 = x + w;
    }
    if (x2 - x1 > 1) d += `M${f(x1)} ${f(y1)}L${f(x2)} ${f(y2)}`;
  }
  return d;
};

/** Dos reflejos diagonales cortos en un vidrio, arriba a la izquierda. */
const glint = (x: number, y: number, w: number, h: number) => {
  const s = Math.min(w, h) * 0.42;
  return `M${f(x + 5)} ${f(y + 5 + s)}L${f(x + 5 + s)} ${f(y + 5)}M${f(x + 9)} ${f(y + 5 + s * 0.8)}L${f(x + 9 + s * 0.8)} ${f(y + 5)}`;
};

/** Una ventana: marco, parteluces, contramarco fino y, a veces, reflejos y cortina. */
const windowUnit = (x: number, y: number, w: number, h: number, panes: number, { glints = true, curtain = false } = {}) => {
  const pw = w / panes;
  add('detail', rect(x, y, w, h, 2.5), ...range(1, panes - 1, 1).map((i) => vl(x + pw * i, y, y + h, 1)));
  let fine = `M${f(x + 2.5)} ${f(y + 2.5)}H${f(x + w - 2.5)}`;
  if (glints) fine += glint(x + pw * Math.floor(rnd() * panes), y, pw, h);
  if (curtain) fine += [3.5, 6, 8].map((o) => `M${f(x + o)} ${f(y + 4)}V${f(y + h - 3)}`).join('');
  add('fine', fine);
};

/** Un contorno de lóbulos (la copa de un árbol, un arbusto): puntos sobre una elipse ondulada unidos por arcos que
 *  se abren hacia afuera. `from`/`to` (en radianes) dibujan solo un tramo, para los contornos de sombra. */
const lobes = (cx: number, cy: number, rx: number, ry: number, n: number, from = 0, to = Math.PI * 2, bulge = 0.42) => {
  const p1 = rnd() * 6.28;
  const p2 = rnd() * 6.28;
  const steps = Math.max(3, Math.round((n * (to - from)) / (Math.PI * 2)));
  const pts: [number, number][] = [];
  for (let i = 0; i <= steps; i++) {
    const a = from + ((to - from) * i) / steps + (i > 0 && i < steps ? jit(0.05) : 0);
    const m = 0.88 + 0.08 * Math.sin(a * 3 + p1) + 0.05 * Math.sin(a * 5 + p2) + jit(0.03);
    pts.push([cx + Math.cos(a) * rx * m, cy + Math.sin(a) * ry * m]);
  }
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
  for (let i = 0; i < steps; i++) {
    const [x1, y1] = pts[i];
    const [x2, y2] = pts[i + 1];
    const mx = (x1 + x2) / 2;
    const my = (y1 + y2) / 2;
    const L = Math.hypot(mx - cx, my - cy) || 1;
    const b = Math.hypot(x2 - x1, y2 - y1) * (bulge * (0.7 + rnd() * 0.6));
    d += `Q${f(mx + ((mx - cx) / L) * b)} ${f(my + ((my - cy) / L) * b)} ${f(x2)} ${f(y2)}`;
  }
  return d;
};

/** Una copa de árbol de dibujante: contorno de lóbulos irregulares y, del lado de la sombra (abajo a la derecha),
 *  dos contornos interiores más chicos y unos mechones de hojas que le dan volumen. */
const canopy = (cx: number, cy: number, rx: number, ry: number) => {
  const n = 15 + Math.floor(rnd() * 5);
  add('veg', lobes(cx, cy, rx, ry, n));
  let shade = lobes(cx + rx * 0.06, cy + ry * 0.05, rx * 0.76, ry * 0.74, n + 2, -0.35, 2.25, 0.36);
  shade += lobes(cx + rx * 0.12, cy + ry * 0.1, rx * 0.5, ry * 0.5, n, 0.1, 1.9, 0.32);
  for (let k = 0; k < Math.round((rx * ry) / 900); k++) {
    const a = -0.2 + rnd() * 2.2;
    const r = 0.25 + rnd() * 0.5;
    const x = cx + Math.cos(a) * rx * r;
    const y = cy + Math.sin(a) * ry * r;
    const sz = 2.6 + rnd() * 2.4;
    shade += `M${f(x)} ${f(y)}q${f(sz * 0.5)} ${f(-sz * 0.6)} ${f(sz)} 0q${f(sz * 0.5)} ${f(-sz * 0.6)} ${f(sz)} 0`;
  }
  add('fine', shade);
};

/** Un árbol: el tronco que se abre en ramas hacia la copa. */
const tree = (cx: number, cy: number, rx: number, ry: number, base: number) => {
  const top = cy + ry * 0.35;
  add(
    'veg',
    `M${f(cx - 3.2)} ${base}Q${f(cx - 2)} ${f((base + top) / 2)} ${f(cx - 1.4)} ${f(top)}`,
    `M${f(cx + 3.2)} ${base}Q${f(cx + 2.4)} ${f((base + top) / 2)} ${f(cx + 1.6)} ${f(top)}`,
    `M${f(cx)} ${f(top + 6)}Q${f(cx - 8)} ${f(top - 8)} ${f(cx - 16)} ${f(top - 20)}`,
    `M${f(cx + 0.5)} ${f(top + 2)}Q${f(cx + 9)} ${f(top - 12)} ${f(cx + 13)} ${f(top - 26)}`,
  );
  canopy(cx, cy, rx, ry);
};

/** Una palmera: tronco con sus anillos y una corona de hojas largas que suben y caen en arco, con los foliolos
 *  colgando por su peso; abajo de la corona, un par de hojas secas. */
const palm = (bx: number, by: number, tx: number, ty: number) => {
  const cx = tx + (tx - bx) * 0.5 + 7;
  const cy = (by + ty) / 2;
  const at = (t: number) => {
    const u = 1 - t;
    return [u * u * bx + 2 * u * t * cx + t * t * tx, u * u * by + 2 * u * t * cy + t * t * ty] as const;
  };
  const edge = (o0: number, o1: number) => `M${f(bx + o0)} ${by}Q${f(cx + (o0 + o1) / 2)} ${f(cy)} ${f(tx + o1)} ${f(ty + 4)}`;
  add('veg', edge(-4.6, -2.8), edge(4.6, 2.8));
  add(
    'fine',
    range(0.06, 0.94, 0.04)
      .map((t) => {
        const [x, y] = at(t);
        const w = 4.6 - 1.8 * t;
        return `M${f(x - w)} ${f(y)}q${f(w)} ${f(1.6)} ${f(w * 2)} ${f(-0.3)}`;
      })
      .join(''),
  );
  // Las hojas secas, colgando pegadas al tronco.
  add('fine', `M${f(tx - 2)} ${f(ty + 3)}q${f(-7)} ${f(10)} ${f(-6)} ${f(28)}M${f(tx + 2)} ${f(ty + 3)}q${f(6)} ${f(12)} ${f(4)} ${f(26)}`);
  // Ninguna hoja sale vertical: las de arriba son más cortas y se abren hacia su lado antes de caer.
  const fronds = [-164, -140, -118, -100, -80, -62, -40, -16, 168, 192];
  for (const deg of fronds) {
    const a = ((deg + jit(4)) * Math.PI) / 180;
    const up = Math.abs(Math.sin(a));
    const len = (70 + rnd() * 26) * (1 - up * 0.22);
    const dir = Math.sign(Math.cos(a)) || 1;
    const cos = dir * Math.max(Math.abs(Math.cos(a)), 0.42);
    const side = Math.abs(cos);
    const p1 = [tx + cos * len * 0.3, ty + Math.sin(a) * len * 0.42] as const;
    const p2 = [tx + cos * len * 0.72, ty + Math.sin(a) * len * 0.46 - len * 0.04] as const;
    const p3 = [tx + cos * len * 0.98, ty + Math.sin(a) * len * 0.22 + len * (0.26 + 0.3 * side)] as const;
    const q = (t: number) => {
      const u = 1 - t;
      const b0 = u * u * u;
      const b1 = 3 * u * u * t;
      const b2 = 3 * u * t * t;
      const b3 = t * t * t;
      return [b0 * tx + b1 * p1[0] + b2 * p2[0] + b3 * p3[0], b0 * ty + b1 * p1[1] + b2 * p2[1] + b3 * p3[1]] as const;
    };
    let leaflets = '';
    for (const t of range(0.14, 0.97, 0.048)) {
      const [px, py] = q(t);
      const [nx, ny] = q(Math.min(1, t + 0.02));
      const L = Math.hypot(nx - px, ny - py) || 1;
      const ux = (nx - px) / L;
      const uy = (ny - py) / L;
      const l = 15 * (1 - t * 0.55) * (0.85 + rnd() * 0.3);
      for (const s of [1, -1]) {
        // Cuelgan: un poco hacia la punta, un poco hacia su lado y sobre todo hacia abajo.
        const dx = ux * 0.35 - uy * s * 0.45;
        const dy = 0.95 + uy * 0.2;
        const k = l / (Math.hypot(dx, dy) || 1);
        leaflets += `M${f(px)} ${f(py)}q${f(dx * k * 0.35 + s * 0.6)} ${f(dy * k * 0.45)} ${f(dx * k)} ${f(dy * k)}`;
      }
    }
    add('veg', `M${f(tx)} ${f(ty)}C${f(p1[0])} ${f(p1[1])} ${f(p2[0])} ${f(p2[1])} ${f(p3[0])} ${f(p3[1])}`);
    add('fine', leaflets);
  }
};

/** Un ciprés: una flama alta con el borde en lóbulos chicos y trazos verticales del lado de la sombra. */
const cypress = (cx: number, base: number, top: number, w: number) => {
  const h = base - top;
  const half = (s: number) => (w / 2) * Math.sin(Math.PI * Math.min(1, 0.08 + s * 0.98) ** 0.75) * (s < 0.12 ? 0.9 : 1);
  const side = (dir: 1 | -1) => {
    let d = `M${f(cx)} ${f(top)}`;
    let prev: [number, number] = [cx, top];
    for (let s = 0.06; s <= 1.001; s += 0.06 + rnd() * 0.03) {
      const y = top + h * Math.min(1, s);
      const x = cx + dir * half(Math.min(1, s)) * (0.9 + rnd() * 0.14);
      const mx = (prev[0] + x) / 2 + dir * (2 + rnd() * 3.5);
      d += `Q${f(mx)} ${f((prev[1] + y) / 2)} ${f(x)} ${f(y)}`;
      prev = [x, y];
    }
    return d;
  };
  add('veg', side(-1), side(1));
  add(
    'fine',
    [0.14, 0.26, 0.36]
      .map((k) => {
        let d = `M${f(cx + w * k)} ${f(top + h * (0.2 + k * 0.5))}`;
        for (let y = top + h * (0.2 + k * 0.5) + 14; y < base - 4; y += 14) d += `Q${f(cx + w * k + jit(3) + 3)} ${f(y - 7)} ${f(cx + w * k + jit(1.5))} ${f(y)}`;
        return d;
      })
      .join(''),
  );
};

/** Un arbusto bajo al pie de un muro. */
const shrub = (cx: number, base: number, rx: number, ry: number) => canopy(cx, base - ry * 0.85, rx, ry);

/** Una persona a escala, de pie: cabeza y una silueta con hombros, cintura y piernas, como las de un plano. */
const person = (x: number, base: number, h: number) => {
  const y = (k: number) => f(base - h * k);
  add(
    'detail',
    `M${f(x - 2.9)} ${y(0.9)}a2.9 2.9 0 1 0 5.8 0a2.9 2.9 0 1 0 -5.8 0`,
    `M${f(x - 1.3)} ${y(0.8)}L${f(x - 4.6)} ${y(0.75)}L${f(x - 4)} ${y(0.5)}L${f(x - 3.4)} ${y(0.44)}L${f(x - 3.1)} ${base}L${f(x - 1.2)} ${base}L${f(x + 0.2)} ${y(0.36)}L${f(x + 1.4)} ${base}L${f(x + 3.4)} ${base}L${f(x + 3.6)} ${y(0.44)}L${f(x + 4.2)} ${y(0.5)}L${f(x + 4.8)} ${y(0.75)}L${f(x + 1.4)} ${y(0.8)}Z`,
  );
};

/** Pasto: matas de dos o tres hojas a lo largo del suelo. */
const grass = (x1: number, x2: number, y: number) => {
  let d = '';
  for (let x = x1; x < x2; x += 7 + rnd() * 9) {
    const n = 2 + Math.floor(rnd() * 2);
    for (let i = 0; i < n; i++) {
      const h = 3 + rnd() * 4.5;
      const lean = jit(2.2);
      d += `M${f(x + i * 1.6)} ${f(y)}q${f(lean * 0.4)} ${f(-h * 0.6)} ${f(lean)} ${f(-h)}`;
    }
  }
  return d;
};

// ── El suelo: la calle, la banqueta y la sombra que deja la base ────────────────────────────────────────────
add('main', hl(-100, 1340, 722, 0));
add('detail', hl(-100, 1340, 734, 0));
add('hatch', ...[725, 728, 731].map((y) => hl(420, 830, y, 0)));

// ── Las bardas del jardín, con su remate ───────────────────────────────────────────────────────────────────
add('detail', rect(75, 652, 353, 34), rect(822, 652, 206, 34));
add('fine', hl(75, 428, 657, 0), hl(822, 1028, 657, 0));

// ── La base: muros de piedra con sus juntas, el portón de lamas, el vestíbulo y la puerta ──────────────────
add('main', rect(428, 648, 394, 74));
add(
  'fine',
  ...[667, 686, 705].flatMap((y, i) => [
    hl(428, 573, y, 0),
    hl(770, 822, y, 0),
    ...range(440 + (i % 2) * 18, 560, 36).map((x) => vl(x, y - 19, y, 0)),
    ...range(780 + (i % 2) * 14, 816, 28).map((x) => vl(x, y - 19, y, 0)),
  ]),
);
add('detail', rect(575, 656, 85, 66, 2));
add('hatch', ...range(661, 718, 4.5).map((y) => hl(577, 658, y, 0)));
windowUnit(662, 656, 73, 66, 3);
add('detail', rect(737, 656, 31, 66, 2), vl(742, 684, 694, 0));

// ── La torre: su contorno, el remate y la aleta lateral ────────────────────────────────────────────────────
add('main', rect(462, 160, 316, 488, 4));
add('detail', hl(466, 774, 172), hl(462, 778, 165, 1));
add('main', rect(778, 210, 14, 175, 3));
add('hatch', hatch(778, 210, 14, 175, 5));

// ── Los dos pisos de arriba: la caja de vidrio, la pérgola, el salón de vidrio, las jardineras y la terraza ─
add('main', vl(567, 172, 352, 2));
windowUnit(470, 212, 93, 55, 4, { curtain: true });
add('detail', hl(466, 567, 278), hl(466, 567, 283, 1));
windowUnit(470, 290, 93, 52, 4);
add('main', rect(570, 178, 204, 10, 3));
add('detail', ...range(578, 768, 8.5).map((x) => vl(x, 188, 224, 0.5)));
add('hatch', hatch(572, 226, 200, 16, 4));
windowUnit(574, 245, 174, 50, 4, { curtain: true });
add('detail', rect(572, 298, 202, 20, 2));
// El follaje de las jardineras: una franja continua de lóbulos de distintos tamaños, con hojas que caen por el borde.
{
  // El contorno nunca vuelve a la base: los valles quedan arriba, como una mata continua y no una cenefa.
  let d = 'M575 299Q577 291 582 290';
  let x = 582;
  while (x < 764) {
    const nx = Math.min(768, x + 6 + rnd() * 12);
    d += `Q${f((x + nx) / 2 + jit(2))} ${f(299 - 10 - rnd() * 10)} ${f(nx)} ${f(299 - 4 - rnd() * 6)}`;
    x = nx;
  }
  d += 'Q772 292 773 299';
  add('veg', d);
  add('fine', ...range(584, 762, 13).map((x0) => `M${f(x0 + jit(3))} 300q${f(jit(2))} ${f(4 + rnd() * 3)} ${f(jit(3))} ${f(7 + rnd() * 6)}`));
}
add('detail', rect(572, 318, 202, 32, 2), hl(572, 774, 324, 0));
add('fine', ...range(590, 760, 34).map((x) => vl(x, 324, 350, 0)), glint(600, 324, 60, 26));
add('main', hl(462, 778, 350), hl(462, 778, 357, 1));
add('hatch', hatch(515, 358, 207, 6, 3));

// ── Las bandas de madera del frente, con sus duelas ────────────────────────────────────────────────────────
add('detail', rect(466, 358, 48, 290, 2), rect(724, 358, 48, 290, 2));
add('hatch', ...range(471, 510, 5).map((x) => vl(x, 360, 646, 0)), ...range(729, 768, 5).map((x) => vl(x, 360, 646, 0)));

// ── Los departamentos: cuatro pisos de ventanas, losas con su sombra y los barandales de vidrio ────────────
const rows: [number, number, boolean][] = [
  [367, 422, true],
  [443, 500, true],
  [518, 575, false],
  [594, 645, false],
];
rows.forEach(([top, bottom, balcony], i) => {
  windowUnit(517, top, 46, bottom - top, 2, { curtain: i % 2 === 0 });
  windowUnit(572, top, 92, bottom - top, 3);
  windowUnit(674, top, 46, bottom - top, 2, { curtain: i % 2 === 1 });
  if (balcony) {
    const rail = top + 28;
    add('detail', rect(512, rail, 212, bottom - rail, 2), hl(510, 726, rail - 3, 1));
    add('fine', ...range(546, 700, 36).map((x) => vl(x, rail, bottom, 0)), glint(530, rail, 70, bottom - rail));
  }
  if (i < rows.length - 1) {
    const slab = bottom + 7;
    add('detail', hl(515, 722, slab - 2), hl(515, 722, slab + 4, 1));
    add('hatch', hatch(515, slab + 5, 207, 5, 3));
  }
});

// ── La vegetación: palmeras junto a la torre, árboles enteros a cada lado, cipreses al fondo y arbustos ────
palm(434, 650, 424, 410);
palm(800, 650, 796, 458);
tree(255, 566, 70, 62, 652);
tree(965, 560, 68, 60, 652);
tree(100, 582, 52, 48, 652);
for (const [i, x] of [1120, 1175, 1232, 1288].entries()) cypress(x, 652, 470 + (i % 2) * 34, 50);
shrub(395, 652, 20, 14);
shrub(452, 648, 16, 11);
shrub(846, 652, 18, 13);
add('fine', grass(-90, 420, 722), grass(830, 1330, 722));

// ── Escala: una persona junto al acceso ────────────────────────────────────────────────────────────────────
person(520, 721, 44);

export const sketchPaths: SketchPath[] = paths;
