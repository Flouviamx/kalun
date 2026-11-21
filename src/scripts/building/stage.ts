// El escenario de la maqueta: luz de tarde con sombras suaves, oclusión ambiental (GTAO), el resplandor de
// las ventanas encendidas, la tornamesa que se gira arrastrando y el armado piso por piso al entrar.
// Solo dibuja con la sección a la vista y la pestaña activa; con reduced motion no hay armado ni vaivén.
import { gsap } from 'gsap';
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { buildKalun, type LevelKey } from './model';

export interface LevelInfo {
  key: LevelKey;
  label: string;
  /** Lo que dice su marcador redondo: el número del nivel o su sigla (PB, PH, Roof). */
  tag: string;
  caption: string;
}

export interface StageOptions {
  canvas: HTMLCanvasElement;
  host: HTMLElement;
  labels: HTMLElement;
  info: LevelInfo[];
  reduced: boolean;
  onHover: (key: LevelKey | null) => void;
}

const LIT = 2.2;
const HOVER = 0.7;
const BG = '#e9e4dd';

/** De día y de noche: cada valor de la escena tiene su par, y `n` (0 = día, 1 = noche) los mezcla. */
const DAY = {
  sky: ['#f3f0ec', '#e9e4dd', '#ddd6cd'],
  fog: '#e9e4dd',
  hemiSky: '#e9eef3',
  hemiGround: '#b0a493',
  hemi: 0.7,
  sun: 3.3,
  sunColor: '#fff0dc',
  env: 0.38,
  bloom: 0.28,
  threshold: 1.45,
};
const NIGHT = {
  sky: ['#25314d', '#141c30', '#0b101c'],
  fog: '#121a2c',
  hemiSky: '#7487b0',
  hemiGround: '#1a1f2b',
  hemi: 0.24,
  sun: 0.4,
  sunColor: '#a9b9ff',
  env: 0.08,
  bloom: 0.36,
  threshold: 1.3,
};
/** Lo que brilla de noche aunque no esté elegido: alguna luz tenue en los departamentos, la recepción y el roof. */
const NIGHT_REST: Partial<Record<LevelKey, number>> = { pb: 0.7, roof: 0.8 };
const NIGHT_REST_DEFAULT = 0.14;

const mixHex = (a: string, b: string, n: number) => new THREE.Color(a).lerp(new THREE.Color(b), n);

/** Fondo de estudio: un degradado vertical (el ciclorama de una foto de maqueta) que se repinta al anochecer. */
function backdrop() {
  const c = document.createElement('canvas');
  c.width = 4;
  c.height = 256;
  const ctx = c.getContext('2d');
  const texture = new THREE.CanvasTexture(c);
  texture.colorSpace = THREE.SRGBColorSpace;
  const paint = (n: number) => {
    if (!ctx) return;
    const g = ctx.createLinearGradient(0, 0, 0, 256);
    [0, 0.62, 1].forEach((stop, i) => g.addColorStop(stop, `#${mixHex(DAY.sky[i], NIGHT.sky[i], n).getHexString()}`));
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 4, 256);
    texture.needsUpdate = true;
  };
  paint(0);
  return { texture, paint };
}

