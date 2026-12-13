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

## Entorno, una vez por computadora

- **LibreDWG 0.15** (`dwg2dxf`), compilado desde su código oficial (ftp.gnu.org/gnu/libredwg). En la Mac vive
  en `~/.local/opt/libredwg`. Sin Homebrew, `./configure` pide un `pkg-config`: basta uno mínimo que
  responda su versión y «no» a todo lo demás (las dependencias de LibreDWG son opcionales).
- **Python** con `ezdxf` y `numpy` en un entorno propio: en la Mac, `~/.local/share/kalun-venv`
  (`python3 -m venv … && pip install ezdxf numpy`).
- **Blender 5.2** con Cycles en GPU (Metal en la Mac; OptiX o CUDA en la PC de render).

Las pruebas y el look se hacen en la Mac; los finales en alta y los videos, en la PC de render.

## Recursos (Poly Haven, CC0)

`python render/assets.py` baja a `render/assets/` (fuera de git, ~1 GB) los cielos de las cuatro horas, las
texturas de los acabados y la vegetación. La lista de `assets.py` es la fuente de verdad: lo que pida una escena
se agrega ahí, y cada máquina baja lo mismo. No hay palmeras en Poly Haven: se hacen por código en `scene.py`.

## La escena

```bash
blender -b -P render/scene.py -- --shot hero --time golden --res 1600x900 --samples 128 --out render/build/hero.png
```

`scene.py` importa el OBJ (con su giro pasado a la malla: z arriba, en metros), asigna un material por capa
(chukum, celosía de madera, cristal, aluminio, veneciano…), viste las ventanas (cortinas translúcidas y, según la
hora, plafones encendidos), pone el cielo de la hora, planta (ficus y palmeras por código, árboles de isla de Poly
Haven, setos y pasto cerca de la cámara), pone a las personas y encuadra con verticales rectas (la cámara va
nivelada y el encuadre se corre, como en fotografía de arquitectura). Las tomas viven en `SHOTS` (con el azimut
del sol que les conviene), las horas en `HDRI` y quién sale en cada toma en `PEOPLE`.

El sol lo pone una lámpara: el cielo se gira para que su sol caiga en el azimut de la toma y se topa en su brillo
normal (un solo sol, sin un segundo disco reflejado en los vidrios); la lámpara va al menos a 9° para que setos y
árboles no dejen el suelo entero en sombra. La cámara ve el cielo a 70% de lo que alumbra, como con polarizador.

- `--sun <grados>` cambia el azimut del sol de la toma (0 = +x), para probar la luz.
- `--no-plants` y `--no-people` quitan la vegetación o las personas (pruebas rápidas de luz y materiales).
- `--save` guarda además el `.blend` armado.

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
