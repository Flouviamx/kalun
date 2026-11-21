// La pastilla fija del teléfono, como las barras de Safari: aparece pasando la portada, se esconde mientras
// se baja (para no tapar lo que se lee) y vuelve en cuanto se sube. En el contacto y el pie no aparece.
export function initDock() {
  const dock = document.querySelector<HTMLElement>('[data-dock]');
  const hero = document.querySelector('[data-hero]');
  const contact = document.getElementById('contacto');
  const footer = document.querySelector('footer');
  if (!dock || !hero) return;

  let pastHero = false;
  let inEnd = false;
  let goingDown = false;
  const update = () => {
    dock.dataset.show = String(pastHero && !inEnd && !goingDown);
  };

  // La dirección del scroll, con un umbral para que un temblor del dedo no la haga parpadear.
  let lastY = window.scrollY;
  window.addEventListener(
    'scroll',
    () => {
      const y = window.scrollY;
      const dy = y - lastY;
      if (Math.abs(dy) < 8) return;
      goingDown = dy > 0;
      lastY = y;
      update();
    },
    { passive: true },
  );

  new IntersectionObserver(([en]) => {
    pastHero = !en.isIntersecting && en.boundingClientRect.top < 0;
    update();
  }).observe(hero);

  const ends = new Set<Element>();
  const endIo = new IntersectionObserver((entries) => {
    for (const en of entries) {
      if (en.isIntersecting) ends.add(en.target);
      else ends.delete(en.target);
    }
    inEnd = ends.size > 0;
    update();
  });
  if (contact) endIo.observe(contact);
  if (footer) endIo.observe(footer);
}
