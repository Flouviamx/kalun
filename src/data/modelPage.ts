import type { Lang } from '../i18n';
import type { Model } from './models';
import { site } from './site';

// La página de cada modelo (/departamentos/<slug>): su plano redibujado, su ficha, dónde está en el edificio y
// los otros modelos. Las cifras y la ficha salen de models.ts; aquí solo va lo que dice la página.

/** Los cuartos que nombra un plano (src/data/planos.json › labels › room). */
export type Room =
  | 'recamara'
  | 'principal'
  | 'dormir'
  | 'sala'
  | 'bano'
  | 'medio'
  | 'cocina'
  | 'lavado'
  | 'balcon'
  | 'terraza'
  | 'alberca'
  | 'vestidor'
  | 'tv'
  | 'vacio'
  | 'comun'
  | 'gimnasio'
  | 'coworking';

interface ModelPageCopy {
  meta: { title: (m: Model) => string; description: (m: Model) => string };
  /** El regreso a la lista de modelos de la portada. */
  back: string;
  /** El selector de arriba, que lleva a los otros modelos. */
  switcher: string;
  plan: {
    a: string;
    b: string;
    note: string;
    /** El cambio de planta del penthouse: sus dos niveles. */
    floors: { label: string; names: [string, string] };
    fullscreen: string;
    exitFullscreen: string;
    /** El texto alterno del plano (los cuartos se leen aparte). */
    alt: (m: Model, floor?: string) => string;
  };
  rooms: Record<Room, string>;
  specs: string;
  /** Lo que vale para todos los modelos y ya publica Kalún: la entrega y el plazo mínimo (site.ts). */
  always: { label: string; value: string }[];
  where: string;
  others: { a: string; b: string; see: string };
  /** El enlace de cada ficha de la portada a su página. */
  seeModel: string;
}

export const modelPage: Record<Lang, ModelPageCopy> = {
  es: {
    meta: {
      title: (m) => `${m.name.es} · Kalún Apartments`,
      description: (m) => `${m.name.es} amueblado en renta en Campestre, Mérida: su plano, su ficha y en qué niveles está. ${m.note.es}`,
    },
    back: 'Departamentos',
    switcher: 'Los modelos',
    plan: {
      a: 'El plano.',
      b: 'Cada cuarto en su lugar.',
      note: 'Plano ilustrativo, sin escala.',
      floors: { label: 'Planta', names: ['Nivel 5', 'Nivel 6'] },
      fullscreen: 'Ver el plano en pantalla completa',
      exitFullscreen: 'Salir de pantalla completa',
      alt: (m, floor) => `Plano: ${m.name.es}${floor ? `, ${floor.toLowerCase()}` : ''}`,
    },
    rooms: {
      recamara: 'Recámara',
      principal: 'Recámara principal',
      dormir: 'Zona de dormir',
      sala: 'Sala-comedor',
      bano: 'Baño',
      medio: 'Medio baño',
      cocina: 'Cocina',
      lavado: 'Lavado',
      balcon: 'Balcón',
      terraza: 'Terraza',
      alberca: 'Alberca',
      vestidor: 'Vestidor',
      tv: 'Sala de TV',
      vacio: 'Doble altura',
      comun: 'Terraza con barra',
      gimnasio: 'Gimnasio',
      coworking: 'Coworking',
    },
    specs: 'Lo que tiene',
    always: [
      { label: 'Entrega', value: 'Amueblado y equipado' },
      { label: 'Plazo mínimo', value: `${site.minLeaseMonths} meses` },
    ],
    where: 'Dónde está en el edificio',
    others: { a: 'Los otros modelos.', b: 'Todos amueblados.', see: 'Ver el modelo' },
    seeModel: 'Ver el plano y la ficha',
  },
  en: {
    meta: {
      title: (m) => `${m.name.en} · Kalún Apartments`,
      description: (m) => `Furnished ${m.name.en.toLowerCase()} for rent in Campestre, Mérida: its floor plan, details and the floors it is on. ${m.note.en}`,
    },
    back: 'Apartments',
    switcher: 'The homes',
    plan: {
      a: 'The floor plan.',
      b: 'Every room in its place.',
      note: 'Illustrative plan, not to scale.',
      floors: { label: 'Floor', names: ['Floor 5', 'Floor 6'] },
      fullscreen: 'View the plan full screen',
      exitFullscreen: 'Exit full screen',
      alt: (m, floor) => `Floor plan: ${m.name.en}${floor ? `, ${floor.toLowerCase()}` : ''}`,
    },
    rooms: {
      recamara: 'Bedroom',
      principal: 'Main bedroom',
      dormir: 'Sleeping area',
      sala: 'Living-dining',
      bano: 'Bathroom',
      medio: 'Half bath',
      cocina: 'Kitchen',
      lavado: 'Laundry',
      balcon: 'Balcony',
      terraza: 'Terrace',
      alberca: 'Pool',
      vestidor: 'Walk-in closet',
      tv: 'TV room',
      vacio: 'Double height',
      comun: 'Terrace and bar',
      gimnasio: 'Gym',
      coworking: 'Coworking',
    },
    specs: 'What it has',
    always: [
      { label: 'Delivered', value: 'Furnished and equipped' },
      { label: 'Minimum lease', value: `${site.minLeaseMonths} months` },
    ],
    where: 'Where it is in the building',
    others: { a: 'The other homes.', b: 'All furnished.', see: 'See the home' },
    seeModel: 'See the plan and details',
  },
};
