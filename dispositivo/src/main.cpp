// Solaris Shield - programa del dispositivo ("la placa es el cerebro").
//
// Mide el UV, cuenta la dosis de sol con el perfil guardado, muestra todo en la pantalla
// y avisa con el buzzer cuando toca reaplicar bloqueador. Lo acordado está en
// PLAN_CODIGO_DISPOSITIVO.md; las conexiones, en DIAGRAMA_CONEXIONES.md.
//
// Con la app se comunica por Bluetooth (ver lib/Protocolo y bluetooth.h).
//
// Dormir desde la app (2026-12-02): apaga la pantalla y el buzzer y pausa la cuenta, pero deja el
// Bluetooth prendido para que la app la despierte. La placa ya no se duerme sola sin sol.
//
// Botón (2026-12-04, ya no hay interruptor: la batería va directo a la XIAO):
//   - presionar y soltar: "Ya me reapliqué" (si está dormida desde la app, la despierta);
//   - mantenerlo presionado 3 s: se APAGA (sueño profundo, casi no gasta batería);
//   - presionarlo apagada: se PRENDE y sigue con la cuenta.
//
// Órdenes por el Monitor Serie (115200 baudios), para probar sin la app:
//   r          "Ya me reapliqué"
//   s          Silenciar la alarma
//   d / w      Dormir / despertar (lo mismo que los botones de la app)
//   o          Apagar (lo mismo que mantener el botón 3 s)
//   uv 7.5     Fijar un índice UV a mano (sirve sin sensor)
//   p          Ver el perfil y la cuenta
//   a          Mostrar una animación ya

#ifndef PRUEBA_COMPONENTES

#include <Arduino.h>
#include <Wire.h>

#include <Avisos.h>
#include <CalculoUV.h>
#include <Protocolo.h>

#include "bluetooth.h"
#include "boton.h"
#include "buzzer.h"
#include "config.h"
#include "dormir.h"
#include "i2c.h"
#include "memoria.h"
#include "pantalla.h"
#include "pines.h"
#include "sensor_uv.h"

static CalculoUV calculo;
static Alarma alarma;
static SensorUV sensor;
static Pantalla pantalla;
static Buzzer buzzer;
static Boton boton;

static float uvi = 0;               // UV que se usa para la cuenta (sensor combinado con el clima)
static UvCombinado combinado{0, 100, 0, false};
static float uvSensor = 0;          // último UV del sensor

// UV del clima de tu zona que manda la app (2026-10-29). -1 = no hay.
static float uvClima = -1;
static uint32_t uvClimaRecibidoMs = 0;
static int uvClimaEdadMin = 0;      // minutos que ya tenía el dato al llegar

bool climaVigente(uint32_t ahora) {
  if (uvClima < 0) return false;
  float edadMin = uvClimaEdadMin + (ahora - uvClimaRecibidoMs) / 60000.0f;
  return edadMin < kVigenciaClimaMin;
}
static uint32_t ultimaLecturaMs = 0;
static uint32_t mensajeHastaMs = 0;  // mientras se muestra un mensaje corto
static bool dormido = false;         // dormido desde la app (pantalla y avisos apagados)
static bool parpadeo = false;

// Animación de vez en cuando (ver config.h)
static bool animando = false;
static uint8_t tipoAnimacion = 0;
static uint32_t inicioAnimacionMs = 0;
static uint32_t ultimoCuadroMs = 0;
static uint32_t proximaAnimacionMs = 0;

// ---------- Acciones (las mismas que llegarán desde la app) ----------

// `desdeLaApp`: si vino de la app no hace falta avisarle.
void reaplicado(bool desdeLaApp = false) {
  calculo.reiniciar();
  alarma.apagar();
  buzzer.tocar(kMelodiaListo, kLargoListo);
  pantalla.mensaje("Listo", "Cuenta desde cero");
  mensajeHastaMs = millis() + DURACION_MENSAJE_MS;
  Serial.println("Ya me reapliqué: la cuenta empieza desde cero.");
  if (!desdeLaApp) bluetooth::avisarOrden(protocolo::kOrdenReaplicado);
}

void publicarConfiguracion() {
  char texto[128];
  protocolo::escribirConfiguracion(calculo.perfil, texto, sizeof(texto));
  bluetooth::publicarConfiguracion(texto);
}

