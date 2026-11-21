// La galería: una foto encima de otra; al cambiar, la nueva entra con un fundido y se asienta desde un
// acercamiento leve, ladeada hacia donde se avanza. Flechas, teclado (← →) y deslizar con el dedo.
import { gsap } from 'gsap';
import { reducedMotion } from './smooth';

export function initGallery() {
  document.querySelectorAll<HTMLElement>('[data-gallery]').forEach(initOne);
}

function initOne(root: HTMLElement) {
  const slides = [...root.querySelectorAll<HTMLElement>('[data-slide]')];
  const index = root.querySelector<HTMLElement>('[data-gallery-index]');
  const caption = root.querySelector<HTMLElement>('[data-gallery-caption]');
  if (slides.length < 2) return;
  let cur = 0;
  let z = 1;

  const show = (to: number, dir: 1 | -1) => {
    const next = (to + slides.length) % slides.length;
    if (next === cur) return;
    const from = slides[cur];
    const slide = slides[next];
    const img = slide.querySelector('img');
    z += 1;
    slide.style.zIndex = String(z);
    slide.setAttribute('aria-hidden', 'false');
    from.setAttribute('aria-hidden', 'true');
    if (reducedMotion()) {
      slide.style.opacity = '1';
      from.style.opacity = '0';
    } else {
      gsap.fromTo(slide, { opacity: 0 }, { opacity: 1, duration: 0.9, ease: 'power2.out', overwrite: true });
      if (img) gsap.fromTo(img, { scale: 1.08, xPercent: dir * 2 }, { scale: 1, xPercent: 0, duration: 1.8, ease: 'expo.out', overwrite: true });
      gsap.to(from, { opacity: 0, duration: 0.5, delay: 0.6, overwrite: true });
    }
    cur = next;
    if (index) index.textContent = String(cur + 1).padStart(2, '0');
    if (caption) caption.textContent = img?.alt ?? '';
  };

  root.querySelector('[data-gallery-prev]')?.addEventListener('click', () => show(cur - 1, -1));
  root.querySelector('[data-gallery-next]')?.addEventListener('click', () => show(cur + 1, 1));
  root.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') show(cur + 1, 1);
    else if (e.key === 'ArrowLeft') show(cur - 1, -1);
  });

  // Deslizar: un gesto horizontal claro (más de 40 px y más ancho que alto) cambia de foto.
  let sx = 0;
  let sy = 0;
  root.addEventListener('pointerdown', (e) => {
    sx = e.clientX;
    sy = e.clientY;
  });
  root.addEventListener('pointerup', (e) => {
    const dx = e.clientX - sx;
    const dy = e.clientY - sy;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.4 && !(e.target as Element).closest('button')) show(cur + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
  });
}
