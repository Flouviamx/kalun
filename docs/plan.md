# Plan del rediseño con renders nuevos

En diciembre el cliente pasó su material para la página (17 planos de Cabrera Arqs, el modelo 3D del arquitecto y 22 renders suyos), con permiso de uso. Con él se rehace la página: renders y videos propios desde el modelo del arquitecto, el edificio interactivo y una página por modelo. Este documento es el plan completo, para seguirlo desde cualquier computadora y en cualquier sesión. Se lee antes de tocar el rediseño, junto con [`brand.md`](./brand.md) (las referencias y la marca), [`content.md`](./content.md) (los datos) y [`render/README.md`](../render/README.md) (cómo se hacen los renders).

## Lo que quiere André

Que Kalún se sienta como un desarrollo de lujo de nivel internacional, con la identidad de Kalún, y con la vara más alta: «neta top, lo más cabrón que haya», el nivel de un sitio de 10 mil dólares. Renders propios en Blender, mucho mejores que los del arquitecto, y todo con datos reales: nada inventado.

De cada referencia se toma una idea, nunca una copia:

- **Samara** (samara.com): la gramática de app, que ya está hecha. Navbar de app con control segmentado, tarjetas redondeadas, todo limpio y tres tamaños de letra.
- **Horizonte** (horizonte-village.com): la estructura y el oficio. La pantalla de carga con dibujo y la palabra gigante; el plano general con un punto en cada edificio; la ficha de cada villa, con cifras grandes, plano, cambio de planta y pantalla completa; el buscador por pasos y la galería con contador.
- **Aria (fraxBIT)**: el «wow».
  - El edificio en 3D, en su contexto, con un botón de día y noche.
  - Al pasar el cursor por un departamento, se ilumina y sale su tarjeta.
  - Al darle clic, la cámara vuela hacia él y lo abre en un corte isométrico: una casa de muñecas amueblada, al lado de su ficha y del botón para agendar.

## Cómo trabajar con André

- **Preguntarle todo antes de invertir horas** en una pieza grande (look, horas, personas, formatos, prioridades), en tandas de preguntas con opciones y una recomendada.
- **Enseñar la primera toma** y que la apruebe antes de producir la serie. En cada paso, capturas reales. Una crítica honesta antes de decir que algo está listo.
- **Premium para él es contención y uniformidad, no efectos:**
  - tres tamaños de letra y tres medidas de espacio;
  - nada de fichas de imagen dentro de un párrafo;
  - scroll suave con Lenis y anclas que arrancan y frenan suave;
  - fotos grandes, nunca recortes chicos.
- Las respuestas, en español. Sus mensajes pueden llegar a media tarea: lo nuevo se suma sin soltar lo anterior.

## Lo decidido (12 dic 2026), con sus respuestas

| Pregunta | Respuesta |
|---|---|
| Look de los renders | Editorial fotográfico |
| Momentos del día | Hora dorada, mañana suave, día soleado, y hora azul o noche |
| De noche | Casi todos los departamentos encendidos |
| Personas | Sí, sutiles (hechas con MakeHuman) |
| Video | Sí, completo, en tres formatos: el hero del sitio, vertical para redes y una presentación |
| Edificio interactivo | Los dos: el giro fotorrealista y el 3D en tiempo real |
| Muebles de los interiores | Los de sus renders, mejorados |
| Entorno | Campestre real, cuidado |
| Dónde se renderiza | La PC de render (desde el 13 dic, todo el trabajo de render sigue ahí) |
| Numeración de las 20 unidades | La hacemos nosotros, por nivel |
| Precios | No: «Pregúntanos» |
| Páginas | Una por modelo, Amenidades, Galería y Ubicación |
| Lo primero | El render del hero |
| Permiso y medidas | El cliente lo pasó para su página: hay permiso de uso. Los m² salen de los planos |

## Lo que va a ver quien entra

