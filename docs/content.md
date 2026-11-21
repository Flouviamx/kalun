# Secciones y datos

Todo el contenido sale del sitio actual de Kalún (kalunmerida.com, revisado el 13 nov 2026), en español e inglés. Nada se agrega sin confirmarlo con el cliente.

## Orden de la portada

| Sección | Componente | Datos |
|---|---|---|
| Portada | `sections/Hero.astro` | `home.ts › hero` |
| La frase y la oferta de apertura | `sections/Statement.astro` | `home.ts › statement` |
| Departamentos | `sections/Models.astro` | `models.ts` |
| Penthouse | `sections/Penthouse.astro` | `home.ts › penthouse` |
| Lo incluido | `sections/Included.astro` | `details.ts › included` |
| Roof y amenidades | `sections/Roof.astro` | `home.ts › roof`, `details.ts › amenities` |
| Ubicación | `sections/Location.astro` | `site.ts`, `details.ts › destinations` |
| Cómo rentar | `sections/Steps.astro` | `details.ts › steps` |
| Preguntas | `sections/Faq.astro` | `details.ts › faqs` |
| Agenda tu visita | `sections/Contact.astro` | `home.ts › contact`, `lib/whatsapp.ts` |
| Pie | `layout/Footer.astro` | `home.ts › footer`, `site.ts` |

## La maqueta y el esquema del edificio

La maqueta 3D de Departamentos (y su respaldo en HTML) enciende los niveles que publica el cliente para cada modelo: Loft 1 a 5, 1 recámara 1 a 4, 2 recámaras con balcón 2 a 5, 2 recámaras con terraza nivel 1 y el penthouse en los dos últimos niveles. El estacionamiento va en sótano y planta baja y el roof arriba. Es un esquema ilustrativo: no dice cuántas unidades hay por nivel ni dónde está cada una, porque ese dato no está publicado.

## Para Google y para compartir

- Las dos portadas llevan datos estructurados (`ApartmentComplex`, `src/lib/schema.ts`): nombre, dirección, teléfono, número de departamentos y amenidades, todo de `src/data/`.
- La imagen para compartir (`public/og.jpg`, 1200 × 630) es la fachada dorada con su gradación, el logo y «Departamentos amueblados en renta · Campestre, Mérida».
- `src/pages/404.astro`: la página que no existe, con la marca y el camino de vuelta en los dos idiomas.

## Agenda tu visita

Tres preguntas (modelo, nombre y si visita esta semana, la próxima o por videollamada) arman el mensaje; se muestra como burbuja y se envía desde el WhatsApp de la persona. El sitio no guarda nada.

## Por confirmar con el cliente

- Fotos reales, planos de cada modelo y el número de unidades por nivel.
- Si el roof y el penthouse comparten el último nivel (la maqueta los dibuja por separado).
- Precios por modelo, si los quieren publicar.
- Instagram y demás redes, para el pie.
- El aviso de privacidad completo (responsable y domicilio), para enlazarlo desde el formulario.
- Para el recorrido 3D completo (edificio en su contexto, departamentos clicables y los interiores en corte): el modelo 3D del arquitecto, los planos con medidas de los 5 modelos, la ubicación de cada unidad por piso y fotos o lista de los muebles.
