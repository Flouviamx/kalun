// El plano de la página de cada modelo (src/components/ui/Plan.astro): se dibuja al entrar a la vista (los
// muros se descubren de un lado al otro, después los muebles y al final los nombres), cambia de planta en el
// penthouse y va en pantalla completa donde el navegador lo permite.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { reducedMotion } from './smooth';

gsap.registerPlugin(ScrollTrigger);

export function initPlans() {
  const cards = [...document.querySelectorAll<HTMLElement>('[data-plan]')];
  for (const card of cards) {
    initDraw(card);
    initFloors(card);
    initFullscreen(card);
  }
  // Los nombres se acomodan con la fuente ya cargada y otra vez al cambiar el tamaño (o al girar el teléfono).
  const settle = () => cards.forEach(declutter);
  void document.fonts?.ready.then(settle);
  let timer = 0;
  window.addEventListener('resize', () => {
    clearTimeout(timer);
    timer = window.setTimeout(settle, 150);
  });
  document.addEventListener('fullscreenchange', settle);
}

/** Dos nombres de cuartos chicos pueden caer encimados (sobre todo con el plano girado en el teléfono): el de
 *  abajo baja lo justo para que se lean los dos. El corrimiento va en las coordenadas del dibujo, que puede ir
 *  girado 90°: ahí «abajo» en la pantalla es +x. */
function declutter(card: HTMLElement) {
  const rotated = isRotated(card);
  for (const floor of card.querySelectorAll('.plan-floor')) {
    const labels = [...floor.querySelectorAll<HTMLElement>('.plan-label')];
    for (const l of labels) l.style.translate = '';
    const boxes = labels.map((l) => ({ l, r: l.getBoundingClientRect(), dy: 0 })).sort((a, b) => a.r.top - b.r.top);
    for (let j = 1; j < boxes.length; j++) {
      const b = boxes[j];
      for (let i = 0; i < j; i++) {
        const a = boxes[i];
        const top = b.r.top + b.dy;
        const overlapX = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
        const aBottom = a.r.bottom + a.dy;
        if (overlapX > 0 && aBottom + 2 > top && top + b.r.height > a.r.top + a.dy) b.dy += aBottom + 2 - top;
      }
      if (b.dy) b.l.style.translate = rotated ? `${b.dy}px 0` : `0 ${b.dy}px`;
    }
  }
}

/** El dibujo va girado en el teléfono (Plan.astro): el marco lo dice con data-rotate y la consulta del ancho. */
const isRotated = (card: HTMLElement) =>
  card.querySelector('.plan-frame[data-rotate]') !== null && window.matchMedia('(max-width: 767px)').matches;

/** Dibuja la planta a la vista: el SVG se descubre y los nombres aparecen uno tras otro. */
function draw(card: HTMLElement, floor: Element, delay = 0) {
  const svg = floor.querySelector('svg');
  const labels = floor.querySelectorAll('.plan-label');
  if (!svg || reducedMotion()) {
    card.dataset.drawn = 'true';
    return;
  }
  gsap.killTweensOf([svg, labels]);
  const tl = gsap.timeline({ delay, onStart: () => void (card.dataset.drawn = 'true') });
  tl.fromTo(svg, { clipPath: 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.6, ease: 'expo.inOut' });
  // Solo la opacidad: la posición de cada nombre es de su CSS (centrado y, girado, al derecho) y del acomodo.
  tl.fromTo(labels, { opacity: 0 }, { opacity: 1, duration: 0.7, ease: 'power2.out', stagger: 0.045 }, '-=0.55');
}

function initDraw(card: HTMLElement) {
  if (reducedMotion()) {
    card.dataset.drawn = 'true';
    return;
  }
  ScrollTrigger.create({
    trigger: card,
    start: 'top 78%',
    once: true,
    onEnter: () => {
      const floor = card.querySelector(`[data-index="${card.dataset.floor ?? '0'}"]`);
      if (floor) draw(card, floor, 0.15);
    },
  });
}

/** El penthouse: dos plantas en el mismo marco. La nueva se dibuja otra vez, sobre la que se va. */
function initFloors(card: HTMLElement) {
  const buttons = [...card.querySelectorAll<HTMLButtonElement>('[data-plan-floor]')];
  if (!buttons.length) return;
  const floors = [...card.querySelectorAll<HTMLElement>('.plan-floor')];
  for (const btn of buttons) {
    btn.addEventListener('click', () => {
      const index = btn.dataset.planFloor ?? '0';
      if (card.dataset.floor === index) return;
      card.dataset.floor = index;
      for (const b of buttons) b.setAttribute('aria-pressed', String(b === btn));
      for (const f of floors) {
        if (f.dataset.index === index) f.removeAttribute('aria-hidden');
        else f.setAttribute('aria-hidden', 'true');
      }
      if (btn.dataset.label) card.setAttribute('aria-label', btn.dataset.label);
      const floor = floors.find((f) => f.dataset.index === index);
      if (floor && card.dataset.drawn) draw(card, floor);
    });
  }
}

/** Pantalla completa donde el navegador la da a un elemento (el iPhone no: ahí el plano ya llena el ancho). */
function initFullscreen(card: HTMLElement) {
  const btn = card.querySelector<HTMLButtonElement>('[data-plan-full]');
  if (!btn || !document.fullscreenEnabled) return;
  card.dataset.fullOk = 'true';
  const enter = btn.getAttribute('aria-label') ?? '';
  const exit = btn.dataset.labelExit ?? enter;
  btn.addEventListener('click', () => {
    if (document.fullscreenElement === card) void document.exitFullscreen();
    else void card.requestFullscreen().catch(() => undefined);
  });
  document.addEventListener('fullscreenchange', () => {
    btn.setAttribute('aria-label', document.fullscreenElement === card ? exit : enter);
  });
}
