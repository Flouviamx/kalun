# Secciones y datos

Todo el contenido sale del sitio actual de Kalún (kalunmerida.com, revisado el 13 nov 2026), en español e inglés. Nada se agrega sin confirmarlo con el cliente.

## Orden de la portada

| Sección | Componente | Datos |
|---|---|---|
| Pantalla de carga | `layout/Preloader.astro` | `home.ts › loading`, `ui/sketch.ts` |
| Portada | `sections/Hero.astro` | `home.ts › hero` |
| Concepto y oferta de apertura | `sections/Statement.astro` | `home.ts › statement` |
| Galería | `sections/Gallery.astro` | `home.ts › gallery` |
| Departamentos | `sections/Models.astro` | `models.ts` |
| Penthouse | `sections/Penthouse.astro` | `home.ts › penthouse` |
| Patio central | `sections/Patio.astro` | `home.ts › patio` |
| Lo incluido | `sections/Included.astro` | `details.ts › included` |
| Roof y amenidades | `sections/Roof.astro` | `home.ts › roof`, `details.ts › amenities` |
| Ubicación (tarjetas de tiempo) | `sections/Location.astro` | `site.ts`, `details.ts › destinations` |
| Cómo rentar | `sections/Steps.astro` | `details.ts › steps` |
| Preguntas | `sections/Faq.astro` | `details.ts › faqs` |
| Agenda tu visita | `sections/Contact.astro` | `home.ts › contact`, `lib/whatsapp.ts` |
| Pie | `layout/Footer.astro` | `home.ts › footer`, `site.ts` |
| Buscador (diálogo) | `layout/Finder.astro` | `home.ts › finder` y `contact`, `models.ts`, `src/assets/maqueta/` |

## La página de cada modelo

`/departamentos/<slug>` y `/en/departamentos/<slug>` (`loft`, `1-recamara`, `2-recamaras`, `con-terraza`, `penthouse`; `models.ts › slug`), una plantilla para los dos idiomas (`components/ModelPage.astro`, textos en `modelPage.ts`):

| Pieza | Componente | Datos |
|---|---|---|
| Regreso, selector de modelos, nombre, cifras y WhatsApp | `ModelPage.astro` | `models.ts`, `home.ts › models` |
| El plano (se dibuja al entrar, pantalla completa, cambio de nivel en el penthouse) | `ui/Plan.astro`, `scripts/plan.ts` | `src/assets/planos/`, `planos.json`, `modelPage.ts › rooms` |
| Lo que tiene y dónde está en el edificio | `ModelPage.astro`, `ui/FloorScheme.astro` | `models.ts › specs, levels`, `modelPage.ts › always` |
| Los otros modelos (con su plano en chico) | `ModelPage.astro` | `models.ts`, `src/assets/planos/` |
| Agenda tu visita, pie, buscador y lo que flota | los de la portada | los de la portada |

- **Los planos** son nuestros, redibujados de las láminas del despacho con `render/planos.py`: muros, divisiones, cancelería, muebles y puertas, sin cotas, ejes, sellos ni textos del despacho, y con el nombre de cada cuarto en el idioma de la página. Dicen «Plano ilustrativo, sin escala» y no llevan medidas: los m² no se publican hasta que el cliente los confirme.
- **En el penthouse** las dos plantas comparten marco: al cambiar de nivel, el dibujo se desliza para centrar la planta a la vista y una cae exacta sobre la otra. Su planta alta no repite la terraza ni la alberca (están abajo, en el nivel 5) y nombra la doble altura sobre la sala.
- **En el teléfono** el plano se gira 90° para llenar la pantalla a lo alto; los nombres se quedan derechos y, si dos caen encimados, el de abajo baja lo justo. La pantalla completa sale donde el navegador la da a un elemento (el iPhone no: ahí el plano ya llena el ancho).
- **El loft** es un espacio abierto: su cama va en la «zona de dormir», no en una recámara. Su balcón y el de 1 recámara no tienen nombre en las láminas; lo pone `planos.py`.
- **Lo que tiene** suma a la ficha de cada modelo lo que ya publica Kalún para todos: se entrega amueblado y equipado, y el plazo mínimo es de 12 meses (`site.ts`).
- La navbar marca Departamentos; sus secciones y las del pie llevan a la portada y el cambio de idioma, a la misma página en el otro idioma. Cada ficha de Departamentos en la portada enlaza a su página.

