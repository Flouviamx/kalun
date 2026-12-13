# Plan del rediseño con renders nuevos

El cliente pasó en diciembre su material para la página (planos de Cabrera Arqs, el modelo 3D y sus renders), con permiso de uso. Con él se rehace la página: renders y videos propios desde el modelo del arquitecto, una página por modelo y el edificio interactivo. Este documento guarda lo decidido y lo que sigue, para trabajarlo desde cualquier computadora; el cómo de los renders está en [`render/README.md`](../render/README.md).

## Lo decidido (André, 12 dic 2026)

- **Look:** editorial fotográfico, con la vara más alta. Antes de producir una serie se enseña la primera toma y se aprueba.
- **Horas del día:** hora dorada, mañana suave, día soleado y hora azul o noche con casi todos los departamentos encendidos.
- **Personas:** pocas y de paso, hechas con MakeHuman (`render/people.py`).
- **Entorno:** Campestre real, pero cuidado: jardines, setos y palmeras, sin basura ni cables.
- **Interiores:** los muebles de los renders del arquitecto, mejorados.
- **Video:** completo, en tres formatos: el loop del hero del sitio, vertical para redes y una presentación con música.
- **Interactivo:** el giro fotorrealista del edificio y el 3D en tiempo real. Tocas una de las 20 unidades y vuelas a su corte isométrico, con su ficha, su plano y el botón de WhatsApp (la idea de «Aria» de fraxBIT y del plano de Horizonte).
- **Unidades:** las numeramos nosotros, por nivel. **Sin precios:** «Pregúntanos».
- **Páginas nuevas:** una por modelo (como la ficha de villa de Horizonte), Amenidades, Galería y Ubicación.
- **Dónde se renderiza:** las pruebas pueden ir en cualquier máquina; los finales y los videos, en la PC de render (desde el 13 dic, todo el trabajo sigue ahí).

## El edificio, según los planos (por confirmar con el cliente antes de publicar)

33.10 × 13.40 m: dos alas y un núcleo con patio-jardín. Sótano, planta baja y 6 niveles de 3.15 m (N1 +2.95 … N6 +18.70). Amenidades en el ala izquierda de N6 (alberca, barra, gym, coworking y medios baños) y el penthouse en N5–N6, ala derecha. 31 cajones: 10 en superficie y 21 en sótano.

| Tipo | Qué es | Superficie de los planos | Unidades |
|---|---|---|---|
| T01 | Loft | 12.80 × 3.975 m, ~51 m² | 7 (N1, N2, N3 ×3, N4, N5) |
| T02 | 1 recámara | la misma huella | 4 (N1–N4) |
| T03 | 2 recámaras con terraza | 12.00 × 8.025 m, ~96 m² + ~15 m² de terraza | 2 (N1) |
| T04 | 2 recámaras con balcón | ~96 m² + 3 balcones | 6 (N2 ×2, N3, N4 ×2, N5) |
| PH | Penthouse | 3 recámaras, 3½ baños, sala a doble altura y alberca propia | 1 (N5–N6) |

Los planos llevan el aviso de derechos de Cabrera Arqs. Los nombres del propietario y del perito que aparecen en ellos no van en el sitio.

## Dónde va (13 dic)

- **Listo:** el modelo convertido (`render/convert_dwg.py`, sin pérdida), la escena con materiales, cielo, vegetación y personas (`render/scene.py`, `render/people.py`), y los recursos de Poly Haven (`render/assets.py`).
- **Hero, en aprobación:** hora dorada con `kloppenheim_06_puresky`, el sol de lado por la izquierda (215°), el costado largo dorado, la fachada de la calle en sombra con los cuartos encendidos y cuatro personas en la banqueta. La luz base ya es la de la escena (look Medium High Contrast de AgX); la alternativa más saturada es `--look Punchy`. Se le enseñan a André las dos en alta y él elige.

## Lo que sigue

| # | Qué | Estimado |
|---|---|---|
| 1 | Aprobar la luz del hero | hoy |
| 2 | Exteriores: el hero en las cuatro horas, aérea, patio y azotea | 2–3 días |
| 3 | Datos reales: m² de los planos y las 20 unidades numeradas por nivel | 1 día, en paralelo |
| 4 | Páginas: una por modelo, Amenidades, Galería y Ubicación, con los renders nuevos | 3–4 días |
| 5 | Interiores y cortes isométricos de los cinco modelos | ~1 semana |
| 6 | El edificio 3D interactivo con las 20 unidades | 3–4 días |
| 7 | Videos (tres formatos) y giro fotorrealista | 2–3 días de armado, más horas de render |

Con 1 a 4 la página ya se ve como se quiere (~1 semana); el total son 2 a 3 semanas. Cada paso nuevo se anota en [`changelog.md`](./changelog.md).
