import type { Lang } from '../i18n';
import { home } from './home';

// La página de Ubicación (/ubicacion): el mapa del norte de Mérida con trazo propio (render/mapa.py, de
// OpenStreetMap) y los tiempos en auto que publica Kalún (details.ts › destinations). Los nombres de los lugares
// son los que usa el sitio; el mapa solo pone dónde están.

type PlaceId = 'galerias' | 'altabrisa' | 'la-isla' | 'star-medica' | 'faro' | 'aeropuerto';
type ViaId = 'periferico' | 'montejo';

interface LocationPageCopy {
  meta: { title: string; description: string };
  a: string;
  b: string;
  lead: string;
  directions: string;
  map: string;
  places: Record<PlaceId, string>;
  vias: Record<ViaId, string>;
  times: string;
  note: string;
  attribution: string;
}

export const locationPage: Record<Lang, LocationPageCopy> = {
  es: {
    meta: {
      title: 'Ubicación · Kalún Apartments',
      description:
        'Kalún está en Campestre, al norte de Mérida: a 5 minutos del Periférico y de 10 a 15 de Altabrisa, La Isla, Galerías y los hospitales del norte. El mapa, la dirección y los tiempos en auto.',
    },
    a: 'Ubicación.',
    b: 'Campestre, al norte de Mérida.',
    lead: home.es.location.lead,
    directions: home.es.location.directions,
    map: 'Mapa del norte de Mérida: Kalún en Campestre, junto a Prolongación Montejo; al norte, el Periférico, el Faro del Mayab y La Isla; al poniente, Galerías, y al oriente, Plaza Altabrisa y Star Médica. El aeropuerto queda al sur, fuera del mapa.',
    places: {
      galerias: 'Galerías',
      altabrisa: 'Plaza Altabrisa',
      'la-isla': 'La Isla',
      'star-medica': 'Star Médica',
      faro: 'Faro del Mayab',
      aeropuerto: 'Aeropuerto',
    },
    vias: { periferico: 'Periférico', montejo: 'Prolongación Montejo' },
    times: 'En auto, desde Kalún',
    note: home.es.location.note,
    attribution: 'Mapa: © colaboradores de OpenStreetMap',
  },
  en: {
    meta: {
      title: 'Location · Kalún Apartments',
      description:
        'Kalún is in Campestre, in north Mérida: 5 minutes from the Periférico ring road and 10 to 15 from Altabrisa, La Isla, Galerías and the northern hospitals. The map, the address and driving times.',
    },
    a: 'Location.',
    b: 'Campestre, in north Mérida.',
    lead: home.en.location.lead,
    directions: home.en.location.directions,
    map: 'Map of north Mérida: Kalún in Campestre, next to Prolongación Montejo; to the north, the Periférico ring road, Faro del Mayab and La Isla; to the west, Galerías, and to the east, Plaza Altabrisa and Star Médica. The airport is to the south, off the map.',
    places: {
      galerias: 'Galerías',
      altabrisa: 'Plaza Altabrisa',
      'la-isla': 'La Isla',
      'star-medica': 'Star Médica',
      faro: 'Faro del Mayab',
      aeropuerto: 'Airport',
    },
    vias: { periferico: 'Periférico', montejo: 'Prolongación Montejo' },
    times: 'By car, from Kalún',
    note: home.en.location.note,
    attribution: 'Map: © OpenStreetMap contributors',
  },
};
