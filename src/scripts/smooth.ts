// Scroll suave con Lenis, sincronizado con el reloj de GSAP para que ScrollTrigger lea la misma posición.
// La rueda se interpola con inercia (lerp); los saltos a una sección (#ancla) usan una curva que arranca y
// frena suave, con una duración que crece con la distancia. Con reduced motion no hay Lenis.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';

gsap.registerPlugin(ScrollTrigger);

let lenis: Lenis | null = null;

export const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Lo que mide la navbar más un respiro: así una sección queda justo debajo al saltar a ella. */
const NAV_OFFSET = -84;

/** Entrada y salida suaves (quart in-out): sin el tirón del arranque ni el frenazo del final. */
const easeInOutQuart = (t: number) => (t < 0.5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2);

/** De 1.1 s para un salto corto a 2.6 s para cruzar la página entera. */
const durationFor = (distance: number) => gsap.utils.clamp(1.1, 2.6, 0.9 + Math.abs(distance) / 4200);

export function initSmooth() {
  if (!reducedMotion()) {
    lenis = new Lenis({
      lerp: 0.075,
      wheelMultiplier: 0.9,
      smoothWheel: true,
      // En el teléfono el scroll nativo ya es suave y se siente mejor que uno simulado.
      syncTouch: false,
    });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => lenis?.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  document.addEventListener('click', (e) => {
    const a = (e.target as Element | null)?.closest<HTMLAnchorElement>('a[href^="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey) return;
    const id = a.getAttribute('href')?.slice(1);
    const target = id ? document.getElementById(id) : null;
    if (!target) return;
    e.preventDefault();
    scrollToTarget(target);
    history.replaceState(null, '', `#${id}`);
  });
}

export function scrollToTarget(target: HTMLElement | number, offset = NAV_OFFSET) {
  const y = typeof target === 'number' ? target : target.getBoundingClientRect().top + window.scrollY + offset;
  if (lenis) {
    lenis.scrollTo(y, { duration: durationFor(y - window.scrollY), easing: easeInOutQuart });
    return;
  }
  window.scrollTo({ top: y, behavior: reducedMotion() ? 'auto' : 'smooth' });
}

export const getLenis = () => lenis;
