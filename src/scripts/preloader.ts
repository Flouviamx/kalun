// La pantalla de carga de la página. El porcentaje es el menor entre el tiempo de la entrada (2.2 s la primera
// vez en la sesión y 1.1 s después, para que se alcance a ver) y la carga real de lo que pinta la portada: el
// documento, la tipografía y la foto del hero. Cada trazo de la fachada se dibuja en su tramo del porcentaje.
// Al llegar a 100 avisa `kalun:enter` (hero.ts arranca su entrada) y sube como un telón. Si algo falla, a los
// 9 s se retira sola: la pantalla de carga nunca deja la página encerrada.
import { gsap } from 'gsap';
import { drawSketch } from './sketch';
import { getLenis } from './smooth';

const SEEN = 'kalun:seen';

export function initPreloader() {
  const root = document.documentElement;
  const el = document.querySelector<HTMLElement>('div[data-preloader]');
  if (!el) {
    root.classList.remove('loading');
    return;
  }
  if (!root.classList.contains('loading')) return;

  const inner = el.querySelector<HTMLElement>('[data-preloader-inner]');
  const percent = el.querySelector<HTMLElement>('[data-preloader-percent]');
  // Cada dibujo (el de la computadora y el del teléfono) se anima con su propia lista de trazos.
  const sketches = [...el.querySelectorAll('svg.sketch')].map((svg) => [...svg.querySelectorAll<SVGPathElement>('.sketch-line')]);

  let seen = false;
  try {
    seen = sessionStorage.getItem(SEEN) === '1';
    sessionStorage.setItem(SEEN, '1');
  } catch {
    // Sin almacenamiento (ventana privada estricta): siempre la entrada completa.
  }
  const ENTRY = seen ? 1.1 : 2.2;

  // Sin ancla, la página empieza arriba: la entrada es la de la portada.
  if (!location.hash) {
    history.scrollRestoration = 'manual';
    window.scrollTo(0, 0);
  }
  getLenis()?.stop();

  // La carga real: el documento ya está (este script corre), falta la tipografía y la foto del hero.
  let real = 34;
  const add = (n: number) => () => {
    real += n;
  };
  if (document.fonts) document.fonts.ready.then(add(33), add(33));
  else add(33)();
  const heroImg = document.querySelector<HTMLImageElement>('[data-hero-media] img');
  if (!heroImg || (heroImg.complete && heroImg.naturalWidth)) add(33)();
  else {
    heroImg.addEventListener('load', add(33), { once: true });
    heroImg.addEventListener('error', add(33), { once: true });
  }

  const ease = gsap.parseEase('power2.inOut');
  const t0 = performance.now();
  let shown = 0;
  let leaving = false;

  const draw = (p: number) => {
    for (const paths of sketches) drawSketch(paths, p);
  };

  const tick = () => {
    const time = ease(Math.min(1, (performance.now() - t0) / 1000 / ENTRY)) * 100;
    shown = Math.max(shown, Math.min(Math.min(100, real), time));
    if (percent) percent.textContent = String(Math.floor(shown));
    draw(shown / 100);
    if (shown >= 100) leave();
  };

  const leave = () => {
    if (leaving) return;
    leaving = true;
    gsap.ticker.remove(tick);
    clearTimeout(safety);
    draw(1);
    if (percent) percent.textContent = '100';
    gsap
      .timeline({
        delay: 0.3,
        onStart: () => {
          document.dispatchEvent(new Event('kalun:enter'));
        },
        onComplete: () => {
          root.classList.remove('loading');
          gsap.set(el, { clearProps: 'all' });
          getLenis()?.start();
        },
      })
      .to(el, { yPercent: -100, duration: 1.2, ease: 'expo.inOut' })
      .to(inner, { yPercent: 22, opacity: 0.4, duration: 1.2, ease: 'expo.inOut' }, 0);
  };

  const safety = setTimeout(leave, 9000);
  gsap.ticker.add(tick);
}
