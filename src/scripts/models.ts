// Departamentos: el control segmentado alterna las fichas y enciende los niveles del modelo en el esquema.
import { gsap } from 'gsap';
import { reducedMotion } from './smooth';

export function initModels() {
  const tabs = document.querySelector<HTMLElement>('[data-model-tabs]');
  const indicator = tabs?.querySelector<HTMLElement>('[data-model-indicator]');
  const buttons = [...(tabs?.querySelectorAll<HTMLButtonElement>('[data-model]') ?? [])];
  const floors = [...document.querySelectorAll<HTMLElement>('[data-scheme] [data-floor]')];
  if (!tabs || !indicator || !buttons.length) return;

  const place = (btn: HTMLButtonElement) => {
    indicator.style.width = `${btn.offsetWidth}px`;
    indicator.style.transform = `translateX(${btn.offsetLeft - 4}px)`;
  };

  // Enciende el esquema en HTML y avisa a la maqueta 3D (src/scripts/building/).
  const light = (levels: string) => {
    const on = new Set(levels.split(','));
    for (const f of floors) f.dataset.on = on.has(f.dataset.floor ?? '') ? 'true' : 'false';
    document.dispatchEvent(new CustomEvent('kalun:model', { detail: { levels } }));
  };

  const select = (btn: HTMLButtonElement, focus = false) => {
    for (const b of buttons) {
      const isOn = b === btn;
      b.setAttribute('aria-selected', String(isOn));
      b.tabIndex = isOn ? 0 : -1;
      const panel = document.getElementById(b.getAttribute('aria-controls') ?? '');
      if (panel) panel.hidden = !isOn;
      if (isOn && panel) {
        light(panel.dataset.levels ?? '');
        if (!reducedMotion()) {
          gsap.fromTo(
            panel.children,
            { opacity: 0, y: 14 },
            { opacity: 1, y: 0, duration: 0.7, ease: 'power3.out', stagger: 0.04, overwrite: true },
          );
        }
      }
    }
    place(btn);
    btn.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    if (focus) btn.focus();
  };

  buttons.forEach((b, i) => {
    b.addEventListener('click', () => select(b));
    b.addEventListener('keydown', (e) => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      select(buttons[(i + d + buttons.length) % buttons.length], true);
    });
  });

  const current = () => buttons.find((b) => b.getAttribute('aria-selected') === 'true') ?? buttons[0];
  place(current());
  window.addEventListener('resize', () => place(current()));
  document.fonts?.ready.then(() => place(current()));
}
