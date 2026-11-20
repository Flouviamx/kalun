// La portada se abre desde el arco del monograma: la máscara crece de una puerta a toda la tarjeta, la foto
// se asienta y aparecen el logo y la leyenda. Con el scroll, la tarjeta se recoge un poco.
import { gsap } from 'gsap';
import { reducedMotion } from './smooth';

export function initHero() {
  const card = document.querySelector<HTMLElement>('[data-hero-card]');
  const media = card?.querySelector<HTMLElement>('[data-hero-media]');
  const brand = card?.querySelector<HTMLElement>('[data-hero-brand]');
  const caption = card?.querySelector<HTMLElement>('[data-hero-caption]');
  const hero = document.querySelector<HTMLElement>('[data-hero]');
  if (!card || !media || !brand || !caption || !hero || reducedMotion()) return;
  // Si el JS llegó tarde y el <head> ya mostró todo, no hay intro: solo el movimiento con el scroll.
  const intro = document.documentElement.classList.contains('motion');

  const { width: W, height: H } = card.getBoundingClientRect();
  // El arco mide 100 × 140; su parte recta mide 0.9 veces el ancho. Al final, la recta cubre la tarjeta.
  const h0 = H * 0.58;
  const w0 = h0 / 1.4;
  const wEnd = Math.max(W, H / 0.9) * 1.06;
  const p = { t: 0 };
  const setMask = () => {
    const w = w0 + (wEnd - w0) * p.t;
    const size = `${w}px ${w * 1.4}px`;
    card.style.setProperty('mask-size', size);
    card.style.setProperty('-webkit-mask-size', size);
  };

  if (intro) {
    gsap
      .timeline({ delay: 0.25 })
      .to(p, {
        t: 1,
        duration: 1.9,
        ease: 'expo.inOut',
        onUpdate: setMask,
        onComplete: () => {
          card.style.setProperty('mask', 'none');
          card.style.setProperty('-webkit-mask', 'none');
        },
      })
      .fromTo(media, { scale: 1.22 }, { scale: 1, duration: 2.6, ease: 'power3.out' }, 0)
      .fromTo('#nav', { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 1.1, ease: 'power3.out' }, 1.1)
      .fromTo(brand, { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 1.3, ease: 'power3.out' }, 1.25)
      .fromTo(caption, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 1.1, ease: 'power3.out' }, 1.45);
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
