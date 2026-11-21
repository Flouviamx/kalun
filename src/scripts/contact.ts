// Agenda tu visita y el buscador: tres preguntas (modelo, nombre, cómo conocerlo) arman el mensaje de WhatsApp
// y lo muestran como burbuja. Cada [data-composer] de la página (el de Contacto y el del buscador) tiene su
// propio estado. Nada sale del navegador hasta que la persona lo envía desde su WhatsApp.
import { gsap } from 'gsap';
import { site } from '../data/site';
import type { Lang } from '../i18n';
import { composeMessage, type MessageKey, waUrl } from '../lib/whatsapp';
import { reducedMotion } from './smooth';

export function initContact() {
  initCopy();
  initFaqLinks();
  document.querySelectorAll<HTMLFormElement>('[data-composer]').forEach(initComposer);
}

function initComposer(form: HTMLFormElement) {
  const lang = (form.dataset.lang as Lang) ?? 'es';
  const state: { model: MessageKey; name: string; when: string } = { model: 'general', name: '', when: '' };
  const panes = [...form.querySelectorAll<HTMLElement>('[data-pane]')];
  const bars = [...form.querySelectorAll<HTMLElement>('[data-bar]')];
  // El buscador lleva además su contador («Paso 2 / 4»), una línea de progreso y un cuerpo con scroll propio.
  const count = form.querySelector<HTMLElement>('[data-count]');
  const progress = form.querySelector<HTMLElement>('[data-progress]');
  const body = form.querySelector<HTMLElement>('[data-finder-body]');
  const asides = [...form.querySelectorAll<HTMLElement>('[data-aside]')];
  const input = form.querySelector<HTMLInputElement>('[data-name]');
  const preview = form.querySelector<HTMLElement>('[data-preview]');
  const time = form.querySelector<HTMLElement>('[data-preview-time]');
  const send = form.querySelector<HTMLAnchorElement>('[data-send]');

  const go = (step: number) => {
    form.dataset.step = String(step);
    bars.forEach((b, i) => {
      b.style.width = step > i + 1 ? '100%' : '0%';
    });
    if (count) count.textContent = String(step);
    if (progress) progress.style.width = `${(step / panes.length) * 100}%`;
    body?.scrollTo({ top: 0 });
    for (const p of panes) {
      const on = p.dataset.pane === String(step);
      p.hidden = !on;
      if (on && !reducedMotion()) gsap.fromTo(p, { opacity: 0, x: 18 }, { opacity: 1, x: 0, duration: 0.6, ease: 'power3.out' });
    }
    if (step === 2) setTimeout(() => input?.focus({ preventScroll: true }), 80);
    if (step === 4 && preview && send) {
      const text = composeMessage(lang, state.model, state.name, state.when);
      preview.textContent = text;
      send.href = waUrl(site.whatsapp, text);
      if (time) time.textContent = new Date().toLocaleTimeString(lang === 'es' ? 'es-MX' : 'en-US', { hour: '2-digit', minute: '2-digit' });
    }
  };

  const press = (buttons: NodeListOf<HTMLButtonElement>, chosen: HTMLButtonElement) => {
    for (const b of buttons) b.setAttribute('aria-pressed', String(b === chosen));
  };

  const modelButtons = form.querySelectorAll<HTMLButtonElement>('[data-choice-model]');
  for (const b of modelButtons) {
    b.addEventListener('click', () => {
      state.model = (b.dataset.choiceModel as MessageKey) ?? 'general';
      press(modelButtons, b);
      // El buscador muestra a un lado el modelo elegido.
      for (const el of asides) el.hidden = el.dataset.aside !== state.model;
      setTimeout(() => go(2), 220);
    });
  }

  const nextFromName = () => {
    state.name = input?.value.trim() ?? '';
    if (!state.name) {
      input?.focus();
      if (input && !reducedMotion()) gsap.fromTo(input, { x: -6 }, { x: 0, duration: 0.5, ease: 'elastic.out(1, 0.35)' });
      return;
    }
    go(3);
  };
  form.querySelector('[data-next]')?.addEventListener('click', nextFromName);
  input?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      nextFromName();
    }
  });

  const whenButtons = form.querySelectorAll<HTMLButtonElement>('[data-choice-when]');
  for (const b of whenButtons) {
    b.addEventListener('click', () => {
      state.when = b.dataset.choiceWhen ?? '';
      press(whenButtons, b);
      setTimeout(() => go(4), 220);
    });
  }

  form.querySelectorAll('[data-back]').forEach((b) =>
    b.addEventListener('click', () => go(Math.max(1, Number(form.dataset.step) - 1))),
  );
  form.querySelector('[data-restart]')?.addEventListener('click', () => {
    state.model = 'general';
    state.name = '';
    state.when = '';
    if (input) input.value = '';
    form.querySelectorAll('[aria-pressed]').forEach((b) => b.setAttribute('aria-pressed', 'false'));
    go(1);
  });
  form.addEventListener('submit', (e) => e.preventDefault());
}

function initCopy() {
  document.querySelectorAll<HTMLButtonElement>('[data-copy]').forEach((btn) => {
    const label = btn.querySelector<HTMLElement>('[data-copy-label]');
    const original = label?.textContent ?? '';
    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy ?? '');
        if (label) label.textContent = btn.dataset.copied ?? original;
        setTimeout(() => {
          if (label) label.textContent = original;
        }, 1600);
      } catch {
        // Sin permiso de portapapeles: el número sigue a la vista para copiarlo a mano.
      }
    });
  });
}

/** Un enlace con data-open-faq abre esa pregunta antes de llegar a ella. */
function initFaqLinks() {
  document.querySelectorAll<HTMLAnchorElement>('[data-open-faq]').forEach((a) => {
    a.addEventListener('click', () => {
      const d = document.getElementById(`faq-${a.dataset.openFaq}`);
      if (d instanceof HTMLDetailsElement) d.open = true;
    });
  });
}
