// Scroll suave con Lenis, sincronizado con el reloj de GSAP para que ScrollTrigger lea la misma posición.
// Con reduced motion no hay Lenis: el scroll es el del sistema.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';

gsap.registerPlugin(ScrollTrigger);

let lenis: Lenis | null = null;

export const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Lo que mide la navbar más un respiro: así una sección queda justo debajo al saltar a ella. */
const NAV_OFFSET = -84;

export function initSmooth() {
  if (!reducedMotion()) {
    lenis = new Lenis({ duration: 1.2, easing: (t) => Math.min(1, 1.001 - 2 ** (-10 * t)), touchMultiplier: 1.4 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => lenis?.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  document.addEventListener('click', (e) => {
    const a = (e.target as Element | null)?.closest<HTMLAnchorElement>('a[href^="#"]');
    if (!a || e.defaultPrevented) return;
    const id = a.getAttribute('href')?.slice(1);
    const target = id ? document.getElementById(id) : null;
    if (!target) return;
    e.preventDefault();
    scrollToTarget(target);
    history.replaceState(null, '', `#${id}`);
  });
}

export function scrollToTarget(target: HTMLElement | number, offset = NAV_OFFSET) {
  if (lenis) {
    lenis.scrollTo(target, { offset: typeof target === 'number' ? 0 : offset, duration: 1.5 });
    return;
  }
  const y = typeof target === 'number' ? target : target.getBoundingClientRect().top + window.scrollY + offset;
  window.scrollTo({ top: y, behavior: reducedMotion() ? 'auto' : 'smooth' });
}

export const getLenis = () => lenis;
