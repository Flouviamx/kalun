import type { Localized } from '../i18n';

// Lo incluido, las amenidades, los tiempos, los pasos y las preguntas: el texto del sitio actual
// de Kalún, en sus dos idiomas. Las cifras de ahorro son las que publica el cliente.

export interface Included {
  title: Localized;
  detail: Localized;
  value: Localized;
}

export const included: Included[] = [
  {
    title: { es: 'Amueblado completo', en: 'Fully furnished' },
    detail: { es: 'Sala, comedor y recámaras listas desde el primer día.', en: 'Living room, dining room and bedrooms ready from day one.' },
    value: { es: '$40,000–70,000', en: '$40,000–70,000' },
  },
  {
    title: { es: 'Equipado de verdad', en: 'Properly equipped' },
    detail: {
      es: 'Refrigerador French Door de acero inoxidable, lavasecadora de 15 kg, microondas y Smart TV.',
      en: 'Stainless-steel French-door fridge, 15 kg washer-dryer, microwave and Smart TV.',
    },
    value: { es: '$45,000–60,000', en: '$45,000–60,000' },
  },
  {
    title: { es: 'Roof, alberca, gym y coworking', en: 'Rooftop, pool, gym and coworking' },
    detail: { es: 'Una terraza para recibir, alberca para el calor y un lugar para trabajar sin salir.', en: 'A terrace for guests, a pool for the heat and a place to work without leaving.' },
    value: { es: '$1,500–3,500 al mes', en: '$1,500–3,500 a month' },
  },
  {
    title: { es: 'Estacionamiento techado', en: 'Covered parking' },
    detail: { es: '1 cajón en lofts y 1 recámara; 2 en 2 recámaras y penthouse.', en: '1 space for lofts and 1-bedroom units; 2 for 2-bedroom units and the penthouse.' },
    value: { es: '$1,000–1,500 al mes', en: '$1,000–1,500 a month' },
  },
  {
    title: { es: 'Seguridad 24 h y mantenimiento', en: '24-hour security and maintenance' },
    detail: { es: 'Caseta con vigilancia, acceso controlado, elevador y áreas comunes cuidadas.', en: 'Staffed gatehouse, controlled access, elevator and well-kept common areas.' },
    value: { es: 'Sin cuota aparte', en: 'No separate fee' },
  },
  {
    title: { es: 'Minisplits con servicio', en: 'Air conditioning, serviced' },
    detail: { es: 'En recámaras y sala, con mantenimiento cada seis meses por nuestra cuenta.', en: 'In bedrooms and living room, serviced every six months on us.' },
    value: { es: 'Incluido', en: 'Included' },
  },
];

export interface Amenity {
  name: Localized;
  detail: Localized;
  /** La foto que muestra el índice de amenidades al pasar por esta fila (Roof.astro). */
  photo?: 'alberca' | 'caseta' | 'acceso';
}

export const amenities: Amenity[] = [
  { name: { es: 'Alberca', en: 'Pool' }, detail: { es: 'En el roof, para el calor de Mérida', en: 'On the rooftop, for the Mérida heat' }, photo: 'alberca' },
  { name: { es: 'Terraza con barra', en: 'Terrace and bar' }, detail: { es: 'Barra de mármol y deck de madera', en: 'Marble bar and wooden deck' } },
  { name: { es: 'Gimnasio', en: 'Gym' }, detail: { es: 'Sin membresía ni salir del edificio', en: 'No membership, no leaving the building' } },
  { name: { es: 'Coworking', en: 'Coworking' }, detail: { es: 'Para trabajar o tomar una llamada', en: 'To work or take a call' } },
  { name: { es: 'Elevador', en: 'Elevator' }, detail: { es: 'Del estacionamiento al roof', en: 'From the parking to the rooftop' } },
  { name: { es: 'Seguridad 24 h', en: '24 h security' }, detail: { es: 'Caseta, pluma y control de visitas', en: 'Gatehouse, barrier and visitor control' }, photo: 'caseta' },
  { name: { es: 'Estacionamiento', en: 'Parking' }, detail: { es: '1 o 2 cajones techados', en: '1 or 2 covered spaces' }, photo: 'acceso' },
  { name: { es: 'Ducto de basura', en: 'Trash chute' }, detail: { es: 'Separado de las áreas comunes', en: 'Kept apart from common areas' } },
];

export interface Destination {
  /** El lugar en el mapa de Ubicación (src/data/mapa.json › dest); las universidades no tienen uno solo. */
  id: 'periferico' | 'montejo' | 'hospitales' | 'plazas' | 'universidades' | 'aeropuerto';
  place: Localized;
  time: string;
}

export const destinations: Destination[] = [
  { id: 'periferico', place: { es: 'Periférico', en: 'Periférico ring road' }, time: '5 min' },
  { id: 'montejo', place: { es: 'Paseo de Montejo y Prolongación Montejo', en: 'Paseo de Montejo and Prolongación Montejo' }, time: '5–10 min' },
  { id: 'hospitales', place: { es: 'Hospitales del norte (Star Médica, Faro del Mayab)', en: 'Northern hospitals (Star Médica, Faro del Mayab)' }, time: '10–15 min' },
  { id: 'plazas', place: { es: 'Plaza Altabrisa, La Isla y Galerías', en: 'Altabrisa, La Isla and Galerías malls' }, time: '10–15 min' },
  { id: 'universidades', place: { es: 'Universidades privadas del norte', en: 'Private universities in the north' }, time: '10–20 min' },
  { id: 'aeropuerto', place: { es: 'Aeropuerto', en: 'Airport' }, time: '25–30 min' },
];

