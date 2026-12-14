import type { Lang } from '../i18n';

// La copy de la portada en sus dos idiomas. Los titulares van a dos tonos: `a` en tinta y `b` atenuado.
export interface HomeCopy {
  meta: { title: string; description: string };
  nav: { items: { id: string; label: string }[]; cta: string; finder: string; menu: string; close: string; lang: string };
  hero: { tagline: string; captionStrong: string; caption: string; finder: string };
  statement: {
    /** La etiqueta chica de la sección (la idea de las de Horizonte). */
    label: string;
    /** La frase grande, que entra línea por línea. */
    title: string;
    /** El párrafo corto que la acompaña a contratiempo. */
    aside: string;
    offerStrong: string;
    offer: string;
    offerLink: string;
  };
  models: {
    a: string;
    b: string;
    lead: string;
    pickerLabel: string;
    units: (n: number) => string;
    priceLabel: string;
    priceAsk: string;
    pricePh: string;
    cta: string;
    /** El enlace al buscador bajo el titular. */
    finderLink: string;
    schemeTitle: string;
    schemeNote: string;
    levelsLabel: {
      roof: string;
      ph: string;
      level: (n: number) => string;
      ground: string;
      basement: string;
      /** Lo que dicen los marcadores redondos de la maqueta (los niveles 1 a 5 llevan su número). */
      tags: { ground: string; ph: string; roof: string };
    };
    /** La maqueta 3D: la indicación, lo que dicen la planta baja, el penthouse y el roof al tocarlos, y sus controles. */
    stage: {
      hint: string;
      pb: string;
      ph: string;
      roof: string;
      day: string;
      night: string;
      timeLabel: string;
      loading: string;
      levels: string;
      fullscreen: string;
      exitFullscreen: string;
    };
  };
  /** La galería a pantalla completa (la idea de la de Horizonte): las fotos del proyecto con su pie. */
  gallery: {
    label: string;
    prev: string;
    next: string;
    note: string;
    /** El enlace a la página de Galería. */
    more: string;
    items: { photo: GalleryPhoto; caption: string }[];
  };
  penthouse: { kicker: string; text: string; price: string; cta: string; facts: string[] };
  /** El patio central: el jardín entre las dos alas, con su celosía (sections/Patio.astro). */
  patio: { a: string; b: string; lead: string; alt: string; captionStrong: string; caption: string };
  included: { a: string; b: string; lead: string; totalLabel: string; total: string; caption: string; captionStrong: string };
  roof: {
    a: string;
    b: string;
    dusk: string;
    night: string;
    duskCaption: string;
    nightCaption: string;
    lead: string;
    /** El titular de las amenidades, a tamaños mezclados (ui/MixedTitle.astro). */
    amenitiesTitle: string;
    cards: { strong: string; text: string }[];
    disclaimer: string;
    /** El enlace a la página de Amenidades. */
    more: string;
  };
  /** El titular va a tamaños mezclados (ui/MixedTitle.astro): las palabras chicas entre guiones bajos. */
  location: {
    title: string;
    lead: string;
    directions: string;
    note: string;
    prev: string;
    next: string;
    /** El enlace a la página de Ubicación. */
    more: string;
  };
  steps: { a: string; b: string };
  faq: { a: string };
  contact: {
    a: string;
    b: string;
    lead: string;
    copy: string;
    copied: string;
    hours: string;
    q1: string;
    q2: string;
    q2Placeholder: string;
    q3: string;
    when: { id: string; label: string }[];
    next: string;
    back: string;
    previewLabel: string;
    send: string;
    restart: string;
    privacy: string;
  };
  footer: {
    cols: { title: string; links: { label: string; href: string }[] }[];
    visitsTitle: string;
    visits: string[];
    legal: string;
    rights: string;
    langLabel: string;
  };
  /** El buscador «Encuentra tu departamento» (src/components/layout/Finder.astro); sus preguntas 2 y 3 son las del contacto. */
  finder: { title: string; q1: string; unsure: string; units: (n: number) => string; back: string; close: string; step: string };
  dock: string;
  /** El botón redondo de WhatsApp que flota en la computadora. */
  whatsapp: string;
  /** La pantalla de carga de la página. */
  loading: string;
}

/** Las fotos de la galería: las de src/assets/fotos. Las nuestras (render/) primero; las del arquitecto, mientras llegan las demás. */
type GalleryPhoto = 'fachada-azul' | 'fachada-dorada' | 'patio' | 'roof-azul' | 'roof-atardecer' | 'alberca' | 'caseta' | 'estacionamiento';

