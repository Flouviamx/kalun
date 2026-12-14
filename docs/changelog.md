# Historial

## 13 dic 2026 · Renders nuevos y la PC de render

- Con el material del cliente (planos, modelo 3D y renders de Cabrera Arqs) empezó el rediseño con renders propios: lo decidido, los datos de los planos y lo que sigue, en [`plan.md`](./plan.md).
- El modelo del arquitecto se convierte sin pérdida (`render/convert_dwg.py`) y se arma en Blender con materiales, cielo, vegetación y personas de MakeHuman (`render/scene.py`, `render/people.py`).
- El hero, en hora dorada con el sol de lado: en aprobación.
- El trabajo de render sigue en la PC de render; cómo montarla, en `render/README.md`.
- La PC de render quedó montada: el material del cliente fuera del repo, LibreDWG para Windows sin compilar, el modelo convertido (los 1,690 sólidos), Poly Haven, MPFB y las ocho personas. Con la RTX 3060 en OptiX, el hero a 2560 × 1440 y 128 muestras tarda menos de un minuto (en la Mac, ~14).
- `scene.py` resuelve `--out` desde la carpeta de trabajo: con una ruta relativa, Blender en Windows guardaba en la raíz del disco.
- El hero, con la luz base que eligió André y sus dos arreglos: el sol a 17° (`sun_el` en la toma, `--sun-el` para probar), pasto de jardín corto (el alto se hacía sombra y dejaba oscuro el primer plano) y la pareja que camina de lino y arena (un color de ropa opcional por toma en `PEOPLE`). Después, la luz más cálida y el pasto más fino: el grado de la hora dorada satura solo lo naranja antes de AgX (`WARM`, `--warm`), así el costado al sol se ve dorado y el cielo, el pasto y las sombras no cambian; el pasto es chico y tupido; la ropa, lino y gris piedra. André aprobó la toma (`hero-dorada-v3`).
- El hero en hora azul: un cielo nuevo con el sol abajo del horizonte (`qwantani_dawn_puresky`, en lugar de un atardecer con el sol arriba), bajo para que ganen los cuartos encendidos, y el grado de la hora (`GRADE`: el azul del cielo a 1.5 y el naranja de los cuartos a 1.2). André la aprobó, con el suelo oscuro y sin luces inventadas.
- El hero en la mañana y de día: el sol de cada hora en la toma (`sun_by_time`: la mañana entra por la calle, el día casi de frente al costado), el relleno del cielo bajo (a 1.0 la sombra salía casi tan blanca como la luz) y, en la mañana, el cielo visto más claro (`SKY_SEEN`), porque con el sol detrás el cuadro mira el cielo más oscuro.
- El patio central (`patio-dia`, aprobado): desde el jardín a la altura de los ojos, de frente a la celosía, con el sol de mediodía bajando por la madera y el jardín en sombra suave. El jardín lleva lo que ponen los renders del arquitecto: plataneras hechas por código, anturios, calateas y helechos de Poly Haven y pasto. En el modelo, algunos muros del patio estaban dibujados dos veces en el mismo plano y salían negros: `scene.py` borra la copia interior (el hero no cambia). Cada toma puede pedir su exposición, su look y su balance de blancos.
- El roof en hora azul (`roof-azul`, aprobado). En la primera toma la barra de ónix brillaba desde dentro y la terraza salía alumbrada pareja; André pidió luz con fuente, plantas, gente, muebles más finos y la barra de mármol oscuro. Ahora la cámara está en el extremo de la barra, como en el render del arquitecto, y la luz sale de lámparas que se ven: arbotantes de luz arriba y abajo, la nariz de cada escalón de la alberca, una lámpara en cada mesa, las luces de nicho de la alberca y las que suben a las plantas. La barra es de mármol café oscuro con vetas y la contrabarra de latón. Del lado del fondo de la alberca va la jardinera de los renders, con palmas areca hechas por código, plataneras y su barandal de vidrio. Los sillones tienen arco de madera y cuerda tejida de verdad, los bancos son de madera clara y las mesas, de patas delgadas de aluminio. Hay una pareja en la barra y alguien en la alberca, con traje de baño. Cada toma puede pedir cuánto ve del cielo (`sky_seen`), su grado (`grade`) y cuánta luz llevan los cuartos (`interior`). El hero no cambia.
- La aérea con el entorno real (`aerea-dorada`, primera toma; André pidió avanzar sin preguntarle). El lote quedó ubicado: la flecha del norte del plano de conjunto pone la calle al norte-noreste y su forma cae sobre el predio desmontado del satélite, a 38 m de la esquina con la 42 y de calle a calle (1-A Bis y 1-A). `render/context.py` trae las calles y áreas verdes de OpenStreetMap y las huellas de los edificios de Google Open Buildings a `render/context.json`; la escena recorta al lote el jardín y las calles genéricas del modelo y levanta el barrio: calles con banqueta, el monte de enfrente, los vecinos como volúmenes claros y unos 4,000 árboles, con bruma al fondo. El sol es el real de una mañana de diciembre. Las palabras «poniente» y «norte» de los comentarios del roof suponían otra orientación y se cambiaron por los ejes del modelo.
- Los datos de los planos, sin publicar: las superficies a ejes de cada modelo (`models.ts › area`; falta medir el penthouse) y las 20 unidades en su lugar de cada nivel (`src/data/units.ts`), con una numeración propuesta (101 a 502). Una prueba revisa que cuadren con lo que publica Kalún. Las dos banderas (`areasConfirmed`, `unitsConfirmed`) siguen en false hasta que el cliente confirme.
- La portada con nuestros renders aprobados: el hero es la fachada dorada y el penthouse, la de hora azul (su acercamiento arranca en la esquina del penthouse); la galería abre con el roof en hora azul y suma el patio y las dos fachadas; la imagen para compartir es la fachada dorada. Las fotos nuevas son de 2560 px y cada recorte pide la que le toca: en el teléfono, la portada muestra la esquina de los balcones y el marco del penthouse y ya no sale borrosa. La foto del arquitecto que dejó de usarse (`fachada-34`) se borró.
- La sección del patio central, nueva: «Un jardín en el centro. Abierto a todos los pisos.», con el render del patio en vertical para que la celosía suba por toda la tarjeta. Va entre el penthouse y lo incluido, con su texto de los planos en los dos idiomas.
- La maqueta de Departamentos con la forma de los planos: planta baja y seis niveles (antes dibujaba ocho y un roof encima del penthouse). En el 5 y el 6 el edificio se parte: el penthouse ocupa el ala de la calle, con sus balcones en el 5 y su terraza con alberca y pérgola en el 6; en el ala del jardín hay departamentos en el 5 y el roof en el 6, con el gimnasio y el coworking cerrados al fondo y la terraza con alberca y barra. Nada va encima del penthouse. Los marcadores del 5 y del roof van en el costado, a la altura del corte; el esquema en HTML pone el penthouse al lado del 5 y del roof, y ya no muestra «Arrastra para girar» cuando no hay maqueta que girar. Las tomas del buscador (`src/assets/maqueta/`) se sacaron de nuevo de la maqueta, de noche y con cada modelo encendido.
- Los planos de los seis modelos, redibujados con trazo propio (`render/planos.py`): solo muros rellenos, divisiones, cancelería, muebles y puertas, sin cotas, ejes, sellos ni textos del despacho; el nombre de cada cuarto lo pone el sitio en su idioma (`src/assets/planos/`, `src/data/planos.json`). En la planta alta del penthouse se quitan el núcleo del edificio, el vacío del patio y la terraza de abajo, y el vacío sobre la sala dice «Doble altura»; las dos plantas comparten marco, así que al cambiar de planta caen una sobre la otra. De paso: las polilíneas reflejadas del DWG salían del otro lado del plano y en el 115 la capa `0MURO` son cotas.
- La página de cada modelo (`/departamentos/<slug>`, en los dos idiomas): el nombre con sus cifras y el WhatsApp, el plano redibujado como pieza principal (se descubre al entrar, va en pantalla completa y en el penthouse cambia de nivel deslizándose sin desalinearse), lo que tiene, dónde está en el edificio con sus niveles encendidos y los otros modelos con su plano en chico; cierra con Agenda tu visita. En el teléfono el plano se gira para llenar la pantalla a lo alto y los nombres que se enciman se acomodan solos. Cada ficha de Departamentos enlaza a su página; la navbar y el pie llevan a la portada desde ahí. El esquema de niveles pasó a su propio componente (`ui/FloorScheme.astro`), que usan Departamentos y la página. En los planos: el loft dice «zona de dormir» (es un espacio abierto) y el balcón del loft y el de 1 recámara llevan su nombre.
- La terraza y la alberca del penthouse, en su nivel: los planos las ponen en el 5 (N.P.T. +15.40), no en el 6. En la maqueta, el penthouse tiene ahora en la esquina del costado largo su recámara con balcón en los dos niveles y, en el resto del frente, la terraza con la alberca a lo largo, el pretil con barandal y las jardineras, abierta a doble altura bajo un marco que remata con la pérgola. La sala sube a doble altura detrás de un ventanal de los dos niveles. Las tomas del buscador se sacaron de nuevo.
- La página de Amenidades (`/amenidades`, en los dos idiomas): el roof en hora azul a todo lo ancho; el plano del roof redibujado de su lámina (DEM-ARQ-116) con la alberca, la terraza con barra, el gimnasio, el coworking y los medios baños, junto a lo que tiene y dónde está en el edificio; la alberca y el roof al atardecer y de noche; el patio central, y la seguridad, el acceso y el estacionamiento. La portada la enlaza desde el índice de amenidades y el pie la lista. El plano de los modelos ahora recibe cualquier planta (`ui/Plan.astro`), el esquema del edificio puede encender el roof y, fuera de la portada, la navbar ya no sigue al scroll una sección que se llame igual que la suya.
- La página de Galería (`/galeria`, en los dos idiomas): las diez fotos en una cuadrícula numerada y, al tocar una, la galería a pantalla completa con la foto entera, el contador «01 / 10» y las flechas. La galería de la portada y el pie la enlazan.
- La página de Ubicación (`/ubicacion`, en los dos idiomas): un mapa propio del norte de Mérida, trazado de OpenStreetMap (`render/mapa.py`), con Kalún, el Periférico, la Prolongación Montejo, las plazas, los hospitales y una flecha hacia el aeropuerto, y al lado los tiempos en auto; al pasar por un tiempo, el mapa enciende lo suyo. La sección de la portada y el pie la enlazan.
- El corte isométrico, primera toma (sin publicar): `render/corte.py` levanta en 3D la planta redibujada de un modelo, con los muros cortados en el negro de los planos, sin techo y amueblada con los materiales de los renders del arquitecto. Empieza por el de 2 recámaras con balcón, en isométrico y en planta, para que André elija.
- El corte de tres modelos más, amueblados según su lámina y sin publicar: el loft, el de 1 recámara y el de 2 con terraza. El de balcón suma la barra del cuarto de lavado. Falta el penthouse.
- El giro, vista previa (sin publicar): `scene.py --orbit` le da la vuelta al edificio en 72 cuadros con la luz y el entorno de la aérea, desde más cerca, para el giro que se arrastra.
- El corte, en isométrico (lo eligió André) y con más oficio, sin publicar: la cocina y la cómoda con juntas, cajones y jaladeras de latón; tapete y cojines en la cama; libros, floreros, toallas y una lámpara de pie; muros blancos cálidos y una luz más cálida con la sombra más suave. Primero en el de 2 recámaras con balcón; aprobado, ya está en los cuatro.
- El corte del penthouse, sin publicar, en sus dos niveles: el 5 con la escalera, la cocina con isla, el comedor redondo, el vestidor y la terraza con la alberca elevada; el 6 encima del 5, que sube de piso a techo, con la sala de TV, el cuarto de blancos, las dos recámaras y sus baños, y la doble altura abierta a la sala de abajo.
- Los m² del penthouse, sin publicar: a ejes en sus dos láminas, ~130 m² en el nivel 5 y ~124 en el 6 (~254 m²), sin el vacío de la doble altura, y ~36 m² de terraza con la alberca. Cómo se midió y lo que hay que confirmar, en `plan.md`.
- `npm test` corría cero pruebas en Windows: las comillas simples del patrón no funcionan en cmd. Ahora van dobles y corren igual en la Mac.
- `CLAUDE.md` ya no es un symlink: importa `AGENTS.md` (`@AGENTS.md`), así la guía se lee igual en Windows.

