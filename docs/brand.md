# Marca, referencia y movimiento

## Concepto

Kalún se presenta como un producto bien hecho y no como un anuncio de renta: calma, mucho aire, fotos grandes en tarjetas y un recorrido que se siente como una app. Mezcla dos referencias: la gramática de app de Samara (navbar segmentada, tarjetas redondeadas, pastillas) y la estructura y el oficio de Horizonte (pantalla de carga con dibujo, palabra gigante, galería con contador, titulares de tamaños mezclados, anillos). La pieza de marca es **la fachada en línea** (`components/ui/sketch.ts`): un croquis de arquitecto trazado sobre el render frontal, con tres grosores de línea, trazos que se pasan de las esquinas como a mano, sombras con achurado bajo las losas, reflejos en los vidrios, duelas, juntas de piedra, palmeras con foliolos, árboles con volumen, cipreses y una persona a escala. Es determinista (semilla fija) y sus bordes se desvanecen: nada termina en un corte. Se dibuja mientras carga la página y otra vez al bajar por el concepto (ahí, el encuadre de la torre con un árbol entero a cada lado).

## Referencia: samara.com (idea, nunca copia)

Lo que se toma de Samara y cómo se volvió de Kalún:

| En Samara | En Kalún |
|---|---|
| Navbar con control segmentado al centro | Departamentos · Penthouse · Roof · Ubicación, con un indicador blanco que sigue a la sección a la vista. Al bajar no hay barra con borde: un velo de desenfoque progresivo que se disuelve hacia abajo; sobre una tarjeta oscura (`data-nav-dark`: penthouse y contacto) toma el tono oscuro y las letras se vuelven claras |
| Tarjetas redondeadas con leyenda de vidrio y «Learn more» | `.caption` (vidrio oscuro, la palabra en blanco y el resto atenuado) junto a la pastilla de visita |
| Titulares a dos tonos | `components/ui/Title.astro`: la primera frase en tinta y la segunda en `--color-mute` |
| Frases grandes con mucho aire | La presentación: el monograma pequeño, una frase grande en peso ligero que entra línea por línea y un párrafo corto a contratiempo. Sin fichas de imagen dentro del texto: con renders de 1364 px se veían pixeleadas (se quitaron el 20 nov) |
| Tarjetas de foto a gran tamaño | Solo donde son pieza: la portada, el penthouse y el roof. Las amenidades son un índice de hotel de lujo: la lista de las ocho a la izquierda y un marco fijo a la derecha que cambia de foto al pasar por Alberca, Seguridad o Estacionamiento (`src/scripts/amenities.ts`); en el teléfono, las tres fotos en un carrusel |
| Configurador de modelos | El selector de modelos enciende sus niveles en la maqueta 3D del edificio |
| Pie de columnas con encabezado gris | Igual, rematado con el logo de Kalún a todo lo ancho (la única palabra gigante del sitio) |

## Referencia: horizonte-village.com (idea, nunca copia)

Lo que se tomó del sitio de Horizonte (un desarrollo de villas en Málaga) el 21 nov y cómo quedó en Kalún:

| En Horizonte | En Kalún |
|---|---|
| Buscador guiado a pantalla completa («1/4», línea de progreso, «Anterior») | «Encuentra tu departamento» (`layout/Finder.astro` + `scripts/finder.ts`): modelo con la toma de la maqueta de noche, nombre, cómo conocerlo y el mensaje de WhatsApp. Desde el paso 2, el modelo elegido acompaña a la derecha con sus cifras. Lo abren la portada, la navbar (desde 1400 px), Departamentos y el menú del teléfono |
| Plano general con marcadores numerados y anillos | Los marcadores de la maqueta: un círculo por nivel (1 a 5, PB, PH, Roof) con dos aros finos; verdes los del modelo elegido. Se tocan y se enfocan con teclado |
| Ficha de villa con cifras grandes («4 dormitorios, 4 baños») | La ficha de cada modelo: el número en peso ligero a escala de título y su palabra chica en versalitas. Solo lo publicado (recámaras, baños, balcón, niveles); sin metros, porque no están publicados |
| Tarjetas de tiempo arrastrables con la cifra grande | Ubicación: una fila de tarjetas con el lugar arriba y los minutos abajo; con el mouse se arrastra con inercia, con el dedo se desliza con imán, y tiene flechas (`scripts/drag.ts`) |
| Botón redondo de WhatsApp con anillos | En la computadora, abajo a la derecha (`layout/Dock.astro`), con la misma regla que la pastilla del teléfono: aparece pasando la portada, se esconde al bajar y en el contacto |
| Pantalla de carga con porcentaje | Solo en la maqueta: el monograma se dibuja y el porcentaje avanza con cada paso real de la carga |

