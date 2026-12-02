#include "i2c.h"

#include <Arduino.h>
#include <Wire.h>

#include "config.h"

uint32_t velocidadI2C = VELOCIDAD_I2C;

// Manda un mensaje corto a una pieza y dice si contestó.
static bool contesta(uint8_t direccion) {
  Wire.beginTransmission(direccion);
  if (direccion == 0x3C || direccion == 0x3D) {
    Wire.write(0x00);  // orden para la pantalla...
    Wire.write(0xE3);  // ..."no hacer nada"
  }
  return Wire.endTransmission() == 0;
}

uint32_t elegirVelocidadI2C() {
  // Sin 400 kHz: a esa velocidad llegaban mensajes alterados sin que la pantalla avisara del
  // error (una vez la apagaron), así que contar fallas no basta para saber si sirve.
  const uint32_t velocidades[] = {100000, 50000};
  const int intentos = 60;

  // Primero, a la velocidad más lenta, qué piezas están conectadas
  uint8_t piezas[2];
  int cuantas = 0;
  Wire.setClock(50000);
  for (uint8_t d : {0x3C, 0x53}) {
    for (int i = 0; i < 5; i++) {
      if (contesta(d)) {
        piezas[cuantas++] = d;
        break;
      }
    }
  }

  int menosFallas = 1 << 30;
  for (uint32_t v : velocidades) {
    Wire.setClock(v);
    int fallas = 0;
    for (int p = 0; p < cuantas; p++) {
      for (int i = 0; i < intentos; i++) {
        if (!contesta(piezas[p])) fallas++;
      }
    }
    Serial.printf("I2C a %lu kHz: %d fallas\n", (unsigned long)(v / 1000), fallas);
    if (fallas < menosFallas) {  // con empate se queda la más rápida (va primero)
      menosFallas = fallas;
      velocidadI2C = v;
    }
  }
  Wire.setClock(velocidadI2C);
  Serial.printf("I2C: se usa %lu kHz\n", (unsigned long)(velocidadI2C / 1000));
  return velocidadI2C;
}
