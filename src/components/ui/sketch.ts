// El dibujo de la pantalla de carga y del concepto: la fachada de Kalún en línea, como un plano a lápiz (la
// idea del dibujo de fondo de Horizonte). Está trazado sobre el render frontal de noche (src/assets/fotos/fachada-noche.webp,
// 1364 × 768): cada medida es la de la foto, así el dibujo y el edificio coinciden. Va en el orden en que se
// dibuja: el suelo, la base, la torre, sus pisos, los detalles, las palmeras y los árboles.

/** El encuadre: la torre al centro de la pantalla (su eje está en x = 620). */
export const sketchViewBox = '-62 0 1364 768';
/** El encuadre cerrado: la torre con sus palmeras, para cuando el dibujo va en una columna. */
export const sketchTowerViewBox = '280 130 680 615';

const r = (x: number, y: number, w: number, h: number) => `M${x} ${y}h${w}v${h}h${-w}Z`;
const h = (x1: number, x2: number, y: number) => `M${x1} ${y}H${x2}`;
const v = (x: number, y1: number, y2: number) => `M${x} ${y1}V${y2}`;
const range = (from: number, to: number, step: number) => {
  const out: number[] = [];
  for (let x = from; x <= to; x += step) out.push(x);
  return out;
};

/** Una copa de árbol como una nube de arcos: el contorno festoneado de los dibujos de arquitecto. */
const canopy = (cx: number, cy: number, rx: number, ry: number, bumps: number) => {
  let d = '';
  for (let i = 0; i <= bumps; i++) {
    const a = (i / bumps) * Math.PI * 2 - Math.PI / 2;
    const x = cx + Math.cos(a) * rx;
    const y = cy + Math.sin(a) * ry;
    d += i === 0 ? `M${x.toFixed(1)} ${y.toFixed(1)}` : `A${(rx / bumps) * 2.2} ${(ry / bumps) * 2.2} 0 0 1 ${x.toFixed(1)} ${y.toFixed(1)}`;
  }
  return d;
};

/** Un ciprés: una forma alta de punta, con el borde en zigzag. */
const cypress = (cx: number, base: number, top: number, w: number) => {
  const steps = 9;
  let left = '';
  let right = '';
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const y = base - (base - top) * t;
    const half = (w / 2) * Math.sin(Math.PI * (1 - t) * 0.92 + 0.1) * (i % 2 ? 0.82 : 1);
    left += `${i === 0 ? 'M' : 'L'}${(cx - half).toFixed(1)} ${y.toFixed(1)}`;
    right = `L${(cx + half).toFixed(1)} ${y.toFixed(1)}${right}`;
  }
  return `${left}${right}`;
};

/** Una palmera: el tronco curvo y las hojas que caen en arco desde la copa. */
const palm = (x: number, base: number, top: number, lean: number) => {
  const tx = x + lean;
  const trunk = `M${x} ${base}C${x + 2} ${base - (base - top) * 0.4} ${tx - lean * 0.3} ${top + 40} ${tx} ${top}`;
  const fronds = [-150, -115, -80, -45, -10, 25].map((deg) => {
    const a = (deg * Math.PI) / 180;
    const len = 46;
    const ex = tx + Math.cos(a) * len;
    const ey = top + Math.sin(a) * len * 0.55 + 22;
    const mx = tx + Math.cos(a) * len * 0.55;
    const my = top + Math.sin(a) * len * 0.6 - 8;
    return `M${tx} ${top}Q${mx.toFixed(1)} ${my.toFixed(1)} ${ex.toFixed(1)} ${ey.toFixed(1)}`;
  });
  return [trunk, ...fronds];
};

export const sketchPaths: string[] = [
  // El suelo: la calle y la banqueta.
  h(-62, 1302, 722),
  h(-62, 1302, 734),
  // Las bardas del jardín a los lados.
  r(75, 652, 353, 34),
  r(822, 652, 206, 34),
  // La base: el muro, el portón del estacionamiento, el vestíbulo y su puerta.
  r(428, 648, 394, 74),
  r(575, 658, 85, 64),
  ...range(587, 650, 12).map((x) => v(x, 662, 718)),
  r(662, 658, 108, 64),
  v(735, 658, 722),
  // La torre y su remate.
  r(462, 160, 316, 488),
  h(466, 774, 172),
  r(778, 210, 14, 175),
  // Los dos pisos de arriba: la caja de vidrio a la izquierda.
  v(567, 172, 352),
  r(470, 215, 93, 50),
  ...[493, 517, 540].map((x) => v(x, 215, 265)),
  h(466, 567, 278),
  r(470, 290, 93, 52),
  ...[493, 517, 540].map((x) => v(x, 290, 342)),
  // La pérgola, el salón de vidrio, las jardineras y el barandal de la terraza.
  r(572, 180, 200, 10),
  ...range(580, 764, 12).map((x) => v(x, 190, 220)),
  r(572, 245, 178, 50),
  ...[616, 660, 705].map((x) => v(x, 245, 295)),
  h(572, 772, 300),
  ...range(600, 750, 26).map((x) => `M${x} 300q6 -14 13 -2q6 -12 13 0`),
  r(572, 318, 200, 32),
  h(462, 778, 352),
  // Las bandas de madera del frente.
  r(466, 355, 49, 293),
  ...range(474, 508, 8).map((x) => v(x, 358, 645)),
  r(722, 355, 50, 293),
  ...range(730, 766, 8).map((x) => v(x, 358, 645)),
  // Los departamentos: cuatro pisos de ventanas con sus parteluces, losas y barandales de vidrio.
  ...[
    [367, 422],
    [443, 500],
    [518, 575],
    [594, 645],
  ].flatMap(([top, bottom]) => [r(515, top, 207, bottom - top), ...[568, 618, 670].map((x) => v(x, top, bottom))]),
  h(512, 724, 395),
  h(512, 724, 470),
  ...[430, 506, 582].map((y) => h(515, 722, y)),
  // Las palmeras junto a la torre.
  ...palm(432, 648, 405, -6),
  ...palm(800, 648, 452, -3),
  // Los árboles del jardín y los cipreses del fondo.
  canopy(55, 560, 60, 52, 11),
  v(55, 610, 718),
  canopy(215, 575, 75, 62, 13),
  v(215, 636, 718),
  canopy(345, 600, 62, 52, 11),
  v(345, 650, 700),
  canopy(935, 560, 72, 58, 13),
  v(935, 618, 718),
  ...[1060, 1120, 1185, 1245, 1300].map((x, i) => cypress(x, 650, 470 + (i % 2) * 30, 52)),
];