El anillo (`.ring` en `global.css`) es la pieza que une los tres: marcadores, botón de WhatsApp y su hover que abre los aros.

Y la estructura de su portada, con lo nuestro encima (21 nov, segunda ronda):

| En Horizonte | En Kalún |
|---|---|
| Pantalla de carga: papel, dibujo a lápiz del desarrollo, monograma y «LOADING… 94%» | `layout/Preloader.astro` + `scripts/preloader.ts`: papel White Coffee, la fachada de Kalún dibujándose en línea al ritmo del porcentaje (mínimo 2.2 s la primera vez en la sesión, 1.1 s después; nunca más de 9 s), el monograma arriba y «Cargando 94%» abajo. Sube como un telón. Solo en las portadas y con movimiento |
| La palabra «HORIZONTE» a todo lo ancho sobre la foto | KALÚN a todo lo ancho arriba de la tarjeta del hero; sale de su máscara al subir el telón. Mientras se ve, el logo de la navbar se esconde |
| Arquitectura: etiqueta, cita grande y el dibujo del desarrollo a un lado | El concepto: la etiqueta «Concepto», la frase que entra por renglones, el párrafo y la fachada en línea (encuadre de la torre) que se dibuja con el scroll |
| Galería a pantalla completa con «02 / 06» y flechas | `sections/Gallery.astro`: las ocho fotos en la tarjeta redondeada, contador, pie y flechas con anillos; fundido con acercamiento leve; flechas, teclado o deslizar |
| Titulares de tamaños mezclados («PRIME LOCATION *between* MIJAS…») | `ui/MixedTitle.astro` en Ubicación y en las amenidades: mayúsculas ligeras a `titulo` y las palabras de enlace a `texto` (sigue la escala de tres tamaños) |
| Tarjeta de solicitud sobre la foto aérea | Agenda tu visita sobre la fachada de noche, con el formulario de vidrio oscuro |

Lo que no se tomó: su puerta Villas/Residencias (Kalún es un solo edificio), el mapa ilustrado (no hay uno fiel), el recorrido de interiores y el blog (no hay material).

## Paleta

| Token | Valor | Uso |
|---|---|---|
| `--color-green` | `#495B12` (Army Green) | La pastilla principal, los niveles encendidos |
| `--color-terra` | `#592F1D` (Caput Mortuum) | Cifras y precios |
| `--color-coffee` | `#E5DCD7` (White Coffee) | El monograma sobre verde |
| `--color-paper` | `#F6F2EE` | El fondo continuo de todo el sitio |
| `--color-green-night` | `#171A0D` | Tarjetas oscuras (contacto) |

El fondo es uno solo; lo oscuro vive dentro de tarjetas, nunca como franja de color.

## Tipografía

Cabinet Grotesk (la del cliente, variable 100–900), servida desde `public/fonts/cabinet-grotesk.woff2`. Titulares en 420 con tracking negativo; texto en 400. Sin etiquetas en mayúsculas espaciadas sobre los títulos.

**Tres tamaños, nada más** (tokens en `src/styles/global.css`):

| Tamaño | Clase | Medida | Para qué |
|---|---|---|---|
| Título | `text-titulo` | 32 → 50 px | Títulos de sección (`components/ui/Title.astro`), la frase de presentación y «Penthouse.» |
| Subtítulo | `text-subtitulo` | 19 → 23 px | Entradillas, nombre del modelo, renglones de listas, precios, tiempos, preguntas y columnas del pie |
| Texto | `text-texto` | 16 px | Todo lo demás: párrafos, botones, navegación, leyendas, notas y legales |

Fuera de la escala solo quedan el logo (es dibujo y se mide con su `font-size`) y las etiquetas chicas que la maqueta pega a cada nivel. No se agregan tamaños sueltos (`text-[…]`).

**El espaciado, también en tres medidas** (`--spacing-*` en `global.css`): `seccion` (entre secciones; cada sección lo lleva solo arriba, y el contacto también abajo, para que todos los cortes midan igual), `bloque` (del título a su contenido) y `pieza` (entre piezas de un mismo bloque). Se usan como `pt-seccion`, `mb-bloque` o `gap-pieza`.

## Logo

Los trazos del monograma y de la palabra salen tal cual del SVG del sitio actual (`components/ui/logo-paths.ts`). En el lockup, el monograma mide la mitad del alto de la palabra, separados por un filete, como en el original.

## Fotos