1. **La carga y el hero.** La fachada se dibuja en línea (la pantalla de carga que ya existe) y entra KALÚN gigante sobre un render nuevo nuestro, no el del arquitecto.
2. **El edificio real en 3D.** Es el plano general de Horizonte, pero en 3D:
   - las 20 unidades en su lugar, cada una con su marcador;
   - día y noche: de noche se encienden las ventanas y brillan la alberca del roof y la del penthouse;
   - al pasar el cursor, la unidad se ilumina y sale una tarjeta de vidrio, por ejemplo «Loft · Nivel 3 · lado jardín»;
   - disponible o apartado solo si el cliente da el inventario (hoy no lo hay).
3. **Tocar un departamento.** La cámara entra a esa unidad y aparece su corte isométrico amueblado, con su ficha (m², recámaras, baños y nivel), su plano y el botón para agendar por WhatsApp.
4. **Una página por modelo**, como la ficha de villa de Horizonte, en español e inglés:
   - las cifras grandes (m², recámaras y baños);
   - el plano redibujado con la estética de Kalún, en pantalla completa y con cambio de planta en el penthouse;
   - el corte isométrico y los renders de ese interior;
   - en qué niveles está, con la maqueta encendida;
   - el botón para agendar.
5. **El resto:**
   - la galería con renders nuevos (la fachada en las cuatro horas, la aérea, el patio central, el roof con alberca, el gym y el coworking);
   - las amenidades, la ubicación y el contacto.

**Cambios a la portada:**
- el plano general nuevo;
- una sección del patio central con su celosía de madera y su jardín, que hoy no aparece y es de lo más bonito del proyecto;
- el roof con lo que de verdad tiene: el nivel 6 es mitad amenidades y mitad penthouse. La maqueta actual dibuja más pisos de los que hay y un roof encima del penthouse.

Los renders del arquitecto pueden ir en la galería mientras llegan los nuestros.

## Cómo se hace cada pieza

- **Renders** (Blender 5.2 y Cycles, por script; ver `render/README.md`):
  - **Exteriores:** el hero en las cuatro horas, una aérea 3/4 para el plano general, el patio central y el roof. Las tomas viven en `SHOTS` de `render/scene.py`.
  - **Interiores:** una toma principal por modelo. Los materiales salen de los renders del arquitecto (porcelanato claro, cocina olivo, granito negro, madera y chukum), con mejor luz y encuadre. Son 20 departamentos pero solo 5 distribuciones (T01, T02, T03, T04 y el penthouse): se amueblan 5 interiores, no 20.
  - **Cortes isométricos:** cada modelo visto desde arriba, sin techo y amueblado. El penthouse va en sus dos plantas.
- **3D en tiempo real:** el edificio y los interiores se arman en Blender y su luz se hornea en las texturas. Se exportan a glTF y los mueve three.js, sobre la maqueta que ya existe en `src/scripts/building/`. Debe pesar pocos MB y cada interior se descarga solo al abrirlo.
- **Giro fotorrealista:** una secuencia de unos 72 cuadros alrededor del edificio que se arrastra con el dedo o el cursor. Cómo conviven el giro y el 3D en tiempo real en la página se le propone a André antes de construirlo.
- **Video:** el loop del hero (16:9, sin corte visible al repetirse), el vertical para redes (9:16) y la presentación (16:9, más larga). La música de la presentación está por decidir con André (con licencia de uso). Todo se renderiza en la PC.
- **Datos:** los m² se calculan de los planos y las 20 unidades se numeran por nivel. Viven en `src/data/` y se publican solo cuando el cliente los confirme.

## El edificio, según los planos (por confirmar con el cliente antes de publicar)

33.10 × 13.40 m: dos alas y un núcleo al centro con escalera, elevador y un patio-jardín abierto a todos los pisos. Sótano, planta baja y 6 niveles de 3.15 m (N1 +2.95 … N6 +18.70). Las amenidades van en el ala izquierda de N6 (alberca, barra, gimnasio, coworking y medios baños) y el penthouse en N5–N6, ala derecha. Hay 31 cajones: 10 en planta baja y 21 en sótano.

