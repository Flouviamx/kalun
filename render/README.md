# Render

Los renders y videos de Kalún salen del modelo 3D del arquitecto (Cabrera Arqs), con Blender 5.2 y Cycles.
El cliente pasó el material para su página: planos, modelo y renders, en la carpeta «kalun material»
(no va al repo).

## De dónde sale la geometría

El modelo es `departamentos campestre MOD 3D6.dwg`: sólidos ACIS de AutoCAD, en metros, ordenados por capa
de material (`3D-MURO`, `3D-MADERA VERTICAL`, `3D-CRISTAL`, `3D-ALUMINIO`…). Blender no lee DWG ni ACIS, así
que `convert_dwg.py` lo pasa a un OBJ con un objeto y un material por capa:

```bash
python render/convert_dwg.py "<kalun material>/departamentos campestre MOD 3D6.dwg" render/build/kalun
```

Deja en `render/build/` (fuera de git) el DXF intermedio, `kalun.obj`, `kalun.mtl` y `kalun.json`, con las
capas, las caras y las medidas. Los 1,690 sólidos se convierten sin pérdida: LibreDWG parte los registros
ACIS en pedazos y `fix_sat` los vuelve a pegar antes de leerlos.

## Los planos de cada modelo y del roof (`planos.py`)

Las páginas de los modelos y la de Amenidades dibujan sus plantas con trazo propio, no con las láminas del
despacho. `planos.py` lee los DWG de las plantas (DEM-ARQ-110 a 115 y el roof, 116) y deja
`src/assets/planos/<id>.svg` y `src/data/planos.json`:

```bash
python render/planos.py   # con el python del entorno de abajo (ezdxf); ~10 s
```

- Toma solo muros, divisiones, cancelería, muebles y puertas. Las cotas, los ejes, el marco, los sellos y todo
  texto del despacho se quedan fuera; de los textos solo se usa dónde va el nombre de cada cuarto, que el sitio
  escribe en su idioma.
- Los muros vienen como pares de líneas paralelas y se rellenan como rectángulos; si una planta sale con un
  hueco blanco en una esquina, es el umbral de `wall_rects`.
- La planta alta del penthouse (115) trae el núcleo del edificio, el vacío del patio y la terraza de abajo: sus
  `skip` los quitan, y su capa `0MURO` son cotas (no entra). Las dos plantas del penthouse comparten marco: la
  baja se corre 3.89 m y 0.16 m para caer exacta debajo de la alta.
- El roof (116) escribe sus dos medios baños sobre el muro: `drop` quita esos nombres y `extra` los pone al
  centro de cada baño. El balcón que nombra queda fuera del edificio y no sale.
- Un plano nuevo o corregido del despacho: reemplazar el DWG en «kalun material», volver a correr y revisar las
  siete plantas en captura antes de subirlas.

## Los cortes isométricos (`corte.py`)

Cada modelo en 3D, sin techo y amueblado, visto desde arriba. Están el loft (`t01`), el de 1 recámara (`t02`), el de 2 con terraza (`t03`), el de 2 con balcón (`t04`) y el penthouse en sus dos niveles (`ph-pb`, el 5, y `ph-pa`, el 6 encima del 5):

```bash
blender -b -P render/corte.py -- --model t04 --out render/build/corte-t04.png      # 2400 × 1600, ~1 min
blender -b -P render/corte.py -- --model t04 --preview                             # 1200 × 800, ~10 s
blender -b -P render/corte.py -- --model t04 --elev 89.9 --az 0                    # en planta
```

- **Los muros** salen del SVG de `planos.py`: cada rectángulo relleno sube hasta el corte (`--cut`, 1.9 m) y su
  cara de arriba va en el negro de los planos del sitio; la losa también lleva el borde negro. Si cambia una
  planta, se corre primero `planos.py`.
