// El movimiento de la página: entradas, la frase que se enciende, el zoom del penthouse, las tarjetas
// apiladas, la línea de pasos, la cifra que cuenta y el logo del pie. Todo atado al scroll y suave.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { reducedMotion } from './smooth';

declare global {
  interface Window {
    __kalunMotion?: boolean;
  }
}

export function initMotion() {
  window.__kalunMotion = true;
  if (reducedMotion()) return;

  // Entradas: fade y subida leve, de a varias a la vez.
  ScrollTrigger.batch('[data-reveal]', {
    start: 'top 90%',
    once: true,
    onEnter: (els) => gsap.to(els, { opacity: 1, y: 0, duration: 1.15, ease: 'power3.out', stagger: 0.09, overwrite: true }),
  });

  // La frase grande: las palabras suben desde su máscara, un renglón tras otro.
  document.querySelectorAll<HTMLElement>('[data-lines]').forEach((el) => {
    ScrollTrigger.create({
      trigger: el,
      start: 'top 82%',
      once: true,
      onEnter: () => {
        const words = [...el.querySelectorAll<HTMLElement>('.word-in')];
        // El renglón de cada palabra sale de su posición real, ya con la fuente cargada y en el ancho actual.
        const tops = [...new Set(words.map((w) => (w.parentElement as HTMLElement).offsetTop))].sort((a, b) => a - b);
        words.forEach((w) => {
          const line = tops.indexOf((w.parentElement as HTMLElement).offsetTop);
          gsap.to(w, { y: 0, yPercent: 0, duration: 1.25, ease: 'expo.out', delay: line * 0.11 });
        });
      },
    });
  });

  // Penthouse: arranca cerca de los dos últimos niveles y se aleja hasta mostrar el edificio.
  const ph = document.querySelector<HTMLElement>('[data-ph]');
  const phMedia = ph?.querySelector<HTMLElement>('[data-ph-media]');
  if (ph && phMedia) {
    gsap.fromTo(
      phMedia,
      { scale: 1.42 },
      { scale: 1, ease: 'none', scrollTrigger: { trigger: ph, start: 'top bottom', end: 'center 55%', scrub: true } },
    );
  }

  // Fotos con paralaje suave dentro de su tarjeta.
  document.querySelectorAll<HTMLElement>('[data-parallax]').forEach((img) => {
    gsap.fromTo(
      img,
      { yPercent: -5, scale: 1.12 },
      {
        yPercent: 5,
        scale: 1.12,
        ease: 'none',
        scrollTrigger: { trigger: img.parentElement, start: 'top bottom', end: 'bottom top', scrub: true },
      },
    );
  });

  // Tarjetas apiladas (el «doorway»): la de abajo sube y la de arriba se recoge y se oscurece.
  const doors = [...document.querySelectorAll<HTMLElement>('[data-door]')];
  doors.forEach((card, i) => {
    const next = doors[i + 1];
    const media = card.querySelector<HTMLElement>('[data-door-media]');
    if (media) {
      gsap.fromTo(
        media,
        { scale: 1.14 },
        { scale: 1, ease: 'none', scrollTrigger: { trigger: card, start: 'top bottom', end: 'top 20%', scrub: true } },
      );
    }
    if (!next) return;
    const shade = card.querySelector<HTMLElement>('[data-door-shade]');
    gsap.to(card, {
      scale: 0.93,
      transformOrigin: '50% 0%',
      ease: 'none',
      scrollTrigger: { trigger: next, start: 'top bottom', end: 'top 15%', scrub: true },
    });
    if (shade) {
      gsap.to(shade, { opacity: 0.5, ease: 'none', scrollTrigger: { trigger: next, start: 'top bottom', end: 'top 15%', scrub: true } });
    }
  });

  // Cómo rentar: la línea se llena y cada punto se enciende al pasar.
  const stepsEl = document.querySelector<HTMLElement>('[data-steps]');
  const stepsFill = stepsEl?.querySelector<HTMLElement>('[data-steps-fill]');
  if (stepsEl && stepsFill) {
    const dots = [...stepsEl.querySelectorAll<HTMLElement>('[data-step-dot]')];
    const mm = gsap.matchMedia();
    mm.add({ wide: '(min-width: 768px)', narrow: '(max-width: 767px)' }, (ctx) => {
      const wide = Boolean(ctx.conditions?.wide);
      gsap.fromTo(stepsFill, wide ? { scaleX: 0, scaleY: 1 } : { scaleY: 0, scaleX: 1 }, {
        ...(wide ? { scaleX: 1 } : { scaleY: 1 }),
        ease: 'none',
        scrollTrigger: {
          trigger: stepsEl,
          start: wide ? 'top 75%' : 'top 70%',
          end: wide ? 'top 30%' : 'bottom 60%',
          scrub: 0.5,
          onUpdate: (self) => {
            dots.forEach((d, n) => {
              d.dataset.on = self.progress >= n / dots.length + 0.02 ? 'true' : 'false';
            });
          },
        },
      });
    });
  }

  // La cifra de lo incluido cuenta hasta su valor al entrar.
  document.querySelectorAll<HTMLElement>('[data-count]').forEach((el) => {
    const text = el.dataset.count ?? '';
    const m = text.match(/\$([\d,]+)/);
    if (!m) return;
    const target = Number(m[1].replace(/,/g, ''));
    const n = { v: 0 };
    ScrollTrigger.create({
      trigger: el,
      start: 'top 88%',
      once: true,
      onEnter: () =>
        gsap.to(n, {
          v: target,
          duration: 1.6,
          ease: 'power3.out',
          onUpdate: () => {
            el.textContent = text.replace(m[0], `$${Math.round(n.v).toLocaleString('en-US')}`);
          },
        }),
    });
  });

  // El logo del pie sube pieza por pieza.
  const wordmark = document.querySelector<HTMLElement>('[data-wordmark]');
  if (wordmark) {
    gsap.from(wordmark.querySelectorAll('svg > path, [data-letter]'), {
      yPercent: 40,
      opacity: 0,
      duration: 1.3,
      ease: 'power4.out',
      stagger: 0.06,
      scrollTrigger: { trigger: wordmark, start: 'top 95%', once: true },
    });
  }

  // Las fuentes y las imágenes cambian alturas: recalcular cuando todo cargó.
  window.addEventListener('load', () => ScrollTrigger.refresh());
}
