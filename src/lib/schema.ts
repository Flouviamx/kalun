// Datos estructurados (schema.org) para Google: el edificio como ApartmentComplex, con lo que ya publica el
// sitio. Nada que no esté en src/data/.
import { amenities } from '../data/details';
import { site } from '../data/site';
import type { Lang } from '../i18n';

export function apartmentComplex(lang: Lang, url: string, image: string, description: string) {
  return {
    '@context': 'https://schema.org',
    '@type': 'ApartmentComplex',
    name: site.name,
    description,
    url,
    image,
    telephone: site.phoneDisplay.replace(/\s+/g, ''),
    numberOfAccommodationUnits: site.units,
    address: {
      '@type': 'PostalAddress',
      streetAddress: site.address.street,
      addressLocality: 'Mérida',
      addressRegion: 'Yucatán',
      addressCountry: 'MX',
    },
    amenityFeature: amenities.map((a) => ({ '@type': 'LocationFeatureSpecification', name: a.name[lang], value: true })),
  };
}
