// Datos de Kalún, tal como los publica su sitio actual (kalunmerida.com, nov 2026). Nada se inventa:
// lo que no esté aquí no se afirma en el sitio.
export const site = {
  name: 'Kalún Apartments',
  url: 'https://www.kalunmerida.com',
  /** Número de WhatsApp en formato internacional, sin signos. */
  whatsapp: '529993357394',
  phoneDisplay: '+52 999 335 7394',
  address: {
    street: 'Calle 1-A Bis #324 x 9 y 42',
    area: 'Fracc. Campestre',
    city: 'Mérida, Yucatán',
  },
  mapsUrl: 'https://www.google.com/maps/search/?api=1&query=Calle+1-A+Bis+324+Campestre+M%C3%A9rida+Yuc%C3%A1t%C3%A1n',
  units: 20,
  parkingSpaces: 31,
  minLeaseMonths: 12,
  /** Gran apertura (hora de Mérida). */
  opening: '2026-11-15',
  manager: 'ALTHER Property',
  /** Mientras sea mockup, no se indexa (va junto con public/robots.txt). */
  indexable: false,
} as const;