// Llega la configuración desde la app. Si es otra persona (otro perfil), la cuenta empieza de cero.
void recibirConfiguracion(const char *texto) {
  float uv;
  int edad;
  if (protocolo::leerUvClima(texto, uv, edad)) {
    uvClima = uv;
    uvClimaEdadMin = edad;
    uvClimaRecibidoMs = millis();
    Serial.printf("UV del clima: %.1f (dato de hace %d min)\n", uv, edad);
  }
  PerfilUV nuevo;
  if (!protocolo::leerConfiguracion(texto, calculo.perfil, nuevo)) {
    Serial.printf("Configuracion no valida: %s\n", texto);
    return;
  }
  bool otraPersona = strcmp(nuevo.id, calculo.perfil.id) != 0;
  calculo.perfil = nuevo;
  guardarPerfil(nuevo);
  publicarConfiguracion();
  if (otraPersona) {
    calculo.reiniciar();
    alarma.apagar();
    buzzer.detener();
    char nombre[22];
    textoSinAcentos(nuevo.nombre, nombre, 15);
    pantalla.mensaje("Perfil", nombre);
    mensajeHastaMs = millis() + DURACION_MENSAJE_MS;
  }
  Serial.printf("Configuracion recibida%s: %s\n", otraPersona ? " (otro perfil, cuenta desde cero)" : "", texto);
}

void publicarEstado(bool haySol) {
  bool hayClima = climaVigente(millis());
  protocolo::Estado e{uvi, calculo.avance(), calculo.restanteMin(uvi),
                      calculo.tocaReaplicar && !dormido, alarma.silenciada(), haySol, -1, uvSensor,
                      hayClima ? uvClima : -1.0f, combinado.pesoSensor, combinado.pesoClima,
                      combinado.sombra, dormido};
  char texto[128];
  protocolo::escribirEstado(e, texto, sizeof(texto));
  bluetooth::publicarEstado(texto);
}

void silenciar() {
  alarma.silenciar();
  buzzer.detener();
  Serial.println("Alarma silenciada (la alerta sigue en la pantalla).");
}

void programarAnimacion(uint32_t ahora);

// Desde la app: apaga la pantalla y el buzzer y pausa la cuenta; el Bluetooth sigue prendido.
void dormir() {
  if (dormido) return;
  dormido = true;
  animando = false;
  buzzer.detener();
  buzzer.tocar(kMelodiaDormir, kLargoDormir);
  pantalla.apagar();
  Serial.println("Dormido: pantalla y avisos apagados, cuenta en pausa (despierta desde la app).");
}

void despertar() {
  if (!dormido) return;
  dormido = false;
  ultimaLecturaMs = millis();  // el tiempo dormido no cuenta
  buzzer.tocar(kMelodiaInicio, kLargoInicio);
  pantalla.mensaje("Hola", "Ya desperte");  // al dibujar, la pantalla se vuelve a prender
  mensajeHastaMs = millis() + DURACION_MENSAJE_MS;
  programarAnimacion(millis());
  Serial.println("Desperte: sigo con la cuenta.");
}

// Botón mantenido 3 s: apagar. Guarda la cuenta y entra en sueño profundo (pantalla, sensor,
// buzzer y Bluetooth apagados). Al presionar el botón, el programa empieza otra vez en setup()
// y recupera la cuenta.
[[noreturn]] void apagar() {
  buzzer.detener();
  buzzer.tocar(kMelodiaDormir, kLargoDormir);
  pantalla.mensaje("Apagando", "Boton para prender");
  Serial.println("Apagando: presiona el boton para prender.");
  uint32_t fin = millis() + 1500;
  while (millis() < fin) {
    buzzer.actualizar(millis());
    delay(5);
  }
  buzzer.detener();
  pantalla.apagar();
  sensor.apagar();
  guardarCuentaAlDormir(calculo);
  dormirHastaElBoton(PIN_BOTON);  // espera a que se suelte el botón y se duerme
}

// Botón: un toque = "Ya me reapliqué" (o despertar si está dormido); 3 s = apagar.
static uint32_t botonDesdeMs = 0;
static bool botonContando = false;

void revisarBoton(uint32_t ahora) {
  if (boton.presionado(ahora)) {
    botonDesdeMs = ahora;
    botonContando = true;
  }
  if (!botonContando) return;
  if (!boton.estaAbajo()) {  // lo soltó antes de 3 s: toque normal
    botonContando = false;
    if (dormido) {
      despertar();
    } else {
      reaplicado();
    }
  } else if (ahora - botonDesdeMs >= 3000) {
    botonContando = false;
    apagar();
  }
}