- **Lo demás va a mano en `MODELS`**, en metros y en el marco del SVG (x a la derecha, y hacia abajo): los pisos
  (porcelanato adentro, el de exterior en los balcones), los vidrios con su cancel, los barandales y cada mueble
  con su huella de la lámina y hacia dónde mira su frente. La mayoría de los muebles de las láminas son líneas
  sueltas, no bloques: su huella se lee del SVG agrupando sus trazos.
  Para revisarlo, se pone el render en planta (`--elev 89.9 --az 0`) al lado del plano con una retícula de un
  metro. Un mueble puede ir girado: en lugar de la dirección se da el giro en grados, y la huella es la de la
  pieza sin girar, centrada donde la pone la lámina (la mesa a 45° del loft).
- **Los muebles** son piezas por código con los materiales de los renders del arquitecto (cocina olivo con
  granito negro, nogal, mármol blanco, tela clara); las plantas son de Poly Haven. Reusa los materiales y piezas
  de `scene.py`, que por eso solo arma la escena cuando se corre directo.
- **El penthouse** suma piezas al modelo: `frame` encuadra la cámara en un tramo del SVG (los dos niveles
  comparten el marco del plano y el 5 ocupa solo una parte), `stairs` y `landings` arman la escalera peralte por peralte, `pool` la caja de la alberca con
  su agua, sus escalones y la jardinera, y un mueble con `{"z": …}` va encima de algo (el camastro sobre la caja).
  En `ph-pa`, `below` levanta primero el nivel de abajo con sus muros de piso a techo (`LEVEL`, 3.15 m) y lo baja
  un piso; `mass` es el bloque liso bajo lo que el 6 tiene encima del resto del edificio, y `solid` levanta como
  un solo bloque un muro que la lámina achura en piezas encimadas (salen en rayas).
- **La luz** es de día, con el sol por la izquierda; el fondo sale transparente con la sombra en el piso, para ir
  sobre una tarjeta. `--elev` y `--az` mueven la cámara (ortográfica), `--sun-az` y `--sun-el` el sol.

## Entorno, una vez por computadora

- **LibreDWG 0.15** (`dwg2dxf`), compilado desde su código oficial (ftp.gnu.org/gnu/libredwg). En la Mac vive
  en `~/.local/opt/libredwg`. Sin Homebrew, `./configure` pide un `pkg-config`: basta uno mínimo que
  responda su versión y «no» a todo lo demás (las dependencias de LibreDWG son opcionales).
- **Python** con `ezdxf` y `numpy` en un entorno propio: en la Mac, `~/.local/share/kalun-venv`
  (`python3 -m venv … && pip install ezdxf numpy`).
- **Blender 5.2** con Cycles en GPU (Metal en la Mac; OptiX o CUDA en la PC de render).

Desde el 13 dic todo el trabajo de render sigue en la PC de render (la Mac se suspende y tarda ~14 min por final).

### En la PC de render (Windows), una vez

Montada así el 13 dic (RTX 3060 de 12 GB, en `Desktop\kalun`):

1. `git clone https://github.com/Flouviamx/kalun.git` y `npm ci` con Node 24 (con fnm: `fnm exec --using=24
   npm.cmd ci`). El plan completo está en `docs/plan.md`.
2. Blender 5.2 con Cycles en OptiX. Mientras renderiza, Windows no debe suspenderse (Energía → Suspender: Nunca).
3. Python 3 se llama con `py` (en Windows, `python` abre la Microsoft Store). `py render/assets.py` baja ~1 GB de
   Poly Haven con el `curl` de Windows.
4. El material del cliente, de la carpeta «Kalun» de Drive, en `Desktop\kalun material` (no va al repo). El
   modelo pesa más de 10 MB y se baja con el navegador.
