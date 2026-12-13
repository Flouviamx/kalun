// Arranque de las páginas fuera de la portada (cada modelo, Amenidades, Galería): lo de la portada que también
// vive en ellas y, donde los hay, el plano y la galería a pantalla completa.
import { initContact } from './contact';
import { initDock } from './dock';
import { initFinder } from './finder';
import { initViewer } from './gallery';
import { initMotion } from './motion';
import { initNav } from './nav';
import { initPlans } from './plan';
import { initSmooth } from './smooth';

export function initPage() {
  initSmooth();
  initNav();
  initMotion();
  initPlans();
  initViewer();
  initContact();
  initDock();
  initFinder();
}
