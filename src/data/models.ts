import type { Localized } from '../i18n';

// Los cuatro modelos y el penthouse, con los datos del sitio actual. Los niveles alimentan el esquema
// del edificio (Departamentos): son rangos publicados, no la posición de cada unidad.
export type ModelId = 't01' | 't02' | 't04' | 't03' | 'ph';

export interface Spec {
  label: Localized;
  value: Localized;
}

/** Una cifra de la ficha, a la manera de las fichas de Horizonte: el número grande y su palabra chica. */
export interface Figure {
  n: string;
  label: Localized;
}

/** Las plantas redibujadas (render/planos.py → src/assets/planos/<id>.svg y src/data/planos.json). */
export type PlanId = 't01' | 't02' | 't03' | 't04' | 'ph-pb' | 'ph-pa' | 'roof';

export interface Model {
  id: ModelId;
  /** La ruta de su página: /departamentos/<slug> y /en/departamentos/<slug> (las rutas se llaman igual). */
  slug: string;
  /** Sus plantas, de abajo arriba; el penthouse tiene dos. */
  plans: PlanId[];
  name: Localized;
  /** Nombre corto para el selector. */
  short: Localized;
  units: number;
  /** Niveles que ocupa (1 a 5); el penthouse usa 'ph'. */
  levels: readonly number[] | 'ph';
  /** Las cifras grandes de la ficha: solo lo que publica Kalún (recámaras, baños, niveles). Sin metros: no están publicados. */
  figures: Figure[];
  specs: Spec[];
  note: Localized;
  /** Superficie de los planos, a ejes (m²): POR CONFIRMAR, no se publica mientras `areasConfirmed` sea false. */
  area: Area;
}

/** Lo techado y, si lo tiene, lo exterior (terraza). `null`: falta medirlo en los planos. */
export interface Area {
  interior: number | null;
  outdoor?: number;
}

/** Las superficies salen de los planos (12.80 × 3.975 m, 12.00 × 8.025 m y las dos plantas del penthouse, a ejes); el cliente no las ha confirmado. */
export const areasConfirmed = false;

const parking1: Spec = { label: { es: 'Estacionamiento', en: 'Parking' }, value: { es: '1 cajón techado', en: '1 covered space' } };
const parking2: Spec = { label: { es: 'Estacionamiento', en: 'Parking' }, value: { es: '2 cajones techados', en: '2 covered spaces' } };