export const home: Record<Lang, HomeCopy> = {
  es: {
    meta: {
      title: 'Kalún Apartments · Departamentos amueblados en Campestre, Mérida',
      description:
        'Departamentos nuevos en renta en Campestre, Mérida: lofts, 1 y 2 recámaras y penthouse, amueblados y totalmente equipados, con roof, alberca, gym y coworking.',
    },
    nav: {
      items: [
        { id: 'departamentos', label: 'Departamentos' },
        { id: 'penthouse', label: 'Penthouse' },
        { id: 'roof', label: 'Roof' },
        { id: 'ubicacion', label: 'Ubicación' },
      ],
      cta: 'Agenda tu visita',
      finder: 'Encuentra tu departamento',
      menu: 'Menú',
      close: 'Cerrar',
      lang: 'English',
    },
    hero: {
      tagline: 'Departamentos amueblados en renta',
      captionStrong: 'Campestre, Mérida.',
      caption: 'Lofts, 1 y 2 recámaras y penthouse.',
      finder: 'Encuentra tu departamento',
    },
    statement: {
      label: 'Concepto',
      title: 'Veinte departamentos en Campestre, amueblados y listos para vivir desde el primer día.',
      aside:
        'Roof con alberca, terraza con barra, gimnasio y coworking. Seguridad las 24 horas y estacionamiento techado. Todo va incluido en la renta, sin cuota de mantenimiento aparte.',
      offerStrong: 'Precio de apertura.',
      offer: 'Equivale a un mes gratis, solo para las primeras unidades. Quien aparta primero elige piso.',
      offerLink: 'Cómo funciona',
    },
    models: {
      a: 'Cuatro formas de vivir.',
      b: 'Y un penthouse.',
      lead: 'Todos se entregan amueblados y equipados. El precio depende del modelo y del piso: escríbenos y te mandamos la disponibilidad.',
      pickerLabel: 'Elige un modelo',
      units: (n) => (n === 1 ? 'Pieza única' : `${n} unidades`),
      priceLabel: 'Precio de apertura',
      priceAsk: 'Pregúntanos por el precio de tu piso',
      pricePh: 'Precio por solicitud',
      cta: 'Me interesa este',
      finderLink: '¿No sabes cuál? Encuéntralo en cuatro pasos',
      schemeTitle: 'Dónde está en el edificio',
      schemeNote: 'Maqueta ilustrativa',
      levelsLabel: {
        roof: 'Roof',
        ph: 'Penthouse',
        level: (n) => `Nivel ${n}`,
        ground: 'Planta baja',
        basement: 'Sótano',
        tags: { ground: 'PB', ph: 'PH', roof: 'Roof' },
      },
      stage: {
        hint: 'Arrastra para girar el edificio y toca un nivel para ver qué hay en él.',
        pb: '<b>Planta baja.</b> Acceso controlado y estacionamiento techado; el sótano también es estacionamiento.',
        ph: '<b>Penthouse.</b> Dos niveles en lo más alto, con alberca privada y terraza.',
        roof: '<b>Roof.</b> La alberca, la terraza con barra, el gimnasio y el coworking, junto al penthouse.',
        day: 'Día',
        night: 'Noche',
        timeLabel: 'Ver la maqueta de día o de noche',
        loading: 'Armando la maqueta',
        levels: 'Niveles del edificio',
        fullscreen: 'Ver la maqueta en pantalla completa',
        exitFullscreen: 'Salir de pantalla completa',
      },
    },
    gallery: {
      label: 'Galería',
      prev: 'Foto anterior',
      next: 'Foto siguiente',
      note: 'Imágenes ilustrativas del proyecto.',
      more: 'Ver todas las fotos',
      items: [
        { photo: 'roof-azul', caption: 'La barra del roof en hora azul' },
        { photo: 'patio', caption: 'El patio central, desde el jardín' },
        { photo: 'alberca', caption: 'La alberca del roof' },
        { photo: 'roof-atardecer', caption: 'El roof al atardecer' },
        { photo: 'caseta', caption: 'La caseta de vigilancia' },
        { photo: 'estacionamiento', caption: 'El estacionamiento techado' },
        { photo: 'fachada-azul', caption: 'La fachada en hora azul' },
        { photo: 'fachada-dorada', caption: 'La fachada a la hora dorada' },
      ],
    },
    penthouse: {
      kicker: 'Pieza única',
      text: 'Dos niveles en lo más alto de Kalún, con alberca privada y terraza. Recámara principal con vestidor, dos recámaras más y sala de TV.',
      price: 'Precio por solicitud',
      cta: 'Quiero verlo',
      facts: ['2 niveles', 'Alberca privada', '3 recámaras', '2 cajones'],
    },
    patio: {
      a: 'Un jardín en el centro.',
      b: 'Abierto a todos los pisos.',
      lead: 'Entre las dos alas de Kalún hay un patio con jardín, junto a la escalera y el elevador. Una celosía de madera lo recorre de abajo arriba y la luz del día baja por ella hasta las plantas.',
      alt: 'El patio central de Kalún visto desde el jardín: plantas tropicales al pie de una celosía de madera que sube entre los pisos',
      captionStrong: 'Patio central.',
      caption: 'Desde el jardín, al mediodía.',
    },
    included: {
      a: 'Todo lo que necesitas',
      b: 'ya está adentro.',
      lead: 'Rentar sin muebles y equiparlo cuesta más de $85,000. En Kalún viene con la renta.',
      totalLabel: 'Lo que no tienes que comprar',
      total: 'Más de $85,000',
      captionStrong: 'Estacionamiento.',
      caption: 'Techado, en sótano y planta baja.',
    },
    roof: {
      a: 'Tu roof en Campestre.',
      b: 'Del atardecer a la noche.',
      dusk: 'Atardecer',
      night: 'Noche',
      duskCaption: 'Terraza con barra para recibir al atardecer.',
      nightCaption: 'La barra y la alberca iluminadas para tus invitados.',
      lead: 'Sin membresías ni cuotas aparte.',
      amenitiesTitle: 'Todas las amenidades _van_ incluidas _en la_ renta',
      cards: [
        { strong: 'Alberca.', text: 'En el roof, rodeada de vegetación y con vista a los árboles de Campestre.' },
        { strong: 'Seguridad 24 h.', text: 'Caseta, pluma y control de visitas en el acceso.' },
        { strong: 'Acceso.', text: 'Estacionamiento techado con acceso controlado.' },
      ],
      disclaimer: 'Imágenes ilustrativas del proyecto. Las fotografías reales se publican al terminar la obra.',
      more: 'Ver el plano del roof y todas las amenidades',
    },
    location: {
      title: 'Todo _a_ 10 minutos, _en una colonia_ ya hecha',
      lead: 'Campestre es una colonia consolidada al norte de Mérida: hospitales, universidades y plazas cerca, sin vivir en una zona a medio construir.',
      directions: 'Cómo llegar',
      note: 'Tiempos aproximados en auto.',
      prev: 'Anterior',
      next: 'Siguiente',
      more: 'Ver el mapa',
    },
    steps: { a: 'De la visita a las llaves', b: 'en una semana.' },
    faq: { a: 'Preguntas frecuentes.' },
    contact: {
      a: 'Agenda tu visita.',
      b: 'Te respondemos en minutos.',
      lead: 'Contesta tres preguntas y te armamos el mensaje de WhatsApp. Lo envías tú, desde tu teléfono.',
      copy: 'Copiar',
      copied: 'Copiado',
      hours: 'De 8:00 a 20:00, todos los días',
      q1: '¿Qué te interesa?',
      q2: '¿Cómo te llamas?',
      q2Placeholder: 'Tu nombre',
      q3: '¿Cómo quieres conocerlo?',
      when: [
        { id: 'semana', label: 'Visita esta semana' },
        { id: 'proxima', label: 'Visita la próxima semana' },
        { id: 'video', label: 'Por videollamada' },
      ],
      next: 'Siguiente',
      back: 'Atrás',
      previewLabel: 'Tu mensaje',
      send: 'Enviar por WhatsApp',
      restart: 'Empezar de nuevo',
      privacy: 'Usamos tus datos solo para atender tu solicitud de renta.',
    },
    footer: {
      cols: [
        {
          title: 'Kalún',
          links: [
            { label: 'Departamentos', href: '#departamentos' },
            { label: 'Penthouse', href: '#penthouse' },
            { label: 'Amenidades', href: '/amenidades' },
            { label: 'Galería', href: '/galeria' },
            { label: 'Ubicación', href: '/ubicacion' },
          ],
        },
        {
          title: 'Rentar',
          links: [
            { label: 'Lo que incluye', href: '#incluido' },
            { label: 'Cómo rentar', href: '#como-rentar' },
            { label: 'Preguntas', href: '#preguntas' },
            { label: 'Agenda tu visita', href: '#contacto' },
          ],
        },
      ],
      visitsTitle: 'Visitas',
      visits: ['Lunes a sábado', '9:00 a 18:00, con cita'],
      legal: 'Imágenes ilustrativas del proyecto. Precios más IVA. Plazo mínimo de 12 meses.',
      rights: 'Comercializa y administra ALTHER Property · © 2026 Kalún Apartments',
      langLabel: 'Idioma',
    },
    finder: {
      title: 'Encuentra tu departamento',
      q1: '¿Qué departamento buscas?',
      unsure: 'Todavía no lo sé',
      units: (n) => (n === 1 ? 'Pieza única' : `${n} unidades`),
      back: 'Anterior',
      close: 'Cerrar',
      step: 'Paso',
    },
    dock: 'Agenda tu visita',
    whatsapp: 'Escríbenos por WhatsApp',
    loading: 'Cargando',
  },
  en: {
    meta: {
      title: 'Kalún Apartments · Furnished apartments in Campestre, Mérida',
      description:
        'New apartments for rent in Campestre, Mérida: lofts, 1 and 2 bedrooms and a penthouse, furnished and fully equipped, with a rooftop, pool, gym and coworking.',
    },
    nav: {
      items: [
        { id: 'departamentos', label: 'Apartments' },
        { id: 'penthouse', label: 'Penthouse' },
        { id: 'roof', label: 'Rooftop' },
        { id: 'ubicacion', label: 'Location' },
      ],
      cta: 'Book a visit',
      finder: 'Find your apartment',
      menu: 'Menu',
      close: 'Close',
      lang: 'Español',
    },
    hero: {
      tagline: 'Furnished apartments for rent',
      captionStrong: 'Campestre, Mérida.',
      caption: 'Lofts, 1 and 2 bedrooms and a penthouse.',
      finder: 'Find your apartment',
    },
    statement: {
      label: 'Concept',
      title: 'Twenty apartments in Campestre, furnished and ready to live in from day one.',
      aside:
        'A rooftop with a pool, a terrace bar, a gym and coworking. Round-the-clock security and covered parking. It is all included in the rent, with no separate maintenance fee.',
      offerStrong: 'Opening price.',
      offer: 'The equivalent of one month free, only for the first units. First to reserve picks the floor.',
      offerLink: 'How it works',
    },
    models: {
      a: 'Four ways to live.',
      b: 'And a penthouse.',
      lead: 'Every one is delivered furnished and equipped. Price depends on the layout and the floor: write to us and we’ll send availability.',
      pickerLabel: 'Choose a layout',
      units: (n) => (n === 1 ? 'One of a kind' : `${n} units`),
      priceLabel: 'Opening price',
      priceAsk: 'Ask us for your floor’s price',
      pricePh: 'Price on request',
      cta: "I'm interested",
      finderLink: 'Not sure which? Find it in four steps',
      schemeTitle: 'Where it sits in the building',
      schemeNote: 'Illustrative model',
      levelsLabel: {
        roof: 'Rooftop',
        ph: 'Penthouse',
        level: (n) => `Floor ${n}`,
        ground: 'Ground floor',
        basement: 'Basement',
        tags: { ground: 'G', ph: 'PH', roof: 'Roof' },
      },
      stage: {
        hint: 'Drag to turn the building and tap a floor to see what’s on it.',
        pb: '<b>Ground floor.</b> Controlled access and covered parking; the basement is parking too.',
        ph: '<b>Penthouse.</b> Two floors at the very top, with a private pool and terrace.',
        roof: '<b>Rooftop.</b> The pool, the terrace bar, the gym and the coworking space, next to the penthouse.',
        day: 'Day',
        night: 'Night',
        timeLabel: 'See the model by day or by night',
        loading: 'Building the model',
        levels: 'Building floors',
        fullscreen: 'View the model full screen',
        exitFullscreen: 'Exit full screen',
      },
    },
    gallery: {
      label: 'Gallery',
      prev: 'Previous photo',
      next: 'Next photo',
      note: 'Illustrative images of the project.',
      more: 'See every photo',
      items: [
        { photo: 'roof-azul', caption: 'The rooftop bar at blue hour' },
        { photo: 'patio', caption: 'The central courtyard, from the garden' },
        { photo: 'alberca', caption: 'The rooftop pool' },
        { photo: 'roof-atardecer', caption: 'The rooftop at sunset' },
        { photo: 'caseta', caption: 'The gatehouse' },
        { photo: 'estacionamiento', caption: 'The covered parking' },
        { photo: 'fachada-azul', caption: 'The façade at blue hour' },
        { photo: 'fachada-dorada', caption: 'The façade at golden hour' },
      ],
    },
    penthouse: {
      kicker: 'One of a kind',
      text: 'Two floors at the very top of Kalún, with a private pool and terrace. Main bedroom with walk-in closet, two more bedrooms and a TV room.',
      price: 'Price on request',
      cta: 'I want to see it',
      facts: ['2 floors', 'Private pool', '3 bedrooms', '2 spaces'],
    },
    patio: {
      a: 'A garden at the center.',
      b: 'Open to every floor.',
      lead: 'Between Kalún’s two wings there’s a courtyard garden, next to the stairs and the elevator. A wooden screen runs up its full height, and daylight falls through it to the plants.',
      alt: 'Kalún’s central courtyard from the garden: tropical plants at the foot of a wooden screen that rises between the floors',
      captionStrong: 'Central courtyard.',
      caption: 'From the garden, at midday.',
    },
    included: {
      a: 'Everything you need',
      b: 'is already inside.',
      lead: 'Renting unfurnished and equipping it costs over $85,000. At Kalún it comes with the rent.',
      totalLabel: 'What you don’t have to buy',
      total: 'Over $85,000',
      captionStrong: 'Parking.',
      caption: 'Covered, in the basement and ground floor.',
    },
    roof: {
      a: 'Your rooftop in Campestre.',
      b: 'From sunset into the night.',
      dusk: 'Sunset',
      night: 'Night',
      duskCaption: 'A terrace with a bar for hosting at sunset.',
      nightCaption: 'The bar and pool lit up for your guests.',
      lead: 'No memberships or extra fees.',
      amenitiesTitle: 'Every amenity _is_ included _in the_ rent',
      cards: [
        { strong: 'Pool.', text: "On the rooftop, surrounded by plants and overlooking Campestre's trees." },
        { strong: '24 h security.', text: 'Gatehouse, barrier and visitor control at the entrance.' },
        { strong: 'Entrance.', text: 'Covered parking with controlled access.' },
      ],
      disclaimer: 'Illustrative project images. Real photographs will be published when construction is complete.',
      more: 'See the rooftop plan and every amenity',
    },
    location: {
      title: 'Everything _within_ 10 minutes, _in a_ finished neighborhood',
      lead: 'Campestre is an established neighborhood in north Mérida: hospitals, universities and malls nearby, without living in a half-built area.',
      directions: 'Directions',
      note: 'Approximate driving times.',
      prev: 'Previous',
      next: 'Next',
      more: 'See the map',
    },
    steps: { a: 'From the visit to the keys', b: 'in a week.' },
    faq: { a: 'Questions.' },
    contact: {
      a: 'Book a visit.',
      b: 'We answer within minutes.',
      lead: 'Answer three questions and we’ll write the WhatsApp message for you. You send it, from your phone.',
      copy: 'Copy',
      copied: 'Copied',
      hours: '8:00 to 20:00, every day',
      q1: 'What are you interested in?',
      q2: 'What’s your name?',
      q2Placeholder: 'Your name',
      q3: 'How would you like to see it?',
      when: [
        { id: 'semana', label: 'Visit this week' },
        { id: 'proxima', label: 'Visit next week' },
        { id: 'video', label: 'On a video call' },
      ],
      next: 'Next',
      back: 'Back',
      previewLabel: 'Your message',
      send: 'Send on WhatsApp',
      restart: 'Start over',
      privacy: 'We use your details only to handle your rental request.',
    },
    footer: {
      cols: [
        {
          title: 'Kalún',
          links: [
            { label: 'Apartments', href: '#departamentos' },
            { label: 'Penthouse', href: '#penthouse' },
            { label: 'Amenities', href: '/amenidades' },
            { label: 'Gallery', href: '/galeria' },
            { label: 'Location', href: '/ubicacion' },
          ],
        },
        {
          title: 'Renting',
          links: [
            { label: 'What’s included', href: '#incluido' },
            { label: 'How to rent', href: '#como-rentar' },
            { label: 'Questions', href: '#preguntas' },
            { label: 'Book a visit', href: '#contacto' },
          ],
        },
      ],
      visitsTitle: 'Visits',
      visits: ['Monday to Saturday', '9:00 to 18:00, by appointment'],
      legal: 'Illustrative project images. Prices plus VAT. 12-month minimum lease.',
      rights: 'Leased and managed by ALTHER Property · © 2026 Kalún Apartments',
      langLabel: 'Language',
    },
    finder: {
      title: 'Find your apartment',
      q1: 'Which apartment are you looking for?',
      unsure: 'Not sure yet',
      units: (n) => (n === 1 ? 'One of a kind' : `${n} units`),
      back: 'Back',
      close: 'Close',
      step: 'Step',
    },
    dock: 'Book a visit',
    whatsapp: 'Message us on WhatsApp',
    loading: 'Loading',
  },
};
