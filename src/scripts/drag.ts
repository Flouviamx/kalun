// Las filas que se arrastran ([data-drag], los tiempos de Ubicación): con el dedo se deslizan nativas y con
// imán por tarjeta; con el mouse se toman y se arrastran, y al soltar siguen un poco con la inercia del gesto.
// Las flechas [data-drag-prev] y [data-drag-next] avanzan una tarjeta y se apagan en los extremos.
import { gsap } from 'gsap';
import { reducedMotion } from './smooth';

export function initDrag() {
  document.querySelectorAll<HTMLElement>('[data-drag]').forEach(initTrack);
}

function initTrack(track: HTMLElement) {
  const wrap = track.parentElement;
  const prev = wrap?.querySelector<HTMLButtonElement>('[data-drag-prev]');
  const next = wrap?.querySelector<HTMLButtonElement>('[data-drag-next]');

  const max = () => track.scrollWidth - track.clientWidth;
  /** Lo que mide una tarjeta con su separación: un paso de las flechas. */
  const step = () => {
    const card = track.firstElementChild as HTMLElement | null;
    const gap = Number.parseFloat(getComputedStyle(track).columnGap) || 0;
    return card ? card.offsetWidth + gap : track.clientWidth * 0.8;
  };
  const to = (x: number) =>
    gsap.to(track, {
      scrollLeft: gsap.utils.clamp(0, max(), x),
      duration: reducedMotion() ? 0 : 0.9,
      ease: 'power3.out',
      overwrite: true,
    });

  const sync = () => {
    if (prev) prev.disabled = track.scrollLeft < 4;
    if (next) next.disabled = track.scrollLeft > max() - 4;
  };
  track.addEventListener('scroll', sync, { passive: true });
  window.addEventListener('resize', sync);
  sync();
  prev?.addEventListener('click', () => to((Math.round(track.scrollLeft / step()) - 1) * step()));
  next?.addEventListener('click', () => to((Math.round(track.scrollLeft / step()) + 1) * step()));

  // Arrastre con el mouse.
  let down = false;
  let moved = false;
  let startX = 0;
  let startLeft = 0;
  let lastX = 0;
  let lastT = 0;
  let vel = 0;
  track.style.cursor = 'grab';
  track.addEventListener('dragstart', (e) => e.preventDefault());
  track.addEventListener('pointerdown', (e) => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    down = true;
    moved = false;
    startX = lastX = e.clientX;
    startLeft = track.scrollLeft;
    lastT = performance.now();
    vel = 0;
    gsap.killTweensOf(track);
  });
  window.addEventListener('pointermove', (e) => {
    if (!down) return;
    const dx = e.clientX - startX;
    if (!moved && Math.abs(dx) > 4) {
      moved = true;
      track.style.cursor = 'grabbing';
    }
    if (!moved) return;
    track.scrollLeft = startLeft - dx;
    const now = performance.now();
    if (now > lastT) vel = (e.clientX - lastX) / (now - lastT);
    lastX = e.clientX;
    lastT = now;
  });
  window.addEventListener('pointerup', () => {
    if (!down) return;
    down = false;
    track.style.cursor = 'grab';
    // Si el gesto ya se había detenido antes de soltar, no hay inercia.
    if (moved && performance.now() - lastT < 80) to(track.scrollLeft - vel * 340);
  });
}