5. La conversión, sin compilar nada:
   - LibreDWG: el `libredwg-0.15.*-win64.zip` oficial de github.com/LibreDWG/libredwg/releases (se coteja con el
     `digest` de la release). Los archivos de su raíz (los `.exe` y las `.dll`) van en
     `%USERPROFILE%\.local\opt\libredwg\bin`, que es donde `convert_dwg.py` lo busca.
   - `ezdxf` y `numpy` en un entorno propio: `py -m venv %LOCALAPPDATA%\kalun-venv` y su `pip install ezdxf numpy`.
   - Con el `python.exe` de ese entorno, `render/convert_dwg.py` como arriba (~16 s). Deben salir 1,690 sólidos;
     las líneas «Overlong SAT line» de LibreDWG son los registros partidos que `fix_sat` vuelve a pegar.
6. Las personas: la extensión MPFB 2.0.18 (extensions.blender.org/add-ons/mpfb, o
   `blender --command extension install-file --repo user_default --enable add-on-mpfb-v2.0.18.zip`) y los assets
   de sistema de MakeHuman
   (files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip, 281 MB),
   descomprimidos en la carpeta `data` de la extensión
   (`%APPDATA%\Blender Foundation\Blender\5.2\extensions\.user\user_default\mpfb\data`).
   Después, `blender -b -P render/people.py -- --count 8`.

## Recursos (Poly Haven, CC0)

`python render/assets.py` baja a `render/assets/` (fuera de git, ~1 GB) los cielos de las cuatro horas, las
texturas de los acabados y la vegetación. La lista de `assets.py` es la fuente de verdad: lo que pida una escena
se agrega ahí, y cada máquina baja lo mismo. No hay palmeras ni plataneras en Poly Haven: se hacen por código en
`scene.py`.

## La escena

```bash
blender -b -P render/scene.py -- --shot hero --time golden --res 1600x900 --samples 128 --out render/build/hero.png
```

`scene.py` importa el OBJ (con su giro pasado a la malla: z arriba, en metros), asigna un material por capa
(chukum, celosía de madera, cristal, aluminio, veneciano…), viste las ventanas (cortinas translúcidas y, según la
hora, plafones encendidos), pone el cielo de la hora, planta (ficus y palmeras por código, árboles de isla de Poly
Haven, setos y pasto cerca de la cámara), pone a las personas y encuadra con verticales rectas (la cámara va
nivelada y el encuadre se corre, como en fotografía de arquitectura). Las tomas viven en `SHOTS` (con el azimut
del sol que les conviene), las horas en `HDRI` y quién sale en cada toma en `PEOPLE`. Una toma puede pedir además su
exposición (`exposure`), su look de AgX (`look`), su balance de blancos (`white`: temperatura y tinte) y cuánto pasto
y de qué tamaño (`grass`), cuánto ve del cielo (`sky_seen`, en lugar del de su hora en `SKY_SEEN`) y su grado
(`grade`, por hora, en lugar del de `GRADE`). El jardín del patio central se siembra siempre, con lo que dice
`PATIO_PLANTS`; el roof se amuebla siempre (`ROOF_TABLES`, `ROOF_STOOLS`, con lámparas en las mesas) y lleva la
jardinera del lado del fondo de la alberca con su barandal de vidrio (`PLANTER`, `RAIL`, `ROOF_PLANTS`). En hora azul se
encienden sus lámparas: la alberca, los arbotantes (`SCONCES`), una línea al pie de la barra, los escalones de la
alberca, las luces de las plantas y las de las mesas, cada una con su potencia arriba de `light_roof`. Una toma puede
bajar la luz de los cuartos (`interior`). En `PEOPLE`, un sexto valor pone los pies de la persona a esa altura (si no,
en la banqueta) y `SWIM` en lugar del color le quita la ropa y le pone traje de baño.

**La aérea, con el entorno real** (`context="real"` en la toma): las capas del sitio del modelo (sus calles y
banquetas de 23 m y el jardín que cubre a los vecinos) se recortan al lote, y alrededor van el suelo del barrio, las
calles con su banqueta, el monte de enfrente, las canchas, los vecinos como volúmenes claros (a su altura estimada) y
unos 4,000 árboles. Los árboles lejanos son copas sin hojas sueltas (`make_ficus(…, leaves=False)`) y solo los 60
más cercanos al edificio llevan hojas: con hojas, cada ficus son ~14 mil ramitos instanciados y miles de árboles
tumban a Blender. La toma puede pedir bruma (`haze`: inicio, profundidad y cuánto), que funde lo lejano en el color
del aire de su hora (`HAZE_COLOR`), con el pase de niebla.

