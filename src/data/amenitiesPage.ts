import type { Lang } from '../i18n';
import { amenities } from './details';
import { home } from './home';

// La página de Amenidades (/amenidades): el roof con su plano redibujado, sus fotos, el patio central y la
// seguridad y el acceso. Todo lo que dice ya lo publica Kalún (details.ts › amenities, home.ts › roof); aquí va
// solo cómo lo dice la página. Las fotos son las de src/assets/fotos.

export type AmenityPhoto = 'roof-azul' | 'alberca' | 'roof-atardecer' | 'roof-noche' | 'caseta' | 'acceso-suv' | 'estacionamiento';

interface Shot {
  photo: AmenityPhoto;
  strong: string;
  text: string;
  alt: string;
}

interface AmenitiesPageCopy {
  meta: { title: string; description: string };
  hero: { a: string; b: string; lead: string; shot: Shot };
  roof: {
    a: string;
    b: string;
    lead: string;
    /** Lo que hay en el roof, con su detalle (los cuatro primeros de details.ts › amenities). */
    list: { name: string; detail: string }[];
    planAlt: string;
    where: string;
  };
  photos: { a: string; b: string; shots: Shot[] };
  access: { a: string; b: string; shots: Shot[]; list: { name: string; detail: string }[] };
  disclaimer: string;
}

const pick = (lang: Lang, names: string[]) =>
  names.map((n) => {
    const a = amenities.find((x) => x.name.es === n);
    if (!a) throw new Error(`Falta la amenidad: ${n}`);
    return { name: a.name[lang], detail: a.detail[lang] };
  });

const roofList = ['Alberca', 'Terraza con barra', 'Gimnasio', 'Coworking'];
const dailyList = ['Elevador', 'Ducto de basura'];

export const amenitiesPage: Record<Lang, AmenitiesPageCopy> = {
  es: {
    meta: {
      title: 'Amenidades · Kalún Apartments',
      description:
        'El roof de Kalún, en Campestre, Mérida: alberca, terraza con barra, gimnasio y coworking. Además, el patio central, seguridad 24 h y estacionamiento techado. Todo incluido en la renta.',
    },
    hero: {
      a: 'Amenidades.',
      b: 'Todas incluidas en la renta.',
      lead: 'Sin membresías ni cuotas aparte: el roof, el patio, la seguridad y el estacionamiento vienen con tu departamento.',
      shot: {
        photo: 'roof-azul',
        strong: 'Roof.',
        text: 'La barra en hora azul.',
        alt: 'El roof de Kalún en hora azul: la barra de mármol oscuro, las mesas de madera y la alberca iluminadas',
      },
    },
    roof: {
      a: 'El roof.',
      b: 'En lo más alto, junto al penthouse.',
      lead: 'La alberca, la terraza con barra, el gimnasio y el coworking comparten el último nivel con el penthouse. El elevador sube directo del estacionamiento.',
      list: pick('es', roofList),
      planAlt: 'Plano del roof: la alberca, la terraza con barra, el gimnasio, el coworking y dos medios baños',
      where: 'Dónde está en el edificio',
    },
    photos: {
      a: 'Para el calor.',
      b: 'Y para recibir.',
      shots: [
        { photo: 'alberca', strong: home.es.roof.cards[0].strong, text: home.es.roof.cards[0].text, alt: 'Alberca del roof en hora dorada rodeada de plantas' },
        { photo: 'roof-atardecer', strong: 'Atardecer.', text: home.es.roof.duskCaption, alt: 'Roof de Kalún al atardecer con gente en la barra y las mesas' },
        { photo: 'roof-noche', strong: 'Noche.', text: home.es.roof.nightCaption, alt: 'Roof de noche con la alberca y la barra iluminadas' },
      ],
    },
    access: {
      a: 'Seguridad 24 horas.',
      b: 'Y estacionamiento techado.',
      shots: [
        { photo: 'caseta', strong: home.es.roof.cards[1].strong, text: home.es.roof.cards[1].text, alt: 'Acceso de Kalún con caseta de seguridad 24 horas y la torre al fondo' },
        { photo: 'acceso-suv', strong: home.es.roof.cards[2].strong, text: home.es.roof.cards[2].text, alt: 'Camioneta saliendo del estacionamiento de Kalún al anochecer' },
        { photo: 'estacionamiento', strong: home.es.included.captionStrong, text: home.es.included.caption, alt: 'El estacionamiento techado de Kalún' },
      ],
      list: pick('es', dailyList),
    },
    disclaimer: home.es.roof.disclaimer,
  },
  en: {
    meta: {
      title: 'Amenities · Kalún Apartments',
      description:
        'Kalún’s rooftop in Campestre, Mérida: pool, terrace and bar, gym and coworking. Plus the central courtyard, 24-hour security and covered parking. All included in the rent.',
    },
    hero: {
      a: 'Amenities.',
      b: 'All included in the rent.',
      lead: 'No memberships or extra fees: the rooftop, the courtyard, security and parking come with your apartment.',
      shot: {
        photo: 'roof-azul',
        strong: 'Rooftop.',
        text: 'The bar at blue hour.',
        alt: 'Kalún’s rooftop at blue hour: the dark marble bar, the wooden tables and the pool lit up',
      },
    },
    roof: {
      a: 'The rooftop.',
      b: 'At the very top, next to the penthouse.',
      lead: 'The pool, the terrace and bar, the gym and the coworking share the top floor with the penthouse. The elevator goes straight up from the parking.',
      list: pick('en', roofList),
      planAlt: 'Rooftop plan: the pool, the terrace and bar, the gym, the coworking and two half baths',
      where: 'Where it is in the building',
    },
    photos: {
      a: 'For the heat.',
      b: 'And for guests.',
      shots: [
        { photo: 'alberca', strong: home.en.roof.cards[0].strong, text: home.en.roof.cards[0].text, alt: 'Rooftop pool at golden hour surrounded by plants' },
        { photo: 'roof-atardecer', strong: 'Sunset.', text: home.en.roof.duskCaption, alt: 'Kalún’s rooftop at sunset with people at the bar and tables' },
        { photo: 'roof-noche', strong: 'Night.', text: home.en.roof.nightCaption, alt: 'The rooftop at night with the pool and bar lit up' },
      ],
    },
    access: {
      a: '24-hour security.',
      b: 'And covered parking.',
      shots: [
        { photo: 'caseta', strong: home.en.roof.cards[1].strong, text: home.en.roof.cards[1].text, alt: 'Kalún’s entrance with the 24-hour gatehouse and the tower behind' },
        { photo: 'acceso-suv', strong: home.en.roof.cards[2].strong, text: home.en.roof.cards[2].text, alt: 'An SUV leaving Kalún’s parking at dusk' },
        { photo: 'estacionamiento', strong: home.en.included.captionStrong, text: home.en.included.caption, alt: 'Kalún’s covered parking' },
      ],
      list: pick('en', dailyList),
    },
    disclaimer: home.en.roof.disclaimer,
  },
};
