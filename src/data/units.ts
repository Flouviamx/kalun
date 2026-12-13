import type { ModelId } from './models';

// Las 20 unidades, una por una, según las plantas de los planos de Cabrera Arqs (DEM-ARQ-104 a 109): qué modelo va en
// cada lugar de cada nivel. POR CONFIRMAR con el cliente: mientras `unitsConfirmed` sea false, el sitio no publica la
// numeración ni la posición de una unidad (la maqueta sigue encendiendo niveles, como hoy).
//
// Cada nivel tiene dos alas separadas por el núcleo (escalera, elevador y el patio-jardín): la del jardín, al fondo
// del lote, y la de la calle. En cada ala, la fila 1 es la angosta (3.975 m, a ejes) y las filas 2 y 3, las del lado
// ancho (8.025 m): un departamento de 2 recámaras la ocupa entera y, en el nivel 3, dos lofts la parten.
// El número (nivel y lugar, 101 a 502) es una propuesta nuestra para nombrarlas: en los planos no tienen número.

export const unitsConfirmed = false;

export type Wing = 'jardin' | 'calle';

export interface Unit {
  /** Propuesta: el nivel y su lugar en él (primero el ala del jardín, de la fila 1 a la 3; luego la de la calle). */
  id: string;
  /** Nivel de los planos (1 a 5); el penthouse sube al 6. */
  level: 1 | 2 | 3 | 4 | 5;
  model: ModelId;
  wing: Wing;
  row: 1 | 2 | 3;
}

const u = (id: string, level: Unit['level'], model: ModelId, wing: Wing, row: Unit['row']): Unit => ({
  id,
  level,
  model,
  wing,
  row,
});

export const units: Unit[] = [
  // Nivel 01 (+2.95): los dos de 2 recámaras con terraza al jardín del nivel.
  u('101', 1, 't01', 'jardin', 1),
  u('102', 1, 't03', 'jardin', 2),
  u('103', 1, 't02', 'calle', 1),
  u('104', 1, 't03', 'calle', 2),
  // Nivel 02 (+6.10)
  u('201', 2, 't01', 'jardin', 1),
  u('202', 2, 't04', 'jardin', 2),
  u('203', 2, 't02', 'calle', 1),
  u('204', 2, 't04', 'calle', 2),
  // Nivel 03 (+9.25): en el ala del jardín, tres lofts.
  u('301', 3, 't01', 'jardin', 1),
  u('302', 3, 't01', 'jardin', 2),
  u('303', 3, 't01', 'jardin', 3),
  u('304', 3, 't02', 'calle', 1),
  u('305', 3, 't04', 'calle', 2),
  // Nivel 04 (+12.40)
  u('401', 4, 't01', 'jardin', 1),
  u('402', 4, 't04', 'jardin', 2),
  u('403', 4, 't02', 'calle', 1),
  u('404', 4, 't04', 'calle', 2),
  // Nivel 05 (+15.55): el penthouse ocupa el ala de la calle y sube al nivel 06 (+18.70), donde el ala del jardín
  // es el roof de amenidades.
  u('501', 5, 't01', 'jardin', 1),
  u('502', 5, 't04', 'jardin', 2),
  u('PH', 5, 'ph', 'calle', 1),
];