| Tipo | Qué es | Superficie de los planos (a ejes) | Unidades |
|---|---|---|---|
| T01 | Loft | 12.80 × 3.975 m, ~51 m² | 7 (N1, N2, N3 ×3, N4, N5) |
| T02 | 1 recámara | la misma huella | 4 (N1–N4) |
| T03 | 2 recámaras con terraza | 12.00 × 8.025 m, ~96 m² + ~15 m² de terraza | 2 (N1) |
| T04 | 2 recámaras con balcón | ~96 m² + 3 balcones | 6 (N2 ×2, N3, N4 ×2, N5) |
| PH | Penthouse | 3 recámaras, 3½ baños, sala a doble altura y terraza con alberca propia. ~130 m² en N5 y ~124 en N6 (~254 m²), + ~36 m² de terraza con alberca y 2 balcones de ~5 m² | 1 (N5–N6) |

**Cómo se midió el penthouse (13 dic, decidido sin André).** No es un rectángulo, así que no sale de dos cotas como los demás: se sumaron los rectángulos entre los ejes de sus muros de afuera, en las dos láminas (DEM-ARQ-114 y 115) y con sus cotas de control (12.80 m de los ejes 1 a 8 y 13.425 m de H a A en el nivel 5; 19.35 m de los ejes 8 a 15 en el 6).

- **Nivel 5, ~130 m²:** la zona social con cocina, lavado, medio baño y la franja de la escalera (8.65 × 9.425 m), más la franja de la recámara con baño y vestidor (12.09 × 4.00 m, hasta el ventanal del balcón).
- **Nivel 6, ~124 m²:** la sala de TV con la escalera, sin el vacío de la doble altura (~26.6 m²), más la franja de las dos recámaras con sus baños (13.54 × 4.00 m), el baño largo de la recámara de la izquierda (4.60 × 1.875 m) y un cuarto angosto junto a la sala de TV (1.45 × 4.55 m).
- **Afuera:** la terraza con la alberca, ~36 m² (4.65 × 7.80 m, alberca incluida), y un balcón de ~5 m² por nivel. En `models.ts` el exterior es solo la terraza, como en el de 2 recámaras con terraza.

Lo que el cliente tiene que confirmar: si cuenta la escalera en los dos niveles (aquí sí), si el cuarto angosto del nivel 6 es del penthouse o del edificio (la lámina no lo nombra; tiene puerta a la sala de TV) y si sus m² son a ejes o interiores. Con esas tres dudas, el total puede bajar a unos 245 m².

Los planos llevan el aviso de derechos de Cabrera Arqs. Los nombres del propietario y del perito que aparecen en ellos nunca van en el sitio. El material del cliente no se sube al repo.

## Dónde va (13 dic)

- **Listo:**
  - el modelo convertido (`render/convert_dwg.py`: los 1,690 sólidos, sin pérdida);
  - la escena con materiales, cielo, vegetación, cortinas y plafones, y personas (`render/scene.py`, `render/people.py`);
  - los recursos de Poly Haven (`render/assets.py`);
  - la PC de render, montada el 13 dic (`render/README.md`).
- **El hero, aprobado (13 dic):** `render/build/hero-dorada-v3.png` (2560 × 1440).
  - hora dorada con `kloppenheim_06_puresky` y el sol de lado por la izquierda (215°, a 17° de altura);
  - el costado largo dorado y la fachada de la calle en sombra fresca con los cuartos encendidos;
  - el pasto de jardín corto y tupido, al sol entre las sombras de los árboles;
  - el grado de la hora dorada: lo naranja, más saturado antes de AgX, para que el costado al sol se vea dorado y no crema;
  - cuatro personas en la banqueta, de ropa clara (lino y gris piedra).

  André eligió la luz base (`Punchy` oscurecía más el primer plano) y cuatro arreglos: el sol al frente, la gente en el sol, la luz más cálida y el pasto más fino. Quedan dos detalles que no pidió cambiar: el costado perdió la sombra del árbol en su base que tenía con el sol a 9°, y el asfalto ocupa la esquina de abajo a la derecha.