**El giro** (`--orbit`): la cámara le da la vuelta al punto de la toma a su misma distancia y altura, con el sol
quieto, y escribe un cuadro por paso con su número. La toma `giro` es la de la aérea (su luz, su bruma y el entorno
real), más cerca (100 m, 25° arriba) y con lente de 50 mm, y gira alrededor del centro de la torre:

```bash
blender -b -P render/scene.py -- --shot giro --orbit 72 --res 960x540 --samples 32 --out render/build/giro/vista.png
blender -b -P render/scene.py -- --shot giro --orbit 72 --frames 0,18,36,54 …   # solo esos cuadros
```

La vista previa (960 × 540, 32 muestras) tarda unos 11 s por cuadro en la RTX 3060 (72 cuadros, ~13 min); la
escena se arma una sola vez.

## El entorno real (`context.py`)

```bash
py render/context.py        # en la Mac, python3
```

Escribe `render/context.json` (sí va en git; la escena lo lee) con las calles y áreas verdes de OpenStreetMap
(© colaboradores de OpenStreetMap, ODbL) y las huellas de los edificios de Google Open Buildings v3 (CC BY 4.0 y
ODbL), en 650 m alrededor del lote y en coordenadas del modelo. Solo usa la biblioteca estándar. Baja una vez a
`render/build/cache/` la respuesta de Overpass y la celda 8f5 de Google (314 MB): OSM casi no tiene edificios en
esta zona y la huella de Microsoft cubre la mitad.

- **La orientación:** el +x del modelo (la calle) mira a 18° del norte, al norte-noreste; el +y, a 288°
  (oeste-noroeste). Sale de la flecha del norte del plano de conjunto (DEM-ARQ-100: el bloque `NorthMedium4`,
  girado 290°) y coincide con el lado de la calle que da el número par.
- **El lote:** su forma es la capa `TERRENO` del plano de conjunto (36 × 15 m al frente y 30.6 × 12 m atrás), de la
  1-A Bis a la 1-A, movida al modelo (+8.0, -10.1). Su esquina oriente del frente está a 38 m del eje de la 42 y a
  5.5 m del eje de 1-A Bis: así cae sobre el predio desmontado del satélite, con la excavación del sótano.
- **Lo estimado:** las alturas de los vecinos (uno o dos pisos las casas, dos o tres los comercios, por tamaño de
  huella) y el lugar de cada árbol (no hay un registro de árboles; la densidad es la del satélite).

El sol lo pone una lámpara: el cielo se gira para que su sol caiga en el azimut de la toma y se topa en su brillo
normal (un solo sol, sin un segundo disco reflejado en los vidrios); la lámpara va al menos a 9° (o a lo que pida
la toma con `sun_el`) para que setos y árboles no dejen el suelo entero en sombra. La cámara ve el cielo a 70% de
lo que alumbra, como con polarizador. En `PEOPLE`, un quinto valor le da a la ropa de esa persona un color parejo
solo en esa toma.

- `--sun <grados>` cambia el azimut del sol de la toma (0 = +x), para probar la luz.
- `--sun-el <grados>` cambia su altura mínima.
- `--exposure`, `--look` y `--white <temperatura,tinte>` cambian los de la toma.
- `--warm <factor>` y `--cool <factor>` cambian cuánto se satura lo naranja y lo azul antes de AgX (1 = nada; los
  de cada hora están en `GRADE`).
- `--no-plants` y `--no-people` quitan la vegetación o las personas (pruebas rápidas de luz y materiales).
- `--save` guarda además el `.blend` armado.

## El mapa de Ubicación (`mapa.py`)

```bash
py render/mapa.py           # en la Mac, python3
```

