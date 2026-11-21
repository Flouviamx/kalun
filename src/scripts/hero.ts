// La entrada de la portada, cuando sube el telón de la pantalla de carga (el aviso `kalun:enter` de
// preloader.ts; sin pantalla de carga, de inmediato): la tarjeta sube un poco, la foto se asienta desde un
// acercamiento, el logo grande sale de su máscara y entran la leyenda, el buscador y la navbar. Con el scroll,
// la tarjeta se recoge y la foto va un poco más lento que la página.
import { gsap } from 'gsap';
import { reducedMotion } from './smooth';

export function initHero() {
  const card = document.querySelector<HTMLElement>('[data-hero-card]');
  const media = card?.querySelector<HTMLElement>('[data-hero-media]');
  const logo = card?.querySelector<HTMLElement>('[data-hero-logo]');
  const tag = card?.querySelector<HTMLElement>('[data-hero-tag]');
  const caption = card?.querySelector<HTMLElement>('[data-hero-caption]');
  const hero = document.querySelector<HTMLElement>('[data-hero]');
  if (!card || !media || !logo || !tag || !caption || !hero || reducedMotion()) return;

  // Si el JS llegó tarde y el <head> ya mostró todo, no hay entrada: solo el movimiento con el scroll.
  const root = document.documentElement;
  if (root.classList.contains('motion')) {
    gsap.set(card, { y: 110 });
    gsap.set(media, { scale: 1.28 });
    // El logo espera bajo su máscara (el CSS ya lo tiene ahí); GSAP toma el mando de ese desplazamiento.
    gsap.set(logo, { y: 0, yPercent: 105 });
    const play = () =>
      gsap
        .timeline()
        .to(card, { y: 0, duration: 1.7, ease: 'expo.out' }, 0.2)
        .to(media, { scale: 1, duration: 2.6, ease: 'expo.out' }, 0.2)
        .to(logo, { yPercent: 0, duration: 1.5, ease: 'expo.out' }, 0.7)
        .fromTo(tag, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 1.1, ease: 'power3.out' }, 0.95)
        .fromTo(caption, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 1.1, ease: 'power3.out' }, 1.05)
        .fromTo('#nav', { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 1.1, ease: 'power3.out' }, 1.0);
    if (root.classList.contains('loading')) document.addEventListener('kalun:enter', play, { once: true });
    else play();
  }

  // Al bajar: la tarjeta se recoge y la foto se mueve un poco más lento que la página.
  gsap.to(card, {
    scale: 0.955,
    ease: 'none',
    scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true },
  });
  gsap.to(media, {
    yPercent: 9,
    ease: 'none',
    scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true },
  });
}