- **Los exteriores, en curso.** Lo que André decidió el 13 dic:
  - **La noche es hora azul:** el cielo todavía azul y casi todos los cuartos encendidos.
  - **La aérea, con el entorno real:** la traza de la manzana alrededor de Calle 1-A Bis #324 (calles de OpenStreetMap; OSM no tiene lotes), las casas vecinas como volúmenes claros y sencillos, y sus árboles.
  - **El patio, desde el jardín:** en el nivel 01, a la altura de los ojos, con la celosía y los pisos subiendo y las verticales rectas.
  - **El roof, en hora azul:** la alberca encendida y la barra con luz cálida.

  El orden: el hero en hora azul (la primera toma, para aprobar), luego en la mañana y de día; el patio, el roof y al final la aérea, que pide armar el entorno. De cada toma nueva se enseña la primera antes de seguir.

  **El hero en las cuatro horas** (`render/build/hero-{dorada-v3,azul,manana,dia}.png`, 2560 × 1440; la hoja, `revision/hero-cuatro-horas.jpg`):
  - **Hora azul, aprobada:** el cielo con el sol abajo del horizonte, bajo para que ganen los cuartos, y el grado de la hora. El tercio de abajo queda oscuro y la planta baja sin luz (en el modelo no hay vidrio ahí): André lo aprobó así, sin luces inventadas.
  - **Mañana, en aprobación:** el sol entra por la calle (340°), la fachada de la calle al sol y el costado con luz rasante y la sombra de la palmera; el cielo visto más claro, de mañana.
  - **Día, en aprobación:** el sol alto casi de frente al costado (285°), blanco y nítido contra el azul con nubes.

  **El patio, aprobado** (`render/build/patio-dia.png`, 13 dic): de frente a la celosía desde el jardín, a 1.6 m, con lente de 14 mm. El sol de mediodía (71°) baja por la celosía hasta las plataneras; el jardín queda en sombra suave y los muros, neutros. Las plantas son las de los renders del arquitecto: plataneras, anturios, calateas, helechos y pasto. Sin personas. André la aprobó así; lo más flojo es el pasto, que de cerca se ve punteado.

  **El roof, aprobado** (`render/build/roof-azul.png`, segunda toma, 13 dic): desde un extremo de la barra, a la altura de los ojos y con lente de 20 mm, como el render del arquitecto. Al frente, la barra de mármol café oscuro; luego las mesas con su lámpara y, al fondo, la alberca encendida con la jardinera y el barandal de vidrio contra el resplandor del horizonte. La luz sale de lámparas que se ven, con la terraza oscura entre ellas, y el balance de blancos de una foto de crepúsculo. Hay una pareja en la barra y alguien en la alberca. Lo que pidió André sobre la primera toma: luz con fuente, plantas junto a la alberca, gente, muebles más finos y la barra de mármol oscuro como en los renders del arquitecto. Lo que no viene del proyecto: el arquitecto no tiene un render de noche, así que las lámparas (arbotantes, escalones, mesas, plantas) son propuesta nuestra; la jardinera y el barandal de vidrio salen de sus renders, porque el modelo los deja vacíos. André la aprobó así. Lo más flojo: de quien está en la alberca solo se ve la cabeza entre las hojas, las plantas son sobre todo siluetas, los muros altos del gimnasio y el pretil del costado son planos grandes, y el mármol refleja las puertas del gimnasio.

  **La aérea, primera toma** (`render/build/aerea-dorada.png`, 13 dic). André pidió avanzar unas horas sin preguntarle, así que lo de abajo lo decidí yo y está por revisar:
  - **El lote, ubicado:** la flecha del norte del plano de conjunto pone la calle al norte-noreste (el +x del modelo mira a 18° del norte), igual que el número par. La forma del lote cae sobre el predio desmontado del satélite, con la excavación del sótano, a 38 m de la esquina con la 42; va de la 1-A Bis a la 1-A.
  - **El entorno:** las calles y áreas verdes de OpenStreetMap y los edificios de Google Open Buildings (`render/context.py`, `render/context.json`), porque OSM casi no tiene casas aquí. Los vecinos son volúmenes claros, un punto más grises que Kalún para que el edificio resalte. Enfrente, el terreno baldío es monte tupido, como en el satélite.
  - **La cámara:** alta, sobre la esquina del monte, de frente a la fachada de la calle con los cuartos encendidos y con el costado de la celosía al sol. Se probaron tres; las otras dos enseñaban sobre todo el costado.
  - **La luz:** la hora dorada con el sol real de una mañana de diciembre (17°, por el este-sureste), que alumbra el mismo costado que el hero. Al fondo, bruma.
  - **Lo que no viene de un dato:** las alturas de los vecinos son una estimación por tamaño de huella (casas de uno o dos pisos, comercios de dos o tres), y el lugar de cada árbol es nuestro (la densidad sale del satélite). OSM no tiene lotes: los linderos no se dibujan, se leen por las casas y las calles.
  - **Lo más flojo:** los árboles son copas de maqueta (sin hojas sueltas, para que Blender aguante 4,000), varios vecinos junto al edificio salen como cajas grandes y el suelo entre casas es un tono parejo de tierra.
  - **De paso:** los comentarios del roof decían «poniente» y «norte» suponiendo otra orientación; ahora usan los ejes del modelo. Y una nota honesta: el sol de las tomas aprobadas del hero es de licencia artística (desde ese rumbo y a esa altura no sale en Mérida). A nivel de calle no se nota; en la aérea sí se notaría, por eso ahí va el real.

