// El buscador «Encuentra tu departamento»: un <dialog> a pantalla completa que abre cualquier [data-finder-open]
// (la navbar, la portada, Departamentos y el menú del teléfono). Mientras está abierto, el scroll suave de la
// página se detiene; entra con un fundido y las tarjetas suben en cascada. Sus pasos los lleva contact.ts.
import { gsap } from 'gsap';
import { getLenis, reducedMotion } from './smooth';

export function initFinder() {
  const dialog = document.querySelector<HTMLDialogElement>('[data-finder]');
  if (!dialog) return;
  let closing = false;

  const open = () => {
    if (dialog.open) return;
    dialog.showModal();
    getLenis()?.stop();
    if (reducedMotion()) return;
    gsap.fromTo(dialog, { opacity: 0 }, { opacity: 1, duration: 0.45, ease: 'power2.out' });
    const pane = dialog.querySelector<HTMLElement>('[data-pane]:not([hidden])');
    const items = pane ? [pane.querySelector('legend, p'), ...pane.querySelectorAll('.finder-card, [data-choice-when], input')] : [];
    gsap.fromTo(
      items.filter(Boolean),
      { opacity: 0, y: 26 },
      { opacity: 1, y: 0, duration: 0.9, ease: 'power3.out', stagger: 0.05, delay: 0.08, overwrite: true },
    );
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

  document.addEventListener('click', (e) => {
    const trigger = (e.target as Element | null)?.closest('[data-finder-open]');
    if (!trigger) return;
    e.preventDefault();
    open();
  });
  dialog.querySelector('[data-finder-close]')?.addEventListener('click', close);
  // Esc: el mismo cierre con fundido en vez del corte del navegador.
  dialog.addEventListener('cancel', (e) => {
    e.preventDefault();
    close();
  });
  dialog.addEventListener('close', () => getLenis()?.start());
}
