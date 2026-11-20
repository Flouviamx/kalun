// La navbar: velo al bajar, el indicador del control segmentado sigue a la sección a la vista y la hoja del menú.
import { getLenis } from './smooth';

export function initNav() {
  const nav = document.getElementById('nav');
  const segments = nav?.querySelector<HTMLElement>('[data-segments]');
  const indicator = nav?.querySelector<HTMLElement>('[data-indicator]');
  const links = [...(nav?.querySelectorAll<HTMLAnchorElement>('[data-section-link]') ?? [])];
  if (!nav) return;

  const onScroll = () => {
    nav.dataset.scrolled = window.scrollY > 12 ? 'true' : 'false';
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  let active: string | null = null;
  const place = () => {
    if (!indicator || !segments) return;
    const link = links.find((l) => l.dataset.sectionLink === active);
    for (const l of links) l.dataset.active = l === link ? 'true' : 'false';
    if (!link?.parentElement) {
      indicator.style.opacity = '0';
      return;
    }
    const li = link.parentElement;
    indicator.style.opacity = '1';
    indicator.style.width = `${li.offsetWidth}px`;
    indicator.style.transform = `translateX(${li.offsetLeft}px)`;
  };

  const visible = new Set<string>();
  const io = new IntersectionObserver(
    (entries) => {
      for (const en of entries) {
        if (en.isIntersecting) visible.add(en.target.id);
        else visible.delete(en.target.id);
      }
      const order = links.map((l) => l.dataset.sectionLink ?? '');
      active = order.filter((id) => visible.has(id)).at(-1) ?? null;
      place();
    },
    { rootMargin: '-45% 0px -54% 0px' },
  );
  for (const l of links) {
    const s = l.dataset.sectionLink && document.getElementById(l.dataset.sectionLink);
    if (s) io.observe(s);
  }
  window.addEventListener('resize', place);

  // La hoja del menú en el teléfono
  const menu = document.getElementById('menu');
  const openBtn = nav.querySelector<HTMLButtonElement>('[data-menu-open]');
  const closeBtn = menu?.querySelector<HTMLButtonElement>('[data-menu-close]');
  const setOpen = (open: boolean) => {
    if (!menu || !openBtn) return;
    menu.dataset.open = String(open);
    openBtn.setAttribute('aria-expanded', String(open));
    if (open) {
      getLenis()?.stop();
      document.documentElement.style.overflow = 'hidden';
      closeBtn?.focus();
    } else {
      getLenis()?.start();
      document.documentElement.style.overflow = '';
    }
  };
  openBtn?.addEventListener('click', () => setOpen(true));
  closeBtn?.addEventListener('click', () => {
    setOpen(false);
    openBtn?.focus();
  });
  menu?.querySelectorAll('[data-menu-link]').forEach((a) => a.addEventListener('click', () => setOpen(false)));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && menu?.dataset.open === 'true') setOpen(false);
  });
}
