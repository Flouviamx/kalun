// El roof del atardecer a la noche. Con movimiento, la tarjeta queda fija y el scroll cruza los dos renders;
// el control segmentado salta a cada momento. Sin movimiento, el control solo cambia la foto.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { reducedMotion, scrollToTarget } from './smooth';

type Mode = 'dusk' | 'night';

export function initRoof() {
  const section = document.querySelector<HTMLElement>('[data-roof-section]');
  const track = section?.querySelector<HTMLElement>('[data-roof]');
  const night = section?.querySelector<HTMLElement>('[data-roof-night]');
  const buttons = [...(section?.querySelectorAll<HTMLButtonElement>('[data-roof-set]') ?? [])];
  if (!section || !track || !night) return;

  const setMode = (mode: Mode) => {
    if (section.dataset.mode === mode) return;
    section.dataset.mode = mode;
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.roofSet === mode));
  };

  if (reducedMotion()) {
    night.style.transition = 'opacity 0.6s ease';
    for (const b of buttons) {
      b.addEventListener('click', () => {
        const mode = b.dataset.roofSet as Mode;
        setMode(mode);
        night.style.opacity = mode === 'night' ? '1' : '0';
      });
    }
    return;
  }

  const st = ScrollTrigger.create({
    trigger: track,
    start: 'top 76px',
    end: 'bottom bottom',
    scrub: true,
    onUpdate: (self) => {
      const t = gsap.utils.clamp(0, 1, (self.progress - 0.15) / 0.6);
      night.style.opacity = String(t);
      setMode(t > 0.5 ? 'night' : 'dusk');
    },
  });

  for (const b of buttons) {
    b.addEventListener('click', () => {
      const mode = b.dataset.roofSet as Mode;
      const y = st.start + (st.end - st.start) * (mode === 'night' ? 0.85 : 0.05);
      scrollToTarget(y);
    });
  }
}
