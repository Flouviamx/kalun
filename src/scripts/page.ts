// Arranque de las páginas fuera de la portada (cada modelo, Amenidades): lo de la portada que también vive en
// ellas y, donde lo hay, el plano.
import { initContact } from './contact';
import { initDock } from './dock';
import { initFinder } from './finder';
import { initMotion } from './motion';
import { initNav } from './nav';
import { initPlans } from './plan';
import { initSmooth } from './smooth';

export function initPage() {
  initSmooth();
  initNav();
  initMotion();
  initPlans();
  initContact();
  initDock();
  initFinder();
}
