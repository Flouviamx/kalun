// La pastilla fija del teléfono: aparece pasando la portada y se esconde en el contacto y el pie.
export function initDock() {
  const dock = document.querySelector<HTMLElement>('[data-dock]');
  const hero = document.querySelector('[data-hero]');
  const contact = document.getElementById('contacto');
  const footer = document.querySelector('footer');
  if (!dock || !hero) return;

  let pastHero = false;
  let inEnd = false;
  const update = () => {
    dock.dataset.show = String(pastHero && !inEnd);
  };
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
