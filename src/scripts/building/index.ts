// «Elige tu piso»: carga la maqueta 3D tarde (cuando Departamentos se acerca), solo con WebGL2 y sin ahorro
// de datos. Mientras carga se ve el monograma dibujándose con el porcentaje (que avanza con cada paso real:
// pedir el código, armar la escena, el primer cuadro); si no se puede, queda el esquema de niveles en HTML.
import { gsap } from 'gsap';
import type { LevelInfo } from './stage';

export function initBuilding() {
  const host = document.querySelector<HTMLElement>('[data-stage]');
  const canvas = host?.querySelector<HTMLCanvasElement>('[data-stage-canvas]');
  const labels = host?.querySelector<HTMLElement>('[data-stage-labels]');
  const caption = host?.querySelector<HTMLElement>('[data-stage-caption]');
  if (!host || !canvas || !labels || !caption) return;

  const saveData = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;
  const gl = document.createElement('canvas').getContext('webgl2');
  if (!gl || saveData) return;
  gl.getExtension('WEBGL_lose_context')?.loseContext();

  // Desde ya, la pantalla de carga en lugar del esquema: así no se ve el esquema un instante antes de la maqueta.
  host.dataset.ready = 'loading';
  const percent = host.querySelector<HTMLElement>('[data-stage-percent]');
  const progress = { v: 0 };
  const advance = (to: number, duration: number, ease = 'power2.out') =>
    gsap.to(progress, {
      v: to,
      duration: reduced ? 0 : duration,
      ease,
      overwrite: true,
      onUpdate: () => {
        if (percent) percent.textContent = String(Math.round(progress.v));
      },
    });

  const info = JSON.parse(host.dataset.levels ?? '[]') as LevelInfo[];
  const hint = caption.innerHTML;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let current = document.querySelector<HTMLElement>('[data-panel]:not([hidden])')?.dataset.levels ?? '';

  let stage: { setLit: (levels: string) => void; setTime: (mode: 'day' | 'night') => void } | null = null;
  document.addEventListener('kalun:model', (e) => {
    current = (e as CustomEvent<{ levels: string }>).detail.levels;
    stage?.setLit(current);
  });

  // Día y noche: el control de la esquina cambia la luz de la maqueta y el tono de los textos encima.
  const timeButtons = [...host.querySelectorAll<HTMLButtonElement>('[data-time-set]')];
  for (const b of timeButtons) {
    b.addEventListener('click', () => {
      const mode = b.dataset.timeSet === 'night' ? 'night' : 'day';
      if (host.dataset.time === mode) return;
      host.dataset.time = mode;
      for (const x of timeButtons) x.setAttribute('aria-pressed', String(x === b));
      stage?.setTime(mode);
    });
  }

  initFullscreen(host);

  const start = async () => {
    try {
      // Rápido al principio y cada vez más lento: con una red lenta sigue avanzando mientras llega el código.
      advance(86, 9, 'power4.out');
      const { createStage } = await import('./stage');
      advance(90, 0.5);
      stage = createStage({
        canvas,
        host,
        labels,
        info,
        reduced,
        onHover: (key) => {
          const l = key ? info.find((x) => x.key === key) : null;
          caption.innerHTML = l ? l.caption : hint;
        },
      });
      stage.setLit(current);
      // El primer cuadro ya está dibujado en el siguiente frame: ahí llega a 100 y se descubre la maqueta.
      requestAnimationFrame(() => {
        advance(100, 0.35).then(() => {
          host.dataset.ready = 'true';
        });
      });
    } catch (err) {
      // Sin la maqueta, el esquema en HTML vuelve.
      host.dataset.ready = 'false';
      console.warn('Maqueta 3D no disponible', err);
    }
  };

  const io = new IntersectionObserver(
    ([en]) => {
      if (!en.isIntersecting) return;
      io.disconnect();
      void start();
    },
    { rootMargin: '900px 0px' },
  );
  io.observe(host);
}

/** Pantalla completa para la maqueta, donde el navegador la permite (el iPhone no la da a un elemento). */
function initFullscreen(host: HTMLElement) {
  const btn = host.querySelector<HTMLButtonElement>('[data-stage-full]');
  if (!btn || !document.fullscreenEnabled) return;
  host.dataset.fullOk = 'true';
  const enter = btn.getAttribute('aria-label') ?? '';
  const exit = btn.dataset.labelExit ?? enter;
  btn.addEventListener('click', () => {
    if (document.fullscreenElement === host) void document.exitFullscreen();
    else void host.requestFullscreen().catch(() => undefined);
  });
  document.addEventListener('fullscreenchange', () => {
    btn.setAttribute('aria-label', document.fullscreenElement === host ? exit : enter);
  });
}
