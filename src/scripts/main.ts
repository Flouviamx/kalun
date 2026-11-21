// Arranque de la portada: cada pieza tiene su init en su archivo.
import { initAmenities } from './amenities';
import { initBuilding } from './building';
import { initContact } from './contact';
import { initDock } from './dock';
import { initDrag } from './drag';
import { initFinder } from './finder';
import { initHero } from './hero';
import { initModels } from './models';
import { initMotion } from './motion';
import { initNav } from './nav';
import { initRoof } from './roof';
import { initSmooth } from './smooth';

export function initSite() {
  initSmooth();
  initNav();
  initHero();
  initMotion();
  initModels();
  initBuilding();
  initRoof();
  initAmenities();
  initContact();
  initDrag();
  initDock();
  initFinder();
}