## 21 nov 2026 · El croquis y la galería

- La fachada en línea se rehízo como croquis de arquitecto: tres grosores, trazos a mano, sombras, reflejos, palmeras con foliolos, árboles con volumen y una persona a escala; ningún árbol queda cortado y los bordes se desvanecen.
- La galería se atoraba en la cuarta foto (la foto nueva tapaba las flechas): las fotos van en su propia capa.

## 21 nov 2026 · Estructura de Horizonte

- Pantalla de carga de la página: la fachada de Kalún se dibuja en línea con el porcentaje y sube como telón.
- Entrada nueva de la portada (sin el arco): KALÚN a todo lo ancho sale de su máscara mientras la foto se asienta.
- El concepto lleva la fachada en línea que se dibuja al bajar; la sigue una galería con contador y flechas.
- Titulares de tamaños mezclados en Ubicación y en las amenidades; Agenda tu visita va sobre la fachada de noche.
- La carga de la maqueta solo aparece si de verdad está cargando.

## 21 nov 2026 · Lo de Horizonte

- Buscador «Encuentra tu departamento» a pantalla completa: cuatro pasos con contador y línea de progreso, tarjetas con la toma de la maqueta de cada modelo y, desde el segundo paso, el modelo elegido a un lado con sus cifras. Lo abre el botón de la portada (antes «Agenda tu visita»), la navbar, Departamentos y el menú.
- La ficha de cada modelo lleva sus cifras grandes (recámaras, baños, balcón o niveles).
- La maqueta tiene marcadores redondos con anillos por nivel, pantalla de carga con el monograma y porcentaje, y pantalla completa.
- Ubicación: los tiempos son tarjetas con la cifra grande que se arrastran.
- En la computadora, el botón redondo de WhatsApp con anillos flota abajo a la derecha.