## La página de Amenidades

`/amenidades` y `/en/amenidades`, una plantilla para los dos idiomas (`components/AmenitiesPage.astro`, textos en `amenitiesPage.ts`, que toma los nombres y detalles de `details.ts › amenities` y los pies de `home.ts › roof`):

| Pieza | Componente | Datos |
|---|---|---|
| Título y el roof en hora azul a todo lo ancho | `AmenitiesPage.astro` | `amenitiesPage.ts › hero` |
| El roof: su plano redibujado (DEM-ARQ-116), lo que tiene y dónde está en el edificio | `ui/Plan.astro`, `ui/FloorScheme.astro` | `src/assets/planos/roof.svg`, `planos.json`, `amenitiesPage.ts › roof` |
| La alberca y el roof al atardecer y de noche | `AmenitiesPage.astro` | `amenitiesPage.ts › photos` |
| El patio central | `sections/Patio.astro` (el de la portada) | `home.ts › patio` |
| Seguridad, acceso y estacionamiento, el elevador y el ducto de basura | `AmenitiesPage.astro` | `amenitiesPage.ts › access` |

- **El plano del roof** se redibuja como los de los modelos: la alberca, la terraza con barra, el gimnasio, el coworking y dos medios baños, sin cotas ni textos del despacho. Llega la escalera del edificio por un costado, sin nombre.
- La navbar marca Roof; la portada enlaza a la página desde el índice de amenidades y el pie la lista en lugar de la sección del roof.

## La página de Galería

`/galeria` y `/en/galeria` (`components/GalleryPage.astro`, textos en `galleryPage.ts`): las diez fotos del proyecto en una cuadrícula, numeradas y con su pie, y al tocar una, la galería a pantalla completa con la foto entera, el contador y las flechas (`scripts/gallery.ts › initViewer`, la misma de la portada en un `<dialog>`). Primero nuestros renders aprobados (las dos fachadas, el patio y el roof en hora azul) y después los del arquitecto (la alberca, el roof al atardecer y de noche, la caseta, el acceso y el estacionamiento). La fachada de noche del arquitecto no entra: es otro edificio junto a los nuestros. Los pies son los de la galería de la portada, que enlaza a la página, igual que el pie.

## La página de Ubicación

`/ubicacion` y `/en/ubicacion` (`components/LocationPage.astro`, textos en `locationPage.ts`, que toma la frase y la dirección de `home.ts › location`):

| Pieza | Componente | Datos |
|---|---|---|
| Título, la frase, la dirección y «Cómo llegar» (Google Maps) | `LocationPage.astro` | `locationPage.ts`, `site.ts › address` y `mapsUrl` |
| El mapa del norte de Mérida con Kalún, las dos vías y los lugares | `LocationPage.astro` | `src/assets/mapa/norte.svg` y `src/data/mapa.json` (de `render/mapa.py`) |
| Los tiempos en auto | `LocationPage.astro` | `details.ts › destinations` (los mismos de la portada) |

- **El mapa** es trazo propio sobre OpenStreetMap, con su atribución al pie: las calles en cuatro grosores y, encima, el Periférico y la Prolongación Montejo. Los lugares son los que nombran los tiempos: Galerías, Plaza Altabrisa, La Isla, Star Médica y el Faro del Mayab. El aeropuerto queda fuera del cuadro: va al borde, con una flecha hacia donde queda. Las universidades no se marcan: el sitio no dice cuáles son.
- Al pasar el cursor por una fila de los tiempos se encienden en verde su vía o sus lugares y lo demás se atenúa; al pasar por un lugar, se enciende su fila (`scripts/location.ts`). En el teléfono no hace falta: los nombres ya están escritos.
- La navbar marca Ubicación; la portada enlaza a la página junto a la nota de los tiempos («Ver el mapa») y el pie la lista en lugar de la sección.

## La maqueta y el esquema del edificio

La maqueta 3D de Departamentos (y su respaldo en HTML) enciende los niveles que publica el cliente para cada modelo: Loft 1 a 5, 1 recámara 1 a 4, 2 recámaras con balcón 2 a 5, 2 recámaras con terraza nivel 1 y el penthouse en los dos últimos niveles. Su forma es la de los planos: planta baja y seis niveles; en el 5 y el 6 el edificio se parte en dos alas, el penthouse en la de la calle y, en la del jardín, departamentos en el 5 y el roof en el 6 (alberca, terraza con barra, gimnasio y coworking). Nada va encima del penthouse. El estacionamiento va en sótano y planta baja. Es un esquema ilustrativo: no dice cuántas unidades hay por nivel ni dónde está cada una, porque ese dato no está publicado.