**La página de cada modelo, primera versión** (13 dic). André pidió avanzar unas horas sin preguntarle; lo que decidí yo y está por revisar:
- **El plano es la pieza principal**, en una tarjeta blanca a todo lo ancho bajo el nombre y sus cifras, porque todavía no hay interiores (paso 5). Cuando lleguen, una foto del interior va arriba del plano.
- **Las rutas** se llaman igual en los dos idiomas, como el resto del sitio: `/departamentos/loft`, `/1-recamara`, `/2-recamaras`, `/con-terraza` y `/penthouse`, y bajo `/en/` en inglés.
- **El penthouse cambia de nivel con «Nivel 5» y «Nivel 6»**, no «planta baja» y «planta alta», porque en el sitio la planta baja es la del edificio (el estacionamiento).
- **El loft dice «zona de dormir»** donde la lámina dice «recámara»: Kalún lo publica como espacio abierto y su ficha no cuenta recámaras.
- **La ficha de la página** suma dos datos que Kalún ya publica para todos (entrega amueblada y equipada, plazo mínimo de 12 meses) y no repite el WhatsApp: va arriba, flota al bajar y la página cierra con Agenda tu visita.
- **Lo más flojo:** la tarjeta de «Lo que tiene» queda con aire de sobra en los modelos de pocas filas; los nombres de cuartos chicos (balcones de 70 cm) quedan encima de las líneas; y las miniaturas del loft y de 1 recámara se ven chicas por lo largo de su planta.
- **Encontrado en los planos, ya corregido en la maqueta:** la terraza y la alberca del penthouse están en el nivel 5 (N.P.T. +15.40), bajo un marco de doble altura con la pérgola arriba; la maqueta las ponía en el 6. Ahora las pone en el 5, con la proporción de la lámina (la terraza es casi todo el frente y 4.7 m de fondo; la recámara con balcón queda en la esquina del costado largo) y la sala a doble altura detrás de un ventanal de los dos niveles. Las tomas del buscador se sacaron de nuevo. Los renders aprobados ya enseñan el marco de doble altura, así que no cambian.
- **Antes de publicar de verdad:** las láminas del despacho piden autorización por escrito para reproducirlas. Los planos van redibujados y sin sus textos, pero conviene que el cliente lo confirme con Cabrera Arqs. Mientras sea maqueta, el sitio no se indexa.

