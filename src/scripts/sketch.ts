// Dibuja la fachada en línea (components/ui/Sketch.astro) hasta un avance `p` de 0 a 1: cada trazo tiene su
// tramo, empiezan escalonados y se superponen, así el dibujo avanza parejo del suelo a los árboles.
import { gsap } from 'gsap';

export function drawSketch(paths: SVGPathElement[], p: number) {
  const step = 1 / paths.length;
  paths.forEach((path, i) => {
    const start = i * step * 0.7;
    const local = gsap.utils.clamp(0, 1, (p - start) / 0.3);
    path.style.strokeDashoffset = String(1 - local);
  });
}