// ---------- Monitor Serie ----------

void mostrarEstado() {
  Serial.printf("Perfil: %s | tipo %u | FPS %u | resistencia %u min | sudor/agua %s | lugar %s\n",
                calculo.perfil.nombre, calculo.perfil.fototipo, calculo.perfil.fps,
                calculo.perfil.resistenciaAguaMin, calculo.perfil.sudorOAgua ? "si" : "no",
                nombreLugar(calculo.perfil.lugar));
  Serial.printf("Limite %.0f J/m2 | tope %.0f min | dosis %.1f | expuesto %.1f min | toca reaplicar: %s\n",
                calculo.limiteDosis(), calculo.topeTiempoMin(), calculo.dosis,
                calculo.tiempoExpuestoS / 60.0f, calculo.tocaReaplicar ? "si" : "no");
  Serial.printf("Pantalla: %lu pedazos reenviados, %lu perdidos (con buenos cables, casi 0) | I2C a %lu kHz\n",
                (unsigned long)pantalla.fallas(), (unsigned long)pantalla.perdidas(),
                (unsigned long)(velocidadI2C / 1000));
}

void leerOrdenSerie() {
  if (!Serial.available()) return;
  String linea = Serial.readStringUntil('\n');
  linea.trim();
  if (linea == "r") {
    reaplicado();
  } else if (linea == "s") {
    silenciar();
  } else if (linea == "d") {
    dormir();
  } else if (linea == "w") {
    despertar();
  } else if (linea == "o") {
    apagar();
  } else if (linea == "p") {
    mostrarEstado();
  } else if (linea == "a") {
    proximaAnimacionMs = millis();  // la siguiente animación sale ya
    Serial.println("Animacion");
  } else if (linea.startsWith("uv ")) {
    sensor.fijarSimulado(linea.substring(3).toFloat());
    Serial.printf("UV fijado a mano: %.1f\n", linea.substring(3).toFloat());
  } else if (linea.length() > 0) {
    Serial.println("Ordenes: r (reaplique), s (silenciar), d/w (dormir/despertar), o (apagar), p (perfil), a (animacion), uv 7.5");
  }
}

// ---------- Animaciones ----------

void programarAnimacion(uint32_t ahora) {
  proximaAnimacionMs = ahora + random(ANIMACION_CADA_MIN_MS, ANIMACION_CADA_MAX_MS + 1);
}

// Empieza una animación al azar cuando toca y dibuja sus cuadros. No tapa la alerta ni los mensajes:
// si aparece uno, la animación se corta y se programa otra.
void actualizarAnimacion(uint32_t ahora) {
  if (!pantalla.hay()) return;
  bool ocupada = alarma.alertaVisible() || ahora < mensajeHastaMs;
  if (!animando) {
    if (ocupada || static_cast<int32_t>(ahora - proximaAnimacionMs) < 0) return;
    animando = true;
    tipoAnimacion = random(Pantalla::kTiposAnimacion);
    inicioAnimacionMs = ahora;
    ultimoCuadroMs = ahora - 80;
  }
  uint32_t pasado = ahora - inicioAnimacionMs;
  if (ocupada || pasado >= DURACION_ANIMACION_MS) {
    animando = false;
    programarAnimacion(ahora);
    return;
  }
  if (ahora - ultimoCuadroMs >= 80) {
    ultimoCuadroMs = ahora;
    pantalla.animacion(tipoAnimacion, pasado / 80);
  }
}

// ---------- Programa ----------