Baja de OpenStreetMap por Overpass (© colaboradores de OpenStreetMap, ODbL) las vías del norte de Mérida y los
lugares que nombra el sitio, y escribe `src/assets/mapa/norte.svg` (las vías en cuatro grosores y, aparte, el
Periférico y la Prolongación Montejo con `data-via`) y `src/data/mapa.json` (Kalún, los lugares, dónde va el
nombre de cada vía y el aeropuerto, fuera del cuadro, en % del mapa). Kalún es el centro del lote de `context.py`.
Solo usa la biblioteca estándar y curl.

- **El cuadro** (`FRAME`) va de 3.2 km al oeste a 6 km al este y de 2.3 km al sur a 5.3 km al norte de Kalún, con
  el norte arriba. Lo que queda fuera (el aeropuerto) va al borde, en la línea que lo une con Kalún.
- **Los lugares** se buscan por su nombre en OSM (`PLACES`); si OSM cambia un nombre, el script avisa y se detiene.
- Lo bajado se guarda en `render/build/cache/mapa/`; para bajarlo de nuevo, se borra esa carpeta. Si
  overpass-api.de está saturado (502 o una página en lugar de JSON), se espera unos minutos y se corre de nuevo.

## Las personas (MakeHuman)

```bash
blender -b -P render/people.py -- --count 8
```

Arma con MPFB (MakeHuman para Blender) ocho personas variadas, dos de cada tres caminando, y las guarda en
`render/build/people.blend` (fuera de git, ~130 MB, con sus texturas dentro), una colección por persona
(`persona.NN.camina` o `persona.NN.de pie`). Las poses salen por código: cada hueso se apunta a la dirección que
debe tener. La ropa pierde su textura (algunas playeras traen el logo de MakeHuman) y toma un color sobrio.
Pide la extensión MPFB 2.0.18 instalada en Blender y los assets de sistema de MakeHuman (CC0) en su carpeta de
datos; en la PC de render se instalan igual y se corre el mismo comando, con la misma semilla.

## Lo aprendido de la luz (hero, 12–13 dic)

- **Cielo de hora dorada:** `kloppenheim_06_puresky`. El de antes (`qwantani_late_afternoon_puresky`) trae cirros
  muy tenues que el contraste de AgX vuelve rayas en el cielo.
- **El sol de lado** (215° en el hero) da la foto: un plano dorado y rasante y el otro en sombra fresca con los
  cuartos encendidos. Con el sol detrás de la cámara, los planos se aplanan.
- **El sol a 17°, no a 9°:** más bajo, las sombras se alargan y tapan el primer plano. El dorado lo da el color
  de la lámpara, no su altura.
- **Pasto de jardín, corto y tupido:** las matas altas (1.6 a 2.8 veces) se hacían sombra entre ellas con la luz
  rasante y el pasto salía oscuro con cualquier sol. Se vio quitando las plantas (`--no-plants`): sin ellas, el
  suelo sí estaba al sol. Medianas y ralas, se leían como puntos; chicas (0.18 a 0.3) y a 450 por m², es césped.
- **El dorado de la pared se pierde en AgX:** el cielo de este HDRI es de día y alumbra la pared al sol casi tanto
  como la lámpara, con luz neutra, y AgX lleva al blanco lo claro y saturado. Un sol más naranja, menos relleno o
  el balance de blancos casi no la movían (o apagaban las sombras y volvían café el pasto). Lo que sí: saturar solo
  los naranjas en el compositor, antes de AgX (`GRADE`, 1.4; a 1.6 el edificio parece pintado). Para medir, rendir
  con la lámpara apagada o sin cielo y leer el mismo parche de pared.
- **Hora azul:** un cielo con el sol ya abajo del horizonte (`qwantani_dawn_puresky`) y muy bajo (0.17): más alto,
  el cielo sale gris pálido y los cuartos no ganan. El que había (`qwantani_dusk_2`) es un atardecer con el sol
  arriba. AgX lo deja gris: el grado le sube el azul (1.5) y un poco el naranja de los cuartos (1.2).