export const models: Model[] = [
  {
    id: 't01',
    slug: 'loft',
    plans: ['t01'],
    name: { es: 'Loft con balcón', en: 'Loft with balcony' },
    short: { es: 'Loft', en: 'Loft' },
    units: 7,
    levels: [1, 2, 3, 4, 5],
    figures: [{ n: '1', label: { es: 'baño', en: 'bath' } }, { n: '1', label: { es: 'balcón', en: 'balcony' } }],
    specs: [
      { label: { es: 'Distribución', en: 'Layout' }, value: { es: 'Espacio abierto', en: 'Open plan' } },
      { label: { es: 'Exterior', en: 'Outdoor' }, value: { es: 'Balcón privado', en: 'Private balcony' } },
      parking1,
      { label: { es: 'Ubicación', en: 'Position' }, value: { es: 'Lado jardín · niveles 1 a 5', en: 'Garden side · floors 1–5' } },
    ],
    note: { es: 'Ideal para una persona o pareja.', en: 'Ideal for one person or a couple.' },
    area: { interior: 51 },
  },
  {
    id: 't02',
    slug: '1-recamara',
    plans: ['t02'],
    name: { es: '1 recámara con balcón', en: '1 bedroom with balcony' },
    short: { es: '1 recámara', en: '1 bedroom' },
    units: 4,
    levels: [1, 2, 3, 4],
    figures: [{ n: '1', label: { es: 'recámara', en: 'bedroom' } }, { n: '1', label: { es: 'baño', en: 'bath' } }],
    specs: [
      { label: { es: 'Exterior', en: 'Outdoor' }, value: { es: 'Balcón privado', en: 'Private balcony' } },
      parking1,
      { label: { es: 'Ubicación', en: 'Position' }, value: { es: 'Lado calle · niveles 1 a 4', en: 'Street side · floors 1–4' } },
    ],
    note: { es: 'Sala-comedor más amplia y recámara con mayor privacidad.', en: 'Larger living-dining area and a more private bedroom.' },
    area: { interior: 51 },
  },
  {
    id: 't04',
    slug: '2-recamaras',
    plans: ['t04'],
    name: { es: '2 recámaras con balcón', en: '2 bedrooms with balcony' },
    short: { es: '2 recámaras', en: '2 bedrooms' },
    units: 6,
    levels: [2, 3, 4, 5],
    figures: [{ n: '2', label: { es: 'recámaras', en: 'bedrooms' } }, { n: '2', label: { es: 'baños', en: 'baths' } }],
    specs: [
      { label: { es: 'Exterior', en: 'Outdoor' }, value: { es: '2 balcones privados', en: '2 private balconies' } },
      parking2,
      { label: { es: 'Ubicación', en: 'Position' }, value: { es: 'Niveles 2 a 5', en: 'Floors 2–5' } },
    ],
    note: { es: 'Recámaras separadas por el área social; cocina con lavandería.', en: 'Bedrooms separated by the living area; kitchen with laundry.' },
    area: { interior: 96 },
  },
  {
    id: 't03',
    slug: 'con-terraza',
    plans: ['t03'],
    name: { es: '2 recámaras con terraza', en: '2 bedrooms with terrace' },
    short: { es: 'Con terraza', en: 'With terrace' },
    units: 2,
    levels: [1],
    figures: [{ n: '2', label: { es: 'recámaras', en: 'bedrooms' } }, { n: '2', label: { es: 'baños', en: 'baths' } }],
    specs: [
      { label: { es: 'Exterior', en: 'Outdoor' }, value: { es: 'Terraza privada al jardín y balcón', en: 'Private garden terrace and balcony' } },
      parking2,
      { label: { es: 'Ubicación', en: 'Position' }, value: { es: 'Nivel 1, terraza al jardín', en: 'Floor 1, garden terrace' } },
    ],
    note: { es: 'Jardín sin mantenerlo, dentro de la ciudad.', en: 'A garden without the upkeep, inside the city.' },
    area: { interior: 96, outdoor: 15 },
  },
  {
    id: 'ph',
    slug: 'penthouse',
    plans: ['ph-pb', 'ph-pa'],
    name: { es: 'Penthouse', en: 'Penthouse' },
    short: { es: 'Penthouse', en: 'Penthouse' },
    units: 1,
    levels: 'ph',
    figures: [{ n: '3', label: { es: 'recámaras', en: 'bedrooms' } }, { n: '2', label: { es: 'niveles', en: 'floors' } }],
    specs: [
      { label: { es: 'Niveles', en: 'Floors' }, value: { es: 'En lo más alto del edificio', en: 'At the very top of the building' } },
      { label: { es: 'Exterior', en: 'Outdoor' }, value: { es: 'Alberca privada y terraza', en: 'Private pool and terrace' } },
      { label: { es: 'Recámaras', en: 'Bedrooms' }, value: { es: 'Principal con vestidor y 2 más', en: 'Main with walk-in closet, plus 2' } },
      parking2,
    ],
    note: { es: 'Con sala de TV. Precio por solicitud.', en: 'With a TV room. Price on request.' },
    // A ejes, en sus dos láminas (DEM-ARQ-114 y 115): ~130 m² en el nivel 5 y ~124 en el 6, sin el vacío de la doble
    // altura y con la escalera en los dos. Afuera, la terraza con la alberca; sus dos balcones (~5 m² cada uno) aparte.
    area: { interior: 254, outdoor: 36 },
  },
];

export const modelPath = (m: Model) => `/departamentos/${m.slug}`;

export const modelById = (id: ModelId) => {
  const m = models.find((x) => x.id === id);
  if (!m) throw new Error(`Modelo desconocido: ${id}`);
  return m;
};
