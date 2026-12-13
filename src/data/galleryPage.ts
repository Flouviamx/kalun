import type { Lang } from '../i18n';
import { home } from './home';

// La página de Galería (/galeria): todas las fotos del proyecto en una cuadrícula y, al tocar una, la galería a
// pantalla completa con su contador. Las nuestras (render/) primero; las del arquitecto, mientras llegan las
// demás. La fachada de noche del arquitecto no entra: es otro edificio al lado de los nuestros (va de fondo en el
// contacto). Los pies son los de la galería de la portada; aquí solo se suman los de las dos fotos que ella no usa.

export type GalleryPagePhoto =
  | 'fachada-dorada'
  | 'fachada-azul'
  | 'patio'
  | 'roof-azul'
  | 'alberca'
  | 'roof-atardecer'
  | 'roof-noche'
  | 'caseta'
  | 'acceso-suv'
  | 'estacionamiento';

/** Cuánto ocupa cada foto en la cuadrícula de la computadora: todo el ancho, la mitad o un tercio. */
type Span = 'full' | 'half' | 'third';

const layout: { photo: GalleryPagePhoto; span: Span }[] = [
  { photo: 'fachada-dorada', span: 'full' },
  { photo: 'fachada-azul', span: 'half' },
  { photo: 'patio', span: 'half' },
  { photo: 'roof-azul', span: 'full' },
  { photo: 'alberca', span: 'third' },
  { photo: 'roof-atardecer', span: 'third' },
  { photo: 'roof-noche', span: 'third' },
  { photo: 'caseta', span: 'third' },
  { photo: 'acceso-suv', span: 'third' },
  { photo: 'estacionamiento', span: 'third' },
];

const extra: Record<Lang, Partial<Record<GalleryPagePhoto, string>>> = {
  es: { 'roof-noche': 'El roof de noche', 'acceso-suv': 'El acceso al estacionamiento' },
  en: { 'roof-noche': 'The rooftop at night', 'acceso-suv': 'The parking entrance' },
};

const caption = (lang: Lang, photo: GalleryPagePhoto) => {
  const text = home[lang].gallery.items.find((it) => it.photo === photo)?.caption ?? extra[lang][photo];
  if (!text) throw new Error(`Falta el pie de la foto: ${photo}`);
  return text;
};

interface GalleryPageCopy {
  meta: { title: string; description: string };
  a: string;
  b: string;
  count: (n: number) => string;
  /** Lo que dice cada foto de la cuadrícula a quien no la ve: abre la galería a pantalla completa. */
  open: string;
  close: string;
  items: { photo: GalleryPagePhoto; span: Span; caption: string }[];
}

export const galleryPage: Record<Lang, GalleryPageCopy> = {
  es: {
    meta: {
      title: 'Galería · Kalún Apartments',
      description:
        'Imágenes de Kalún Apartments, en Campestre, Mérida: la fachada a la hora dorada y en hora azul, el patio central, el roof con su alberca y su barra, y el acceso.',
    },
    a: 'Galería.',
    b: 'De la calle al roof.',
    count: (n) => `${n} imágenes`,
    open: 'Ver en grande',
    close: 'Cerrar la galería',
    items: layout.map((it) => ({ ...it, caption: caption('es', it.photo) })),
  },
  en: {
    meta: {
      title: 'Gallery · Kalún Apartments',
      description:
        'Images of Kalún Apartments in Campestre, Mérida: the façade at golden hour and at blue hour, the central courtyard, the rooftop with its pool and bar, and the entrance.',
    },
    a: 'Gallery.',
    b: 'From the street to the rooftop.',
    count: (n) => `${n} images`,
    open: 'View large',
    close: 'Close the gallery',
    items: layout.map((it) => ({ ...it, caption: caption('en', it.photo) })),
  },
};