- **Mañana y día:** el sol de cada hora sale de la toma (`sun_by_time`). Con el costado en sombra la fachada
  principal se ve gris: la mañana entra por la calle (340°) y deja el costado con luz rasante. El relleno del
  cielo, bajo también aquí (0.48 y 0.6). Con el sol detrás de la cámara el cuadro mira el cielo más oscuro y
  sale azul marino: en la mañana la cámara lo ve a 1.3 de lo que alumbra (`SKY_SEEN`; en las otras horas, 0.7).
- **Gente de ropa clara y neutra:** de marino o negro, sobre pasto, no se lee; de arena, con el grado, sale
  amarilla.
- **El relleno del cielo, bajo** (0.36 en hora dorada): con 0.9 la sombra queda casi tan clara como la luz y todo
  se ve pálido.
- **Luces de los cuartos:** plafones al fondo, pegados al techo. Un foco cerca de la cortina deja un disco blanco
  en la tela.
- **Muros dibujados dos veces:** en el modelo, algunos muros del patio tienen el acabado exterior (`3D-MURO`) y el
  interior (`3d-muros_int`) en el mismo plano. Dos caras en el mismo plano se tapan la luz una a la otra y el muro
  sale negro (el denoiser lo disfraza de verde oscuro). `drop_doubled_walls` borra la cara interior cuando una
  exterior la cubre entera (110 caras); el hero no cambia. Para buscar algo así: un render en crudo, sin denoiser, y
  pintar de un color de emisión cada capa sospechosa.
- **El patio (13 dic):** el pozo mide 4.4 m de ancho y 18 m de alto, así que el sol solo entra alto y casi de frente
  a la celosía (71°, el de mediodía en primavera o verano); de lado no entra. A 76° el pasto al sol salía blanco y su
  rebote verdeaba los muros; a 71° baja por la celosía hasta las plataneras y el jardín queda en sombra suave. La
  exposición va para la sombra (3.6, `Base Contrast`) y el tinte (10) quita lo verde de los muros: más tinte (15 o
  35) vuelve salmón la madera y apaga las plantas. El pasto, de cerca, fino y tupido sobre un suelo más claro: con el
  verde oscuro de los jardines de lejos, los huecos entre las matas se leían como grava. El bermuda de Poly Haven
  sale café fuera de su sistema de nodos.
- **El roof (13 dic):** con la barra de ónix encendida por dentro, la terraza salía alumbrada pareja y crema, como un
  cuarto sin techo: la hora azul se lee cuando la terraza queda oscura y la luz sale de lámparas que se ven
  (arbotantes, escalones, mesas). El balance de blancos va a 4600 K, como en una foto de crepúsculo: lo que alumbra el
  cielo se ve gris azulado y lo de las lámparas, cálido (`white` en la toma; un número más alto, como 7500 K,
  amarillea todo). La exposición, -1.8, y el cielo visto a 1.7 (`sky_seen`) con el azul del grado a 2.2. Las luces de
  la alberca a media agua se ven como bolas flotando; pegadas al muro, como nichos, se leen como luz de alberca. Los
  cuartos encendidos de la fachada, de cerca, queman las puertas del gimnasio y su reflejo en el mármol: la toma los
  baja a 0.3 (`interior`). Las personas de MakeHuman, a 3 m, se ven de juguete: van a 6 m o más. La 05 viste overol.
- **Albedos reales:** asfalto de 0.075 a 0.13 y pasto un poco más claro; más oscuros, el suelo sale negro.
- **Hojas comparativas:** al apilar renders en Blender, cada PNG de 16 bits se lee y se escribe como `Non-Color`.
  Si no, la gamma se aplica dos veces y la hoja se ve más oscura y dramática que el render (pasó el 13 dic).
- **Finales en la PC:** en la Mac, un 2560 × 1440 a 128 muestras tarda ~14 min, y si la Mac se suspende el render
  se queda parado.
