// «Elige tu piso»: carga la maqueta 3D tarde (cuando Departamentos se acerca), solo con WebGL2 y sin ahorro
// de datos. Si al llegar a la sección todavía está cargando, se ve el monograma dibujándose con el porcentaje
// (que avanza con cada paso real: el código, la escena y el primer cuadro); si ya cargó, se descubre al
// quedar a la vista y sus pisos caen a su lugar. Si no se puede, queda el esquema de niveles en HTML.
// La pantalla de carga de toda la página es otra (src/scripts/preloader.ts).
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
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const loader = createLoader(host, () => {
    host.dataset.ready = 'true';
    stage?.release();
  });

  const info = JSON.parse(host.dataset.levels ?? '[]') as LevelInfo[];
  const hint = caption.innerHTML;
  let current = document.querySelector<HTMLElement>('[data-panel]:not([hidden])')?.dataset.levels ?? '';

  let stage: { setLit: (levels: string) => void; setTime: (mode: 'day' | 'night') => void; release: () => void } | null = null;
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
      loader.importing();
      const { createStage } = await import('./stage');
      loader.reach(90);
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
      // La escena ya está armada; en el siguiente frame la carga real llega a 100.
      requestAnimationFrame(() => loader.reach(100));
    } catch (err) {
      // Sin la maqueta, el esquema en HTML vuelve.
      loader.stop();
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

/**
 * La carga de la maqueta. Empieza a contar cuando un tercio del escenario entra a la vista; mientras llega el
 * código, avanza sola cada vez más lento hacia 85, y los pasos reales la empujan a 90 y a 100. Al llegar a
 * 100 llama a `done`, que descubre la maqueta.
 */
function createLoader(host: HTMLElement, done: () => void) {
  const percent = host.querySelector<HTMLElement>('[data-stage-percent]');
  const bar = host.querySelector<HTMLElement>('[data-stage-bar]');
  let real = 0;
  let importStart = 0;
  let shown = 0;
  let finished = false;

  const tick = () => {
    const now = performance.now();
    const creeping = importStart && real < 90 ? 85 * (1 - Math.exp(-(now - importStart) / 2600)) : 0;
    shown = Math.max(shown, real, creeping);
    if (percent) percent.textContent = String(Math.floor(shown));
    if (bar) bar.style.transform = `scaleX(${shown / 100})`;
    if (shown >= 100) stop(true);
  };
  const stop = (ok = false) => {
    gsap.ticker.remove(tick);
    if (ok && !finished) {
      finished = true;
      done();
    }
  };

  // Empieza a contar (y a dibujar el monograma) cuando el escenario entra a la vista.
  const io = new IntersectionObserver(
    ([en]) => {
      if (!en.isIntersecting) return;
      io.disconnect();
      host.dataset.loader = 'run';
      gsap.ticker.add(tick);
    },
    { threshold: 0.33 },
  );
  io.observe(host);

  return {
    importing: () => {
      importStart = performance.now();
    },
    reach: (v: number) => {
      real = Math.max(real, v);
    },
    stop: () => {
      io.disconnect();
      stop();
    },
  };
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
