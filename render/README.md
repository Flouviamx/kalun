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
