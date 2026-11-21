# Despliegue

## Hoy: vista previa (mockup)

- Proyecto `kalun` en el Vercel de Flouvia (equipo `flouvia`). La URL para el cliente es **https://kalunmerida.vercel.app**: la de producción, pública. `kalun.vercel.app` no se pudo usar porque es de otra cuenta.
- Las demás URLs del proyecto (`kalun-flouvia.vercel.app` y las de cada deployment) piden sesión de Vercel: es la protección del equipo, que deja fuera solo el dominio de producción.
- Hoy se publica desde esta carpeta con `vercel deploy --prod --scope flouvia`. Cuando exista el repo privado `Flouviamx/kalun`, se conecta con `vercel git connect` y cada push a `main` publica solo.
- `noindex` en tres lugares: `site.indexable = false` (meta robots), `public/robots.txt` y la URL `*.vercel.app` sin dominio propio.
- El sitio es 100 % estático (`dist/`), sin adaptador. Preset de Astro y Node 24. La única variable es `SITE_URL=https://kalunmerida.vercel.app` en Production: sin ella, el canonical, la imagen para compartir y los datos estructurados saldrían con el dominio interno `kalun-six.vercel.app`.

## Al firmar: todo a nombre del cliente

El mismo modelo que Masuma y Dr. Love Ur Skin:

1. El cliente (o ALTHER Property) abre una cuenta de **GitHub** y una de **Cloudflare** con un correo propio del proyecto e invita a `Flouviamx` (colaboradora con escritura en GitHub; Administrator en Cloudflare). El Hobby de Vercel no permite uso comercial; el plan gratis de Cloudflare sí.
2. El repo pasa a su GitHub y se publica en Cloudflare con **Workers Builds**: comando `npm run build`, directorio `dist`, variable `SITE_URL=https://www.kalunmerida.com`.
3. El dominio `kalunmerida.com` ya es suyo: se apuntan sus DNS al Worker cuando se apruebe el cambio de sitio.
4. Se abre la indexación en el mismo commit: `site.indexable = true` en `src/data/site.ts` y `public/robots.txt` con `Allow: /` y su sitemap.
5. Se borra el proyecto `kalun` del Vercel de Flouvia y se archiva `Flouviamx/kalun`.
