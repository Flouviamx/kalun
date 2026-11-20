// Dos idiomas: español en la raíz y el inglés bajo /en/. Una sola plantilla por página recibe `lang`.
export const langs = ['es', 'en'] as const;
export type Lang = (typeof langs)[number];
export type Localized<T = string> = Record<Lang, T>;

export const htmlLang: Localized = { es: 'es-MX', en: 'en' };

/** Ruta de una página en cada idioma (las rutas se llaman igual: solo cambia el prefijo). */
export function pathFor(lang: Lang, path = '/'): string {
  const clean = path.startsWith('/') ? path : `/${path}`;
  return lang === 'en' ? `/en${clean === '/' ? '/' : clean}` : clean;
}

export const otherLang = (lang: Lang): Lang => (lang === 'es' ? 'en' : 'es');
