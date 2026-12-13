// Arranque de la página de cada modelo: lo de la portada que también vive aquí y el plano.
import { initContact } from './contact';
import { initDock } from './dock';
import { initFinder } from './finder';
import { initMotion } from './motion';
import { initNav } from './nav';
import { initPlans } from './plan';
import { initSmooth } from './smooth';

export function initModelPage() {
  initSmooth();
  initNav();
  initMotion();
  initPlans();
  initContact();
  initDock();
  initFinder();
}
