// Velocidad del I2C (sensor y pantalla) elegida al encender.
#pragma once

#include <stdint.h>

// Velocidad que se está usando (empieza en VELOCIDAD_I2C de config.h).
extern uint32_t velocidadI2C;

// Prueba 100 y 50 kHz con la pantalla y el sensor y se queda con la que tenga menos fallas.
// Con cables largos o un armado distinto cambia cuál funciona mejor (2026-10-30: con los mismos
// módulos, un día fallaba más a 100 kHz y otro día a 400 kHz), así la placa se adapta sola.
uint32_t elegirVelocidadI2C();
