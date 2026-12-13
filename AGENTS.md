# Kalún Apartments — Guía del proyecto

Rediseño del sitio de **Kalún Apartments**: 20 departamentos amueblados en renta en Campestre, Mérida (lofts, 1 y 2 recámaras y un penthouse), con roof, alberca, gym y coworking. Lo comercializa y administra ALTHER Property. El sitio actual vive en kalunmerida.com; este repositorio es el **mockup** del rediseño que hace Flouvia.

Este archivo es el **índice**. `CLAUDE.md` lo importa (`@AGENTS.md`), así que Claude Code lo lee igual en la Mac y en Windows. Aquí van las reglas globales; cada área tiene su documento en `docs/`. **El rediseño con renders nuevos (diciembre 2026) tiene su plan completo en [`docs/plan.md`](./docs/plan.md): léelo antes de tocarlo.**

## Inicio obligatorio

1. `git pull --rebase` y `git status --short`: conserva cualquier trabajo local ajeno.
2. Abre el documento de `docs/` que corresponde a la tarea (para el rediseño y los renders, `docs/plan.md` y `render/README.md`).
3. Verifica el dato en `src/data/` antes de cambiarlo.
4. Al terminar, anota el cambio en [`docs/changelog.md`](./docs/changelog.md), corre `npm run verify` y haz commit.

## Comandos

```bash
npm run dev        # http://localhost:4324 (Astro 7 lo deja en segundo plano: astro dev stop | logs)
npm run build      # build estático → dist/
npm run check      # diagnóstico de tipos (Astro + TS)
npm test           # pruebas de la lógica (tests/*.test.ts con node:test)
npm run verify     # check + test + build
```

Runtime: Node 24 (`.nvmrc` y `engines`).

## Arquitectura en una mirada

| Capa | Decisión |
|---|---|
| Framework | Astro 7, salida 100 % estática, sin adaptador: se publica igual en Vercel o en Cloudflare |
| Estilos | Tailwind v4 sobre los tokens de `src/styles/global.css` (`@theme`); en el `<style>` de un componente solo lo que pone un script. Tipografía en tres tamaños (`text-titulo`, `text-subtitulo`, `text-texto`) y espaciado en tres medidas (`seccion`, `bloque`, `pieza`) ([`docs/brand.md › Tipografía`](./docs/brand.md#tipografía)) |
| Movimiento | GSAP 3 + ScrollTrigger y Lenis (scroll suave), en `src/scripts/` (un `init…()` por pieza, arrancan en `main.ts`); todo con `prefers-reduced-motion` |
| 3D | «Elige tu piso»: la maqueta del edificio en three.js (`src/scripts/building/`), cargada tarde, con el esquema en HTML de respaldo ([`docs/brand.md › La maqueta`](./docs/brand.md#la-maqueta-elige-tu-piso)) |
| Construcción | La gramática de samara.com como idea, nunca copia: navbar de app con control segmentado, titulares a dos tonos, tarjetas redondeadas con su leyenda de vidrio y un pie de columnas ([`docs/brand.md`](./docs/brand.md)) |
| Marca | La del cliente: Army Green `#495B12`, Caput Mortuum `#592F1D`, White Coffee `#E5DCD7` y Cabinet Grotesk (servida desde `public/fonts/`) |
| Idiomas | Español en `/` e inglés en `/en/`, una sola plantilla (`components/Home.astro`) que recibe `lang`; la copy vive en `src/data/` como `Record<Lang, …>` o campos `Localized` |
| Íconos | Gota, la librería de Flouvia (MIT): solo los que se usan, en `src/icons/` |
| Imágenes | Los renders del cliente en `src/assets/fotos/`, servidos con `astro:assets` |
| Contacto | WhatsApp con el mensaje armado (`src/lib/whatsapp.ts`); el sitio no guarda datos ni tiene backend |

## Reglas globales

- **Nada se inventa.** Cada dato (modelos, unidades, niveles, amenidades, tiempos, precios, FAQ) sale del sitio actual de Kalún y vive en `src/data/`. Si no está confirmado, no se publica.
- **Imágenes ilustrativas.** Los renders son del proyecto; el aviso «Imágenes ilustrativas…» se queda en Roof y en el pie hasta que haya fotos reales.
- **Sin precios inventados:** los modelos dicen «Pregúntanos por el precio de tu piso» y el penthouse «Precio por solicitud», como el cliente.
- **Una foto, un lugar.** Cada render aparece una vez, y nunca en recortes chicos: a 1364 px se pixelean.
- **Código por capas.** Datos en `src/data/`, lógica pura y probada en `src/lib/`, scripts del navegador en `src/scripts/`, secciones en `components/sections/`, layout en `components/layout/`, primitivas en `components/ui/`.
- **Movimiento contenido:** fade con subida leve, resortes suaves y todo atado al scroll. Con reduced motion no hay animación ni Lenis y todo se ve; si el JS no llega en 3 s, el `<head>` muestra todo.
- **Mientras sea mockup no se indexa:** `site.indexable = false` (meta robots) y `public/robots.txt` con `Disallow: /`. Se cambian juntos al entregar.
- **Varias computadoras:** el repo `Flouviamx/kalun` (GitHub) es la única fuente de verdad desde el 12 dic y cada push a `main` publica la vista previa ([`docs/deploy.md`](./docs/deploy.md)). Se trabaja en la Mac y en la PC de render: al empezar, `git pull --rebase`; al terminar, commit y push. El material del cliente (planos, modelo y renders) no va al repo.
- Validar siempre en el teléfono (390 px): sin scroll horizontal ni texto cortado.

## Directorio de documentación

| Dominio | Documento |
|---|---|
| Concepto, referencia, paleta, tipografía, logo, fotos, la maqueta y movimiento | [`docs/brand.md`](./docs/brand.md) |
| Secciones, datos y de dónde sale cada uno | [`docs/content.md`](./docs/content.md) |
| Vista previa en Vercel y entrega al cliente | [`docs/deploy.md`](./docs/deploy.md) |
| Historial de cambios y pendientes | [`docs/changelog.md`](./docs/changelog.md) |
| El rediseño con renders nuevos: lo decidido, los datos de los planos y lo que sigue | [`docs/plan.md`](./docs/plan.md) |
| Renders: del modelo del arquitecto a la escena, las personas y la PC de render | [`render/README.md`](./render/README.md) |

## Fuentes de verdad

| Tema | Fuente |
|---|---|
| Contacto, dirección, unidades, apertura | `src/data/site.ts` |
| Modelos y sus niveles | `src/data/models.ts` |
| Lo incluido, amenidades, tiempos, pasos y preguntas | `src/data/details.ts` |
| Copy de la portada (ES/EN) | `src/data/home.ts` |
| Mensajes de WhatsApp | `src/lib/whatsapp.ts` (pruebas en `tests/whatsapp.test.ts`) |
| Tokens, tipografía, pastilla y leyenda | `src/styles/global.css` |
| Logo (trazos del SVG del sitio actual) | `src/components/ui/logo-paths.ts` vía `components/ui/Logo.astro` |
| La maqueta 3D | `src/scripts/building/model.ts` (geometría) y `stage.ts` (luz, cámara e interacción) |