**Amenidades, primera versión** (13 dic). André pidió avanzar unas horas sin preguntarle; lo que decidí yo y está por revisar:
- **La pieza principal es el plano del roof**, redibujado de su lámina (DEM-ARQ-116) como los de los modelos, al lado de lo que tiene y del esquema del edificio con el roof encendido. Así se entiende que el roof es medio nivel, junto al penthouse.
- **Las fotos son las que ya están en el sitio:** nuestro roof en hora azul arriba y los renders del arquitecto de la alberca, el roof al atardecer y de noche, la caseta, el acceso y el estacionamiento. El gimnasio y el coworking no tienen foto (el arquitecto no los renderizó): salen en el plano y en la lista. Cuando haya interiores nuestros, van aquí.
- **El patio central** se repite tal cual el de la portada: es amenidad y no hay otra foto suya.
- **La navbar no cambió:** sigue llevando a las secciones de la portada y en Amenidades marca Roof. A la página se llega desde el índice de amenidades de la portada («Ver el plano del roof y todas las amenidades») y desde el pie, donde reemplaza al roof. Queda por decidir con André si la navbar lleva a las páginas.
- **Lo más flojo:** las fotos del arquitecto miden 1364 px y a todo lo ancho se ven suaves; en el teléfono, el plano del roof sale chico (va en pantalla completa) y los nombres de los medios baños tocan sus muebles.

**Galería, primera versión** (13 dic), también sin preguntarle:
- **Diez fotos, sin interiores.** Los interiores del arquitecto (cocinas, salas, recámaras y baños) no entran: están muy por debajo de nuestros renders y bajarían la página. Entran los nuestros cuando estén (paso 5); si André prefiere tenerlos mientras, son diez líneas en `galleryPage.ts`. Tampoco entra su fachada de noche, que es otro edificio junto a los nuestros, ni las tomas de la mañana, el día y la aérea, que esperan su visto bueno.
- **La cuadrícula alterna anchos** (una a todo lo ancho, dos a la mitad, la del roof a todo lo ancho y seis en tercios): las nuestras van grandes y las del arquitecto, de 1364 px, en tercios, donde no se ven suaves.
- **La galería a pantalla completa enseña la foto entera**, sin recortarla, sobre el verde de noche del sitio. En el teléfono vertical, la foto queda chica a lo ancho: se ve completa girando el teléfono.

**Ubicación, primera versión** (13 dic), también sin preguntarle:
- **Un mapa propio, no uno de Google incrustado:** las calles del norte de Mérida de OpenStreetMap, con el trazo y los colores del sitio (`render/mapa.py`), su atribución al pie y «Cómo llegar» para abrir Google Maps. Un mapa incrustado trae su propio estilo, sus anuncios de negocios y cookies; este pesa 34 KB.
- **Solo lo que el sitio ya nombra:** Kalún, el Periférico, la Prolongación Montejo, Galerías, Plaza Altabrisa, La Isla, Star Médica y el Faro del Mayab. Las universidades no se marcan, porque el sitio no dice cuáles son. El aeropuerto queda a unos 10 km al sur: en lugar de alejar el mapa hasta él, va al borde con una flecha hacia donde queda.
- **Los tiempos son los de la portada**, al lado del mapa. Al pasar por uno, el mapa enciende su vía o sus lugares en verde; en el teléfono los nombres ya están escritos.
- **La navbar no cambió:** en la página marca Ubicación y sus otras secciones llevan a la portada. La portada enlaza al mapa junto a la nota de los tiempos y el pie lleva a la página.
- **Lo más flojo:** el Periférico y Montejo tienen dos carriles en OSM y de cerca se leen como doble línea; en el teléfono el mapa es chico (los nombres bajan a 11 px) y no se puede acercar.