## 21 nov 2026 · Índice de amenidades y acabados

- Las amenidades pasan a un índice de hotel de lujo: la lista a la izquierda y un marco fijo que cambia de foto al pasar por Alberca, Seguridad o Estacionamiento; en el teléfono, un carrusel. Reemplaza la composición de tres fotos y la lista aparte.
- Espaciado en tres medidas (sección, bloque y pieza); todos los cortes entre secciones miden igual. La página bajó de 17 a 13 pantallas.
- El botón fijo del teléfono se esconde al bajar y vuelve al subir.
- Acabados: las fotos entran con un fundido, las flechas de los botones se deslizan, el gris de los títulos pasa contraste, página 404 con la marca, datos estructurados para Google e imagen nueva para compartir.

## 21 nov 2026 · Ritmo, fotos y noche

- Las tres tarjetas apiladas de las amenidades se cambiaron por una composición editorial (una foto grande y dos chicas a contratiempo, con su pie abajo): ya no hay cinco pantallas seguidas de fotos. El tramo fijo del roof es más corto.
- Todas las fotos llevan la misma gradación y un grano finísimo: los renders se leen como una serie de fotos.
- La maqueta tiene modo noche (botón Día/Noche): fondo azul profundo, luz tenue en los departamentos y los niveles del modelo elegido en dorado.