Renders del proyecto (1364 × 768). Cada uno tiene un solo lugar: fachada dorada (portada), fachada en hora azul (penthouse), roof atardecer y noche (mismo encuadre: el cruce del roof), alberca, caseta y acceso (el índice de amenidades), estacionamiento (lo incluido).

Todas llevan `.graded` (la misma gradación: un poco menos de saturación, más contraste y un punto cálido) y su marco lleva `.grain` (un grano finísimo encima). Así los renders se leen como una sola serie de fotos y no como CG, y se disimula su resolución. Las dos clases viven en `src/styles/global.css`.

## La maqueta: «Elige tu piso»

La pieza firma de Departamentos. Es una maqueta de arquitecto del edificio en tiempo real (three.js), sobre una tornamesa con su jardín y árboles de espuma:

- **Modelo** (`src/scripts/building/model.ts`): hecho por código a partir de los renders. Planta baja con acceso y recepción, niveles 1 a 5 con las bandas de madera del frente, balcones con barandal de vidrio y el costado con ventanas verticales y celosía, el penthouse de dos niveles con su terraza y alberca privada en el 5, abiertas a doble altura bajo un marco con pérgola, y el roof con su alberca, barra y jardineras. Son proporciones y carácter, no un levantamiento: por eso dice «Maqueta ilustrativa».
- **Escenario** (`stage.ts`): sol de tarde por el frente derecho (frente al sol, costado en sombra), relleno frío, oclusión ambiental (GTAO, solo en pantallas grandes), resplandor leve de las ventanas encendidas y un fondo de estudio en degradado. Lente de 24° a la altura de un fotógrafo de arquitectura.
- **Interacción**: el selector de modelos enciende en dorado los niveles del modelo; cada nivel lleva su marcador redondo con anillos (verde si el modelo lo enciende; en el teléfono solo se ven los encendidos y el que se toca, porque los niveles quedan muy juntos). Al pasar, tocar o enfocar un nivel o su marcador brilla y la leyenda dice qué modelos hay en él, según los rangos publicados. Arrastrar gira la tornamesa con inercia.
- **Carga y pantalla completa**: mientras se descarga three.js, en lugar del esquema se ve el monograma dibujándose con el porcentaje (avanza con cada paso real: el código, la escena y el primer cuadro). El botón de la esquina pone la maqueta en pantalla completa donde el navegador lo permite (el iPhone no lo da a un elemento, así que ahí no aparece).
- **Día y noche**: el control de la esquina cambia la escena en 1.6 s. De noche el fondo pasa a azul profundo, el sol se vuelve una luna fría, los departamentos tienen una luz tenue, la recepción y las albercas se encienden, y los niveles del modelo elegido brillan en dorado con un halo leve. Los textos de encima pasan a claros (`data-time` en el escenario).
- **Movimiento**: al entrar, los pisos caen a su lugar de abajo arriba y brotan los árboles; luego un vaivén muy lento. Con reduced motion no hay armado ni vaivén.
- **Rendimiento**: three.js se descarga solo cuando la sección se acerca (~150 KB gzip), solo con WebGL2 y sin ahorro de datos; dibuja solo a la vista y con la pestaña activa, DPR ≤ 2 (1.5 en teléfono). Si no se puede, queda el esquema de niveles en HTML.

Cuando llegue el modelo 3D del arquitecto, la maqueta se rehace con su geometría real y con las unidades por piso.

## Movimiento

- Pantalla de carga: la fachada se dibuja trazo por trazo con el porcentaje y el papel sube como telón (1.2 s, `expo.inOut`) mientras el dibujo baja un poco.
- Portada: con el telón, la tarjeta sube, la foto se asienta desde un acercamiento (2.6 s, `expo.out`), KALÚN sale de su máscara y entran la bienvenida, el buscador y la navbar. Con el scroll, la tarjeta se recoge.
- Concepto: la fachada en línea se dibuja con el scroll, del suelo a los árboles.
- Presentación: las palabras suben desde su máscara, un renglón tras otro (`expo.out`).
- Penthouse: arranca cerca de los dos últimos niveles y se aleja hasta mostrar el edificio.
- Roof: la tarjeta queda fija y el scroll cruza del atardecer a la noche; el control salta a cada momento.
- Pasos: la línea se llena y cada punto se enciende.
- Scroll (`src/scripts/smooth.ts`): Lenis con inercia en la rueda (`lerp` 0.075); en el teléfono queda el scroll nativo. Los saltos a una sección (`#ancla`) usan una curva quart in-out y duran de 1.1 s a 2.6 s según la distancia, y caen justo debajo de la navbar. Con reduced motion no hay Lenis ni animaciones.