**El corte isométrico, primera toma** (13 dic, sin publicar; la hoja, `render/build/revision/corte-t04.jpg`), también sin preguntarle:
- **Empecé por el de 2 recámaras con balcón (T04):** son seis unidades y es el que más cuartos enseña.
- **El corte es la planta que se levanta:** los muros salen del plano redibujado y su cara de arriba va en el negro de los planos del sitio, así el corte y el plano se leen como la misma pieza (`render/corte.py`). Los muebles van en la huella que tienen en la lámina, con los materiales de los renders del arquitecto: porcelanato claro, cocina olivo con granito negro, nogal, mármol blanco y tela clara. Sale con fondo transparente y su sombra, para ir sobre una tarjeta blanca.
- **Dos maneras de verlo, para que André elija:** A, isométrico, con la cámara a 66° y los muros cortados a 1.9 m (lo alto, como closets y alacenas, llega al corte); B, en planta con la luz del día, que calza encima del plano de la página. En A, lo que está pegado a un muro del lado de la cámara se tapa: aquí, el mueble de la tele de la sala. Mirado desde el otro lado se taparían la cocina y las cómodas.
- **Lo más flojo:** los muebles son de maqueta (cajas con canto suave), no de foto; no hay puertas, y la luz es un día parejo, más clara y con menos contraste que nuestros exteriores. Para la versión final: el sofá, la cama y los textiles con más oficio, tapetes con textura y algo de vida (libros, una lámpara de pie), y después los otros cuatro modelos.
- **Dónde iría:** en la página de cada modelo, junto al plano. No va al sitio hasta que André lo apruebe.
- **Ya están amueblados el loft, el de 1 recámara y el de 2 con terraza** (13 dic, en isométrico y en planta; los cuatro en una hoja, `render/build/revision/cortes.jpg`), con lo que dice cada lámina: en el loft y el de 1 recámara, la mesa cuadrada a 45° con cuatro sillas; en el de 1 recámara, la cocina en línea contra el baño, con el refrigerador de lado, y el sillón de la recámara; en el de terraza, el sillón de exterior y su mesa redonda. En el T04 y el de terraza se sumó la barra del cuarto de lavado, que la lámina dibuja con la cocina, y los excusados quedaron a su largo (72 cm). Falta el penthouse: son dos niveles y la sala a doble altura, y su corte se decide después de que André elija entre A y B.
- **André eligió A, el isométrico** (13 dic). La página ya trae el plano visto desde arriba; el corte suma lo que al plano le falta: la altura, el grueso de los muros y cómo se siente el espacio. B se deja de hacer.
- **Segunda toma del T04, con más oficio** (13 dic, en aprobación; antes y después en `render/build/revision/corte-t04-antes-despues.jpg`). Los gabinetes de la cocina y la cómoda llevan juntas, cajones y jaladeras de latón, con zoclo remetido y el horno bajo la parrilla; el closet y la despensa, sus jaladeras. La cama tiene su tapete y dos cojines; la mesa de centro, libros y un florero; el comedor, un florero de barro; el mueble de la tele, libros; el lavabo, toallas dobladas. Hay una lámpara de pie junto al sofá. Los muros son blancos cálidos en lugar de grises, el acero ya no refleja el cielo en azul y el sol es más cálido, más alto (62°) y más ancho, así la sombra es más corta y más suave. Las cortinas recogidas se probaron y se quitaron: a esta escala se leían como cuentas blancas. André la aprobó (13 dic) y el mismo oficio ya está en el loft, el de 1 recámara y el de terraza.
- **El penthouse, en dos cortes** (14 dic, sin publicar; los dos lado a lado en `render/build/revision/corte-ph-n5-n6.jpg`). El nivel 5 va solo, cortado a 1.9 m como los demás: la escalera de 18 peraltes con su descanso, la cocina con isla y tres bancos, la sala con su tapete, el comedor redondo de seis, el medio baño, el baño principal y el vestidor en U con su isla; afuera, la terraza con los peraltes que suben a la caja de la alberca, el camastro sobre la caja y la jardinera con sus palmas, como en el render del arquitecto. Lo que dicen las láminas: la terraza y la alberca a +15.40, el interior a +15.55. El nivel 6 va encima del 5, que sube de piso a techo (lo pidió André): por la doble altura se ven la sala y el comedor de abajo, por el cubo, la escalera, y por encima de la terraza, la alberca. Arriba están la sala de TV con su sala esquinera, el cuarto de blancos (su nombre en la lámina, «C. DE BLANCOS», confirma que es del penthouse), las dos recámaras con su baño y el baño largo; lo que el 6 tiene encima del resto del edificio descansa en un bloque liso. La columna alta de la esquina de la terraza es la del render del arquitecto.
- **Lo más flojo del penthouse:** el nivel 6 deja una sombra larga a la izquierda, porque mide dos pisos; el bloque bajo el baño de la izquierda es liso, porque lo de abajo ya no es del penthouse; y el agua de la alberca es más turquesa que el veneciano azul del arquitecto.

