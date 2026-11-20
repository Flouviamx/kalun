import assert from 'node:assert/strict';
import { test } from 'node:test';
import { composeMessage, interestMessage, waUrl } from '../src/lib/whatsapp.ts';

test('el mensaje de un botón nombra el modelo', () => {
  assert.equal(interestMessage('es', 'ph'), 'Hola, me interesa el penthouse de Kalún (web)');
  assert.equal(interestMessage('en', 't01'), "Hi, I'm interested in the loft with balcony at Kalún (web)");
});

test('el formulario arma el mensaje con nombre y forma de visita', () => {
  assert.equal(
    composeMessage('es', 't02', '  Ana   López ', 'video'),
    'Hola, soy Ana López y me interesa el departamento de 1 recámara con balcón de Kalún. Me gustaría verlo por videollamada. (web)',
  );
  assert.equal(
    composeMessage('en', 'ph', 'Sam', 'semana'),
    "Hi, I'm Sam and I'm interested in the penthouse at Kalún. I'd like to visit this week. (web)",
  );
});

test('sin nombre queda el mensaje base', () => {
  assert.equal(composeMessage('es', 'general', '', ''), 'Hola, me interesa Kalún. (web)');
});

test('la URL de WhatsApp codifica el texto', () => {
  assert.equal(waUrl('529993357394', 'Hola, sí'), 'https://wa.me/529993357394?text=Hola%2C%20s%C3%AD');
});
