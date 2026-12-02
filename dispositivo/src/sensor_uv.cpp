#include "sensor_uv.h"

#include <Wire.h>

// Hoja técnica del LTR390: con ganancia 18x y resolución de 20 bits,
// 2300 cuentas = 1 punto de índice UV (sin ventana). Se ajustará con la calibración.
static const float kCuentasPorUvi = 2300.0f;

bool SensorUV::iniciar() {
  hay_ = ltr_.begin(&Wire);
  if (hay_) {
    ltr_.setMode(LTR390_MODE_UVS);
    ltr_.setGain(LTR390_GAIN_18);
    ltr_.setResolution(LTR390_RESOLUTION_20BIT);
  }
  return hay_;
}

float SensorUV::leer() {
  if (simulado_ || !hay_) return uvi_;
  if (ltr_.newDataAvailable()) {
    uint32_t cuentas = ltr_.readUVS();
    // El sensor da 20 bits (hasta 1 048 575). Más que eso es una lectura que falló por el I2C
    // (llega 0xFFFFFFFF = UV de 1 867 377): se ignora y se queda el valor anterior.
    if (cuentas <= 0xFFFFF) {
      cuentas_ = cuentas;
      uvi_ = cuentas_ / kCuentasPorUvi;
    }
  }
  return uvi_;
}