**El giro, vista previa** (13 dic, sin publicar; para verlo, `render/build/revision/giro.html`, que se arrastra, o `giro.mp4`), también sin preguntarle:
- **Lo adelanté porque la PC estaba libre** y no depende de lo que espera aprobación: son los 72 cuadros. Cómo convive el giro con el 3D en tiempo real en la página se le propone a André antes de construirlo, como dice el plan.
- **La toma:** la luz, la bruma y el entorno real de la aérea (una mañana de diciembre, con el sol a 17°), más cerca (a 100 m y 25° arriba) y con lente de 50 mm, para que el edificio llene el cuadro de cualquier lado. Gira alrededor del centro de la torre, un cuadro cada 5°. El sol se queda quieto: el costado de la celosía sale dorado, la fachada de la calle en sombra con los cuartos encendidos y la parte de atrás a contraluz.
- **Lo más flojo:** los vecinos son volúmenes blancos sin ventanas, como en la aérea, y desde aquí se ven más, como maqueta. La parte de atrás (el muro de chukum gris y las ventanas chicas) es la vista más plana. Es una vista previa con pocas muestras: la final va a 1920 × 1080 cuando André apruebe la toma. Si la aérea cambia, el giro cambia con ella.

## Lo que sigue

| # | Qué | Estimado |
|---|---|---|
| 1 | ~~Aprobar la luz del hero~~ (13 dic) | listo |
| 2 | Exteriores: el hero en las cuatro horas, aérea, patio y roof | 2–3 días |
| 3 | ~~Datos reales: m² de los planos y las 20 unidades numeradas por nivel~~ (13 dic, sin publicar hasta que el cliente confirme; el penthouse se midió después, ver abajo) | listo |
| 4 | Páginas: una por modelo, Amenidades, Galería y Ubicación, con los renders nuevos, y los cambios de la portada (13 dic: la portada ya lleva nuestros renders y la sección del patio, y la maqueta tiene la forma de los planos; los planos de los seis modelos ya están redibujados y cada modelo tiene su página; Amenidades ya tiene la suya, con el plano del roof, Galería la suya y Ubicación la suya, con un mapa propio) | 3–4 días |
| 5 | Interiores y cortes isométricos de los cinco modelos (13 dic: André eligió el isométrico; André aprobó la segunda toma del T04 y su detalle ya está en los cuatro; el penthouse, en sus dos cortes, en aprobación; faltan los interiores) | ~1 semana |
| 6 | El edificio 3D interactivo con las 20 unidades | 3–4 días |
| 7 | Videos (tres formatos) y giro fotorrealista (13 dic: la vista previa del giro, en aprobación) | 2–3 días de armado, más horas de render |

Con los pasos 1 a 4 la página ya se ve como se quiere (~1 semana); el total son 2 a 3 semanas.

**Lo que espera de otros:**
- que el cliente confirme los m² y la numeración antes de publicarlos;
- la música de la presentación;
- hacer privado el repo `Flouviamx/kalun` (hoy es público en GitHub, y ya lleva los planos redibujados y los renders);
- que el despacho autorice publicar los planos redibujados.

En Linear es el proyecto P-FLV-69 (FLV-155 mockup, FLV-156 contenido, FLV-157 publicar y FLV-158 recorrido 3D). Cada avance se anota en [`changelog.md`](./changelog.md).