## 20 nov 2026 · Presentación más premium

- La frase con fichas de imagen se cambió por una presentación editorial: el monograma, una frase corta y grande en peso ligero que entra línea por línea y un párrafo a contratiempo. Sin la fila de cifras, que repetía la frase.
- La leyenda del hero ya no dice «Gran apertura el 15 de noviembre» (ya pasó): ahora nombra los modelos.
- Tipografía en tres tamaños (título, subtítulo y texto) en todo el sitio, más contenida; se quitaron los cuarenta tamaños sueltos.
- Scroll más suave: inercia en la rueda y saltos entre secciones con entrada y salida suaves y duración según la distancia.
- La navbar ya no corta el contenido con una línea: un velo de desenfoque progresivo que se disuelve hacia abajo, y sobre el penthouse y el contacto toma el tono oscuro con letras claras.

## 20 nov 2026 · Vista previa en Vercel

- Publicado en el Vercel de Flouvia (proyecto `kalun`): **https://kalunmerida.vercel.app**, con `noindex`. Ver `docs/deploy.md`.

## 20 nov 2026 · Reconstrucción

- La carpeta del proyecto apareció vacía (solo el caché de Vite, sin `.git`; no estaba en la Papelera ni en GitHub). Se reconstruyó igual a su último estado (`b786833`): el código desde la sesión que lo escribió y las fotos, el logo y la tipografía bajados de nuevo de kalunmerida.com. El historial de git anterior se perdió.

## 13 nov 2026 · «Elige tu piso»

- Departamentos estrena la maqueta 3D del edificio (three.js): tornamesa que se gira, los niveles del modelo elegido se encienden con su etiqueta, cada nivel dice qué modelos tiene y los pisos se arman al entrar. El esquema en HTML queda de respaldo sin WebGL. Ver `docs/brand.md › La maqueta`.

## 13 nov 2026 · Mockup v1

- Proyecto nuevo: Astro 7 estático, Tailwind v4, GSAP + ScrollTrigger y Lenis, en español (`/`) e inglés (`/en/`).
- Rediseño completo de la portada con la marca de Kalún y la gramática de samara.com como idea: navbar de app, portada que se abre desde el arco del monograma, frase con fichas de imagen, selector de modelos con esquema de niveles, penthouse en hora azul, lo incluido como cuenta, roof del atardecer a la noche, tarjetas apiladas, ubicación, pasos, preguntas, contacto en tres pasos hacia WhatsApp y pie de columnas con el logo a todo lo ancho.
- Todo el contenido viene del sitio actual; los pendientes con el cliente están en `docs/content.md`.

## Pendientes

- Hacer privado el repo `Flouviamx/kalun`: ya existe y publica con cada push desde el 12 dic, pero hoy es público en GitHub.
- Lo que falta confirmar con el cliente: ver `docs/content.md › Por confirmar`.