export interface Step {
  title: Localized;
  detail: Localized;
}

export const steps: Step[] = [
  {
    title: { es: 'Visita', en: 'Visit' },
    detail: { es: 'Agenda por WhatsApp. Si estás fuera de Mérida, te lo enseñamos por videollamada.', en: "Book on WhatsApp. If you're outside Mérida, we show it on a video call." },
  },
  {
    title: { es: 'Documentos', en: 'Documents' },
    detail: { es: 'Apartas la unidad y mandas identificación, comprobantes de ingreso y referencias.', en: 'Reserve the unit and send ID, proof of income and references.' },
  },
  {
    title: { es: 'Aprobación', en: 'Approval' },
    detail: { es: 'Revisión con la póliza jurídica y respuesta por escrito.', en: 'Review with the legal guarantee provider and a written answer.' },
  },
  {
    title: { es: 'Llaves', en: 'Keys' },
    detail: { es: 'Contrato, inventario con fotos, depósito y primer mes. Te entregamos con la luz dada de alta.', en: 'Lease, photo inventory, deposit and first month. We hand over with the power connected.' },
  },
];

export interface Faq {
  id: string;
  q: Localized;
  a: Localized;
}

export const faqs: Faq[] = [
  {
    id: 'oferta',
    q: { es: '¿Cuál es la oferta de apertura?', en: 'What is the opening offer?' },
    a: {
      es: 'Las primeras unidades que se renten pagan 8.33% menos que el precio normal todos los meses de su contrato de 12 meses. Es como tener un mes de renta gratis, pero repartido en cada mensualidad. Al renovar, la renta pasa al precio normal vigente.',
      en: "The first units leased pay 8.33% less than the regular price every month of their 12-month lease. It's like getting one month free, spread across every payment. On renewal, rent moves to the regular price in force.",
    },
  },
  {
    id: 'servicios',
    q: { es: '¿Qué servicios pago yo?', en: 'Which utilities do I pay?' },
    a: {
      es: 'La luz, el gas y el internet de tu departamento. Seguridad, elevador, alberca, gym, limpieza de áreas comunes y servicio de minisplits van incluidos.',
      en: 'Electricity, gas and internet for your apartment. Security, elevator, pool, gym, common-area cleaning and air-conditioning servicing are included.',
    },
  },
  {
    id: 'estacionamiento',
    q: { es: '¿Tiene estacionamiento?', en: 'Is there parking?' },
    a: {
      es: 'Sí. Los lofts y los departamentos de 1 recámara tienen 1 cajón y los de 2 recámaras y el penthouse tienen 2, todos techados en sótano y planta baja. En total el edificio tiene 31 cajones, incluidos los de visitas.',
      en: 'Yes. Lofts and 1-bedroom apartments get 1 space and 2-bedroom apartments and the penthouse get 2, all covered, in the basement and ground floor. The building has 31 spaces in total, including visitor parking.',
    },
  },
  {
    id: 'plazo',
    q: { es: '¿Cuál es el plazo mínimo?', en: 'What is the minimum lease term?' },
    a: { es: 'El plazo mínimo es de 12 meses.', en: 'The minimum lease term is 12 months.' },
  },
  {
    id: 'iva',
    q: { es: '¿Los precios incluyen IVA?', en: 'Do prices include VAT?' },
    a: {
      es: 'No, los precios son más IVA. Al firmar te entregamos el desglose en tu contrato y tu factura.',
      en: 'No, prices are plus VAT. At signing you receive the breakdown in your lease and invoice.',
    },
  },
  {
    id: 'extranjeros',
    q: { es: 'Soy extranjero, ¿puedo rentar?', en: "I'm a foreign national, can I rent?" },
    a: {
      es: 'Claro que sí. Necesitas pasaporte, tarjeta de residente temporal o permanente (o FMM vigente), comprobantes de ingreso y póliza jurídica. Atendemos en inglés.',
      en: 'Of course. You need a passport, a temporary or permanent resident card (or a valid FMM), proof of income and the legal guarantee policy. We speak English.',
    },
  },
  {
    id: 'empresa',
    q: { es: '¿Mi empresa puede rentar para mí?', en: 'Can my company rent on my behalf?' },
    a: {
      es: 'Sí. La empresa firma como arrendataria con acta constitutiva, poderes y carta de asignación; facturamos a su nombre.',
      en: 'Yes. The company signs as tenant with its incorporation documents, powers of attorney and an assignment letter; we invoice in its name.',
    },
  },
  {
    id: 'visitas',
    q: { es: '¿Cuándo puedo visitar?', en: 'When can I visit?' },
    a: {
      es: 'De lunes a sábado de 9:00 a 18:00 con cita. También por videollamada si vienes de fuera.',
      en: "Monday to Saturday, 9:00 to 18:00, by appointment. Also by video call if you're coming from out of town.",
    },
  },
];
