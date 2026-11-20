// Mensajes de WhatsApp armados en el sitio: el sitio no guarda datos ni tiene backend.
import type { Lang } from '../i18n';
import type { ModelId } from '../data/models';

export type MessageKey = ModelId | 'general';

const interest: Record<Lang, Record<MessageKey, string>> = {
  es: {
    general: 'Hola, me interesa Kalún',
    t01: 'Hola, me interesa el loft con balcón de Kalún',
    t02: 'Hola, me interesa el departamento de 1 recámara con balcón de Kalún',
    t04: 'Hola, me interesa el departamento de 2 recámaras con balcón de Kalún',
    t03: 'Hola, me interesa el departamento de 2 recámaras con terraza de Kalún',
    ph: 'Hola, me interesa el penthouse de Kalún',
  },
  en: {
    general: "Hi, I'm interested in Kalún",
    t01: "Hi, I'm interested in the loft with balcony at Kalún",
    t02: "Hi, I'm interested in the 1-bedroom with balcony at Kalún",
    t04: "Hi, I'm interested in the 2-bedroom with balcony at Kalún",
    t03: "Hi, I'm interested in the 2-bedroom with terrace at Kalún",
    ph: "Hi, I'm interested in the penthouse at Kalún",
  },
};

const whenText: Record<Lang, Record<string, string>> = {
  es: { semana: 'Me gustaría visitarlo esta semana.', proxima: 'Me gustaría visitarlo la próxima semana.', video: 'Me gustaría verlo por videollamada.' },
  en: { semana: "I'd like to visit this week.", proxima: "I'd like to visit next week.", video: "I'd like to see it on a video call." },
};

export const waUrl = (number: string, text: string) => `https://wa.me/${number}?text=${encodeURIComponent(text)}`;

/** Mensaje corto de un botón ("Me interesa este"). */
export const interestMessage = (lang: Lang, key: MessageKey) => `${interest[lang][key] ?? interest[lang].general} (web)`;

/** Mensaje del formulario de tres pasos. El nombre se limpia de saltos y espacios dobles. */
export function composeMessage(lang: Lang, key: MessageKey, name: string, when: string): string {
  const clean = name.replace(/\s+/g, ' ').trim().slice(0, 60);
  const base = interest[lang][key] ?? interest[lang].general;
  const intro = clean ? (lang === 'es' ? base.replace('Hola,', `Hola, soy ${clean} y`) : base.replace("Hi, I'm", `Hi, I'm ${clean} and I'm`)) : base;
  const tail = whenText[lang][when];
  return `${intro}.${tail ? ` ${tail}` : ''} (web)`;
}