void setup() {
  Serial.begin(115200);
  liberarBotonAlDespertar(PIN_BOTON);
  boton.iniciar(PIN_BOTON);
  buzzer.iniciar(PIN_BUZZER);
  Wire.begin(PIN_SDA, PIN_SCL);
  Wire.setClock(VELOCIDAD_I2C);

  cargarPerfil(calculo.perfil);
  // Si se prendió con el botón (estaba apagada), sigue con la cuenta que guardó al apagarse
  bool venia = despertoPorBoton() && recuperarCuentaAlDespertar(calculo);
  // El botón todavía puede estar presionado: se espera a que lo suelte para no contarlo como toque
  uint32_t limite = millis() + 3000;
  while (digitalRead(PIN_BOTON) == LOW && millis() < limite) delay(10);

  pantalla.iniciar();
  // Con la pantalla ya prendida: ella mete el ruido que hace fallar unas velocidades
  elegirVelocidadI2C();
  sensor.iniciar();
  bluetooth::iniciar();
  publicarConfiguracion();

  if (venia) {
    pantalla.mensaje("Hola", "Sigo con tu cuenta");
  } else {
    pantalla.bienvenida(VERSION_PROGRAMA);
  }
  buzzer.tocar(kMelodiaInicio, kLargoInicio);
  mensajeHastaMs = millis() + DURACION_MENSAJE_MS;

  delay(500);
  Serial.printf("\nSolaris Shield %s en %s%s\n", VERSION_PROGRAMA, NOMBRE_PLACA,
                venia ? " (prendida con el boton, sigue la cuenta)" : "");
  Serial.printf("Pantalla: %s | Sensor UV: %s | aceleracion x%d\n", pantalla.hay() ? "OK" : "NO",
                sensor.hay() ? "OK" : "NO (usa 'uv 7' para probar)", ACELERACION);
  mostrarEstado();

  ultimaLecturaMs = millis();
  programarAnimacion(ultimaLecturaMs);
}

void loop() {
  uint32_t ahora = millis();
  buzzer.actualizar(ahora);
  leerOrdenSerie();

  revisarBoton(ahora);

  // Lo que llegó desde la app por Bluetooth
  bluetooth::Recibido r;
  if (bluetooth::tomarRecibido(r)) {
    if (r.hayConfiguracion) recibirConfiguracion(r.configuracion);
    if (r.reaplicado) reaplicado(true);
    if (r.silenciar) silenciar();
    if (r.dormir) dormir();
    if (r.despertar) despertar();
  }

  if (!dormido) actualizarAnimacion(ahora);

  if (ahora - ultimaLecturaMs < CADA_LECTURA_MS) return;
  float segundos = (ahora - ultimaLecturaMs) / 1000.0f;
  ultimaLecturaMs = ahora;

  // Dormido: no se mide ni se cuenta; solo se le avisa a la app que sigue dormido
  if (dormido) {
    publicarEstado(false);
    return;
  }

  // Medir, combinar con el clima y contar
  uvSensor = sensor.leer();
  combinado = combinarUV(uvSensor, sensor.hay() || sensor.simulado(), uvClima, climaVigente(ahora));
  uvi = combinado.uv;
  bool haySol = calculo.uvEfectivo(uvi) >= CalculoUV::kUvMinimo;
  if (calculo.actualizar(uvi, segundos * ACELERACION)) {
    alarma.activar(ahora);
    Serial.println("¡Hora de reaplicar bloqueador!");
  }

  // Buzzer: 5 s sí y 3 s no, hasta "Ya me reapliqué"
  bool debeSonar = alarma.debeSonar(ahora);
  if (debeSonar && !buzzer.repitiendo()) buzzer.tocar(kMelodiaReaplicar, kLargoReaplicar, true);
  if (!debeSonar && buzzer.repitiendo()) buzzer.detener();

  // Pantalla (mientras hay una animación, ella dibuja)
  if (ahora >= mensajeHastaMs && !animando) {
    if (alarma.alertaVisible()) {
      parpadeo = !parpadeo;
      pantalla.alerta(parpadeo, alarma.silenciada());
    } else {
      DatosPantalla d{calculo.perfil.nombre, calculo.perfil.fps, uvi,
                      calculo.restanteMin(uvi), calculo.avance(), haySol, bluetooth::conectado(),
                      sensor.hay() || sensor.simulado()};
      pantalla.normal(d);
    }
  }

  publicarEstado(haySol);

  Serial.printf("UV %.1f (%s) | sensor %.1f %u%% + clima %.1f %u%%%s | efectivo %.1f | avance %3.0f%% | faltan %.0f min%s\n",
                uvi, nivelUV(uvi), uvSensor, combinado.pesoSensor,
                climaVigente(ahora) ? uvClima : -1.0f, combinado.pesoClima,
                combinado.sombra ? " (sombra)" : "", calculo.uvEfectivo(uvi), calculo.avance() * 100,
                calculo.restanteMin(uvi), alarma.alertaVisible() ? " | HORA DE REAPLICAR" : "");
}

#endif  // !PRUEBA_COMPONENTES
