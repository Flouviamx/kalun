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

  // El tono: si bajo la navbar pasa una tarjeta oscura (data-nav-dark), el velo y las letras se vuelven
  // oscuro y claras. Se vigila una franja del alto de la barra, arriba de la ventana.
  const darkUnder = new Set<Element>();
  let toneIo: IntersectionObserver | null = null;
  const watchTone = () => {
    toneIo?.disconnect();
    darkUnder.clear();
    const band = nav.getBoundingClientRect().height * 0.6;
    toneIo = new IntersectionObserver(
      (entries) => {
        for (const en of entries) {
          if (en.isIntersecting) darkUnder.add(en.target);
          else darkUnder.delete(en.target);
        }
        nav.dataset.tone = darkUnder.size ? 'dark' : 'light';
      },
      { rootMargin: `0px 0px -${Math.max(0, window.innerHeight - band)}px 0px` },
    );
    for (const el of document.querySelectorAll('[data-nav-dark]')) toneIo.observe(el);
  };
  watchTone();
  window.addEventListener('resize', watchTone);

  // El logo de la barra se esconde mientras se ve KALÚN gigante en la portada (la idea de Horizonte: arriba,
  // la marca es la palabra grande) y vuelve en cuanto la palabra sale por arriba.
  const heroWord = document.querySelector('[data-hero-logo]');
  if (heroWord) {
    nav.dataset.logo = 'hide';
    new IntersectionObserver(([en]) => {
      nav.dataset.logo = en.isIntersecting ? 'hide' : 'show';
    }).observe(heroWord);
  }

  // Fuera de la portada, el indicador se queda en la sección de la página (un modelo: Departamentos; Amenidades:
  // Roof) y no sigue al scroll, aunque la página tenga una sección con el mismo id.
  const fixed = nav.dataset.current ?? null;
  let active: string | null = fixed;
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
    const s = !fixed && l.dataset.sectionLink && document.getElementById(l.dataset.sectionLink);
    if (s) io.observe(s);
  }
  window.addEventListener('resize', place);
  if (active) {
    place();
    void document.fonts?.ready.then(place);
  }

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
