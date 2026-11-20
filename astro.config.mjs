// @ts-check
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'astro/config';

// El dominio sale del entorno (SITE_URL al entregar, o el de producción en Vercel); en local, el puerto del dev.
const vercelHost = process.env.VERCEL_PROJECT_PRODUCTION_URL;
const site = process.env.SITE_URL ?? (vercelHost ? `https://${vercelHost}` : 'http://localhost:4324');

export default defineConfig({
  site,
  output: 'static',
  trailingSlash: 'ignore',
  devToolbar: { enabled: false },
  vite: { plugins: [tailwindcss()] },
});