export function createStage(opts: StageOptions) {
  const { canvas, host, labels, info, reduced, onHover } = opts;
  const small = Math.min(window.innerWidth, window.innerHeight) < 700;

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, small ? 1.5 : 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.0;

  const scene = new THREE.Scene();
  const sky = backdrop();
  scene.background = sky.texture;
  const fog = new THREE.Fog(BG, 130, 230);
  scene.fog = fog;
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = DAY.env;

  // Luz de foto de arquitectura: el sol de tarde entra por el frente derecho, así el frente queda al sol,
  // el costado largo en sombra (con un relleno frío) y la sombra cae sobre la tornamesa a la vista.
  // De noche, el mismo sol se vuelve una luna fría y tenue.
  const hemi = new THREE.HemisphereLight(DAY.hemiSky, DAY.hemiGround, DAY.hemi);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(DAY.sunColor, DAY.sun);
  sun.position.set(34, 36, 32);
  sun.castShadow = true;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
  const sc = sun.shadow.camera;
  sc.left = -34;
  sc.right = 34;
  sc.top = 34;
  sc.bottom = -34;
  sc.near = 10;
  sc.far = 140;
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.04;
  sun.shadow.radius = 4;
  scene.add(sun);
  scene.add(sun.target);

  const building = buildKalun();
  scene.add(building.root);

  // Cámara de fotógrafo de arquitectura: lente largo, un poco arriba del suelo, en la esquina del frente.
  const camera = new THREE.PerspectiveCamera(24, 1, 1, 400);
  const target = new THREE.Vector3(0, 12.2, 0);
  const dir = new THREE.Vector3(-0.6, 0.2, 0.77).normalize();
  let dist = 90;
  let dolly = reduced ? 1 : 1.18;

  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 }));
  composer.addPass(new RenderPass(scene, camera));
  if (!small) {
    const gtao = new GTAOPass(scene, camera, 1, 1);
    gtao.updateGtaoMaterial({ radius: 2.2, distanceExponent: 1.6, thickness: 2.5, scale: 1.2, samples: 16 });
    gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
    gtao.blendIntensity = 1;
    composer.addPass(gtao);
  }
  // Umbral alto: solo florecen las ventanas encendidas, no la piedra al sol.
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), DAY.bloom, 0.32, DAY.threshold);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  // Estado: niveles encendidos por el modelo, el nivel bajo el puntero y la rotación de la tornamesa.
  let lit = new Set<LevelKey>();
  let hover: LevelKey | null = null;
  let rot = -0.18;
  let rotTarget = rot;
  let vel = 0;
  let dirty = true;
  let t0 = performance.now();

  const resize = () => {
    const w = host.clientWidth;
    const h = host.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    composer.setSize(w, h);
    camera.aspect = w / h;
    // Que quepa el edificio (≈30 m con su roof); a lo ancho, la tornamesa entera en horizontal y, en
    // vertical, solo el edificio y sus árboles (el disco puede salirse por los lados).
    const v = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const half = camera.aspect < 1 ? 16.5 : 25;
    dist = Math.max(18.5 / v, half / (v * camera.aspect)) * 1.02;
    if (scene.fog instanceof THREE.Fog) {
      scene.fog.near = dist * 1.25;
      scene.fog.far = dist * 2.8;
    }
    camera.updateProjectionMatrix();
    dirty = true;
  };

  const setLit = (levels: string) => {
    lit = new Set(levels.split(',').filter(Boolean) as LevelKey[]);
    dirty = true;
  };

  // Día y noche: `night` va de 0 a 1 y mezcla cielo, niebla, luces, reflejos y resplandor.
  let night = 0;
  const applyTime = () => {
    const n = night;
    sky.paint(n);
    fog.color.copy(mixHex(DAY.fog, NIGHT.fog, n));
    hemi.color.copy(mixHex(DAY.hemiSky, NIGHT.hemiSky, n));
    hemi.groundColor.copy(mixHex(DAY.hemiGround, NIGHT.hemiGround, n));
    hemi.intensity = THREE.MathUtils.lerp(DAY.hemi, NIGHT.hemi, n);
    sun.color.copy(mixHex(DAY.sunColor, NIGHT.sunColor, n));
    sun.intensity = THREE.MathUtils.lerp(DAY.sun, NIGHT.sun, n);
    scene.environmentIntensity = THREE.MathUtils.lerp(DAY.env, NIGHT.env, n);
    bloom.strength = THREE.MathUtils.lerp(DAY.bloom, NIGHT.bloom, n);
    bloom.threshold = THREE.MathUtils.lerp(DAY.threshold, NIGHT.threshold, n);
    for (const p of building.pools) p.emissiveIntensity = 0.2 + n * 1.1;
    dirty = true;
  };
  const time = { n: 0 };
  const setTime = (mode: 'day' | 'night') => {
    const to = mode === 'night' ? 1 : 0;
    gsap.killTweensOf(time);
    if (reduced) {
      time.n = to;
      night = to;
      applyTime();
      run();
      return;
    }
    gsap.to(time, {
      n: to,
      duration: 1.6,
      ease: 'power2.inOut',
      onUpdate: () => {
        night = time.n;
        applyTime();
        run();
      },
    });
  };

  // Los marcadores de los niveles, pegados a la esquina del frente: botones redondos con anillos (la idea del
  // plano general de Horizonte). Pasar o enfocar uno lo señala en la maqueta y cuenta qué hay en ese nivel.
  const tags = new Map<LevelKey, HTMLButtonElement>();
  for (const l of info) {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = 'level-tag ring';
    el.textContent = l.tag;
    el.setAttribute('aria-label', l.label);
    el.addEventListener('pointerenter', (e) => {
      if (e.pointerType === 'mouse') setHover(l.key);
    });
    el.addEventListener('pointerleave', (e) => {
      if (e.pointerType === 'mouse') setHover(null);
    });
    el.addEventListener('click', () => setHover(l.key));
    el.addEventListener('focus', () => setHover(l.key));
    el.addEventListener('blur', () => setHover(null));
    labels.append(el);
    tags.set(l.key, el);
  }
  // En la computadora se ven todos los marcadores; en el teléfono los niveles quedan muy juntos y solo se ven
  // los que enciende el modelo y el que se toca.
  const wide = window.matchMedia('(min-width: 768px)');
  const anchor = new THREE.Vector3();
  const placeTags = () => {
    const w = host.clientWidth;
    const h = host.clientHeight;
    for (const l of building.levels) {
      const el = tags.get(l.key);
      if (!el) continue;
      const isLit = lit.has(l.key);
      const on = l.group.visible && (wide.matches || isLit || hover === l.key);
      el.dataset.on = String(on);
      el.dataset.lit = String(isLit);
      el.dataset.hover = String(hover === l.key);
      el.tabIndex = on ? 0 : -1;
      if (!on) continue;
      anchor.set(-7.9, l.height * 0.5, 12.4);
      l.group.localToWorld(anchor);
      anchor.project(camera);
      el.style.transform = `translate3d(${((anchor.x + 1) / 2) * w}px, ${((1 - anchor.y) / 2) * h}px, 0) translate(calc(-100% - 1.1rem), -50%)`;
    }
  };

  // Puntero: arrastrar gira; pasar o tocar un nivel lo señala.
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  const hits = building.levels.map((l) => l.hit);
  let pressX: number | null = null;
  let lastX = 0;
  let dragged = false;

  const pick = (e: PointerEvent): LevelKey | null => {
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(hits, false)[0];
    return (hit && building.levels.find((l) => l.hit === hit.object)?.key) || null;
  };
  const setHover = (key: LevelKey | null) => {
    if (key === hover) return;
    hover = key;
    canvas.style.cursor = key ? 'pointer' : 'grab';
    onHover(key);
    dirty = true;
  };

  canvas.addEventListener('pointerdown', (e) => {
    pressX = e.clientX;
    lastX = e.clientX;
    dragged = false;
    vel = 0;
  });
  window.addEventListener('pointermove', (e) => {
    if (pressX !== null) {
      if (!dragged && Math.abs(e.clientX - pressX) > 6) {
        dragged = true;
        canvas.style.cursor = 'grabbing';
        canvas.setPointerCapture?.(e.pointerId);
      }
      if (dragged) {
        const dx = e.clientX - lastX;
        rotTarget += dx * 0.0065;
        vel = dx * 0.0065;
        lastX = e.clientX;
        dirty = true;
        return;
      }
    }
    if (e.target === canvas && e.pointerType === 'mouse') setHover(pick(e));
  });
  window.addEventListener('pointerup', (e) => {
    if (pressX !== null && !dragged && e.target === canvas) setHover(pick(e));
    if (dragged) canvas.style.cursor = hover ? 'pointer' : 'grab';
    pressX = null;
  });
  window.addEventListener('pointercancel', () => {
    pressX = null;
    dragged = false;
  });
  canvas.addEventListener('pointerleave', (e) => {
    if (e.pointerType === 'mouse' && pressX === null) setHover(null);
  });

  // El armado: cada nivel cae a su lugar, de abajo hacia arriba, y los árboles brotan. Espera a que la pantalla
  // de carga termine (`release`), para que se vea al descubrirse la maqueta.
  let built = reduced;
  let held = true;
  const build = () => {
    if (built || held) return;
    built = true;
    building.levels.forEach((l, i) => {
      l.group.position.y = l.baseY + 16;
      l.group.visible = true;
      gsap.to(l.group.position, { y: l.baseY, duration: 1.15, delay: 0.15 + i * 0.11, ease: 'power4.out', onUpdate: () => void (dirty = true) });
    });
    building.trees.forEach((t, i) => {
      gsap.fromTo(t.scale, { x: 0.001, y: 0.001, z: 0.001 }, { x: 1, y: 1, z: 1, duration: 1.1, delay: 0.6 + i * 0.05, ease: 'back.out(1.7)' });
    });
    const cam = { v: dolly };
    gsap.to(cam, {
      v: 1,
      duration: 2.6,
      ease: 'power3.out',
      onUpdate: () => {
        dolly = cam.v;
        dirty = true;
      },
    });
  };
  if (!reduced) {
    for (const l of building.levels) l.group.visible = false;
    for (const t of building.trees) t.scale.setScalar(0.001);
  }

  // Bucle: solo con la sección a la vista y la pestaña activa.
  let visible = false;
  let raf = 0;
  const frame = (now: number) => {
    raf = 0;
    if (!visible || document.hidden) return;
    const dt = Math.min(0.05, (now - t0) / 1000);
    t0 = now;

    if (!reduced && pressX === null) {
      rotTarget += vel;
      vel *= 0.93;
      if (Math.abs(vel) < 0.0001) vel = 0;
    }
    const sway = reduced ? 0 : Math.sin(now / 5200) * 0.05;
    const prev = rot;
    rot += (rotTarget - rot) * (reduced ? 1 : 0.14);
    building.turntable.rotation.y = rot + sway;
    if (Math.abs(rot - prev) > 1e-5 || !reduced) dirty = true;

    for (const l of building.levels) {
      const rest = l.rest + night * (NIGHT_REST[l.key] ?? NIGHT_REST_DEFAULT);
      const want = rest + (lit.has(l.key) ? LIT + night * 0.15 : 0) + (hover === l.key ? HOVER : 0);
      const cur = l.glow.emissiveIntensity;
      const next = reduced ? want : cur + (want - cur) * Math.min(1, dt * 7);
      if (Math.abs(next - cur) > 0.002) {
        l.glow.emissiveIntensity = next;
        dirty = true;
      }
    }

    if (dirty) {
      camera.position.copy(target).addScaledVector(dir, dist * dolly);
      camera.lookAt(target);
      composer.render();
      placeTags();
      dirty = false;
    }
    raf = requestAnimationFrame(frame);
  };
  const run = () => {
    if (!raf && visible && !document.hidden) {
      t0 = performance.now();
      raf = requestAnimationFrame(frame);
    }
  };

  const io = new IntersectionObserver(
    ([en]) => {
      visible = en.isIntersecting;
      if (visible && en.intersectionRatio > 0.25) build();
      run();
    },
    { threshold: [0, 0.25, 0.6] },
  );
  io.observe(host);
  document.addEventListener('visibilitychange', run);
  new ResizeObserver(() => {
    resize();
    run();
  }).observe(host);
  resize();
  canvas.style.cursor = 'grab';

  return {
    setLit,
    setTime,
    release: () => {
      held = false;
      if (visible) build();
    },
    render: () => {
      dirty = true;
      run();
    },
  };
}
