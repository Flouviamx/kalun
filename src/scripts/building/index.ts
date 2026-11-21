// «Elige tu piso»: carga la maqueta 3D tarde (cuando Departamentos se acerca), solo con WebGL2 y sin ahorro
// de datos. Mientras tanto, y si no se puede, queda el esquema de niveles en HTML.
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

  const start = async () => {
    try {
      const { createStage } = await import('./stage');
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
      host.dataset.ready = 'true';
    } catch (err) {
      // Sin la maqueta, el esquema en HTML sigue ahí.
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