## Para Google y para compartir

- Las dos portadas llevan datos estructurados (`ApartmentComplex`, `src/lib/schema.ts`): nombre, dirección, teléfono, número de departamentos y amenidades, todo de `src/data/`.
- La imagen para compartir (`public/og.jpg`, 1200 × 630) es nuestra fachada a la hora dorada (`render/build/hero-dorada-v3.png`) con la gradación de las fotos (`.graded`), una sombra abajo a la izquierda, el logo y «Departamentos amueblados en renta · Campestre, Mérida».
- `src/pages/404.astro`: la página que no existe, con la marca y el camino de vuelta en los dos idiomas.

## Agenda tu visita y el buscador

Tres preguntas (modelo, nombre y si visita esta semana, la próxima o por videollamada) arman el mensaje; se muestra como burbuja y se envía desde el WhatsApp de la persona. El sitio no guarda nada. El buscador «Encuentra tu departamento» hace lo mismo a pantalla completa, con una toma de la maqueta por modelo (`src/assets/maqueta/`, sacadas de la maqueta de noche con cada modelo encendido). Los dos usan `src/scripts/contact.ts`.

## Las fotos y el patio central

La portada, el penthouse, el patio y la galería usan nuestros renders aprobados (`render/build/`, convertidos a WebP de 2560 px en `src/assets/fotos/`): la fachada dorada (`fachada-dorada`), la de hora azul (`fachada-azul`), el patio (`patio`) y el roof (`roof-azul`). Los del arquitecto (1364 px) siguen en el roof, lo incluido, el contacto y la galería mientras llegan los demás. Solo se publican las tomas que André aprobó: la mañana, el día y la aérea esperan su visto bueno.

La sección del patio central no estaba en el sitio actual: sale de los planos y del modelo del arquitecto (un patio-jardín entre las dos alas, junto a la escalera y el elevador, abierto a todos los pisos y con una celosía de madera de abajo arriba). Va a confirmarse con el cliente junto con lo demás.

## Las cifras de cada modelo

La ficha y el buscador muestran cifras grandes (`models.ts › figures`): recámaras, baños, balcón y, en el penthouse, sus dos niveles. Son las que publica Kalún. Los metros cuadrados serían la cifra principal: ya salieron de los planos (`models.ts › area`, a ejes: ~51 m² el loft y el de 1 recámara, ~96 m² los de 2 recámaras y ~15 m² la terraza; el penthouse ~254 m² en sus dos niveles y ~36 m² de terraza con alberca), pero no se publican mientras `areasConfirmed` sea false.

## Las 20 unidades (sin publicar)

`src/data/units.ts` dice qué modelo va en cada lugar de cada nivel, según las plantas de los planos (DEM-ARQ-104 a 109): 4 unidades en los niveles 1, 2 y 4, 5 en el 3 (tres lofts en el ala del jardín) y en el 5 un loft, uno de 2 recámaras y el penthouse, que sube al 6. Cuadra con lo que publica Kalún: 7 lofts, 4 de 1 recámara, 6 de 2 recámaras con balcón, 2 con terraza y el penthouse (`tests/units.test.ts`). El número de cada una (101 a 502) es propuesta nuestra: en los planos no tienen número. No se publica mientras `unitsConfirmed` sea false; es la base del edificio 3D con las 20 unidades.

## Por confirmar con el cliente

- Fotos reales. Que confirme las superficies de los planos y la posición de cada unidad (ya en `src/data/`, sin publicar) y si quiere numerarlas como proponemos.
- Que el despacho (Cabrera Arqs) autoriza publicar los planos redibujados: sus láminas piden autorización por escrito para reproducirlos. Mientras sea maqueta, el sitio no se indexa.
- Precios por modelo, si los quieren publicar.
- Instagram y demás redes, para el pie.
- El aviso de privacidad completo (responsable y domicilio), para enlazarlo desde el formulario.
- Para el recorrido 3D, el modelo del arquitecto y los planos ya llegaron (dic). Falta, si la hay, la lista o fotos de los muebles: mientras, los cortes los toman de los símbolos de las láminas y de los materiales de los renders del arquitecto.
