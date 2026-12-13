// La galería: una foto encima de otra; al cambiar, la nueva entra con un fundido y se asienta desde un
// acercamiento leve, ladeada hacia donde se avanza. Flechas, teclado (← →) y deslizar con el dedo. La de la
// página Galería vive en un <dialog> a pantalla completa que abre cada foto de la cuadrícula en la suya.
import { gsap } from 'gsap';
import { getLenis, reducedMotion } from './smooth';

export function initGallery() {
  document.querySelectorAll<HTMLElement>('[data-gallery]').forEach(initOne);
}

/** La galería a pantalla completa de la página Galería: [data-gallery-open="i"] la abre en la foto i. */
export function initViewer() {
  const dialog = document.querySelector<HTMLDialogElement>('[data-viewer]');
  const root = dialog?.querySelector<HTMLElement>('[data-gallery]');
  if (!dialog || !root) return;
  const gallery = initOne(root);
  let closing = false;

  const open = (i: number) => {
    gallery?.jump(i);
    if (dialog.open) return;
    dialog.showModal();
    getLenis()?.stop();
    root.focus();
    if (!reducedMotion()) gsap.fromTo(dialog, { opacity: 0 }, { opacity: 1, duration: 0.45, ease: 'power2.out' });
  };
  const close = () => {
    if (!dialog.open || closing) return;
    if (reducedMotion()) {
      dialog.close();
      return;
    }
    closing = true;
    gsap.to(dialog, {
      opacity: 0,
      duration: 0.35,
      ease: 'power2.in',
      onComplete: () => {
        dialog.close();
        gsap.set(dialog, { clearProps: 'opacity' });
        closing = false;
      },
    });
  };

  document.querySelectorAll<HTMLElement>('[data-gallery-open]').forEach((el) => {
    el.addEventListener('click', () => open(Number(el.dataset.galleryOpen)));
  });
  dialog.querySelector('[data-viewer-close]')?.addEventListener('click', close);
  // Esc: el mismo cierre con fundido en vez del corte del navegador.
  dialog.addEventListener('cancel', (e) => {
    e.preventDefault();
    close();
  });
  dialog.addEventListener('close', () => getLenis()?.start());
}

function initOne(root: HTMLElement) {
  const slides = [...root.querySelectorAll<HTMLElement>('[data-slide]')];
  const index = root.querySelector<HTMLElement>('[data-gallery-index]');
  const caption = root.querySelector<HTMLElement>('[data-gallery-caption]');
  if (slides.length < 2) return;
  let cur = 0;
  let z = 1;

  const label = () => {
    if (index) index.textContent = String(cur + 1).padStart(2, '0');
    if (caption) caption.textContent = slides[cur].querySelector('img')?.alt ?? '';
  };

  /** Pone la foto i sin transición (al abrir la galería a pantalla completa). */
  const jump = (i: number) => {
    cur = (i + slides.length) % slides.length;
    z += 1;
    slides.forEach((s, k) => {
      gsap.killTweensOf(s);
      s.style.opacity = k === cur ? '1' : '0';
      s.setAttribute('aria-hidden', k === cur ? 'false' : 'true');
    });
    slides[cur].style.zIndex = String(z);
    label();
  };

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
    label();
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
  return { jump };
}
