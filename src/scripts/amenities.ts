// El índice de amenidades: al pasar por una fila con foto (data-photo), el marco fijo de la derecha hace un
// fundido a esa foto y cambia su pie. Las filas sin foto dejan la que estaba. Solo en pantallas con cursor;
// en el teléfono las fotos van en su carrusel.
export function initAmenities() {
  const root = document.querySelector<HTMLElement>('[data-amenities]');
  if (!root) return;
  const photos = [...root.querySelectorAll<HTMLElement>('[data-amenity-photo]')];
  const captions = [...root.querySelectorAll<HTMLElement>('[data-amenity-caption]')];
  let current = photos[0]?.dataset.amenityPhoto ?? '';

  const show = (key: string) => {
    if (!key || key === current) return;
    current = key;
    for (const p of photos) {
      const on = p.dataset.amenityPhoto === key;
      p.classList.toggle('opacity-100', on);
      p.classList.toggle('scale-100', on);
      p.classList.toggle('opacity-0', !on);
      p.classList.toggle('scale-[1.04]', !on);
    }
    for (const c of captions) {
      const on = c.dataset.amenityCaption === key;
      c.classList.toggle('opacity-100', on);
      c.classList.toggle('opacity-0', !on);
    }
  };

  for (const row of root.querySelectorAll<HTMLElement>('.amenity[data-photo]')) {
    row.addEventListener('pointerenter', () => show(row.dataset.photo ?? ''));
  }
}
