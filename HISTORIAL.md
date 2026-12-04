# Historial de cambios — Solaris Shield (antes Sensor UV)

Registro de todo lo que se ha hecho en el proyecto: investigación, aplicación, dispositivo físico y organización.
Está ordenado **por secciones**; dentro de cada sección, los cambios van **del más antiguo al más nuevo**, y cada uno indica su **fecha**.

## Contenido
1. [Investigación](#1-investigación)
2. [Entorno de desarrollo](#2-entorno-de-desarrollo)
3. [App](#3-app)
4. [Publicación y documentación](#4-publicación-y-documentación)
5. [Dispositivo físico](#5-dispositivo-físico)
6. [Mejoras a futuro](#6-mejoras-a-futuro)
7. [Jira (cronograma)](#7-jira-cronograma)

---

## 1. Investigación

### Comparación de componentes del dispositivo — 2026-10-04
- Se compararon placas, sensores UV, pantallas, buzzers y baterías (tablas completas en la sección [5. Dispositivo físico](#5-dispositivo-físico)).
- Sensor UV: el LTR390 (digital, I2C) es más estable y preciso que el GUVA-S12SD (analógico), que se descartó.
- Buzzer: un módulo pasivo con transistor suena fuerte; los módulos KY-006 (sin transistor) suenan bajo.
- Carcasa: el PLA bloquea los rayos UV, así que el sensor necesita una ventana abierta o de teflón (PTFE); el PLA se deforma con calor (55–60 °C).

### Tipo de piel (escala de Fitzpatrick) — 2026-10-05
- La escala de Fitzpatrick (tipos I a VI) es la forma estándar de clasificar el tipo de piel.
- Un estudio encontró que lo que mejor predice el tipo de piel son dos preguntas hechas por separado: qué tan fácil te quemas y qué tan fácil te bronceas. El color de ojos, cabello y pecas sirven como apoyo.
- Limitaciones: la gente puede no recordar bien cómo reacciona su piel, y la escala es menos precisa en pieles oscuras. Por eso el resultado es una estimación.

### Reflejo del suelo y efecto de las nubes — 2026-10-05
- Según la Guía del Índice UV de la OMS: la nieve fresca refleja hasta 80 % de los rayos UV, la espuma del mar 25 %, la arena seca 15 %, y el pasto, la tierra y el agua menos de 10 %.
- Hasta 80 % de los rayos UV atraviesa las nubes delgadas: uno se puede quemar aunque esté nublado.

### Servicio de clima — 2026-10-05
- Open-Meteo da gratis y sin cuenta la temperatura, la sensación térmica, la nubosidad, el índice UV actual y el UV máximo del día.

### Límites de la app web en segundo plano — 2026-10-05
- Android y Chrome congelan las apps web cuando están en segundo plano o con la pantalla apagada: no pueden usar la ubicación ni actualizarse. Solo la app nativa de Android puede hacerlo.

### Carga de batería de cada placa — 2026-10-05
- XIAO ESP32C3: carga a 380 mA (batería mínima recomendada: 400 mAh).
- XIAO ESP32C6: oficialmente 100 mA, pero usuarios midieron 330–380 mA; su placa no protege la batería contra descarga excesiva, así que la batería debe traer protección.
- XIAO ESP32S3: carga a 50 mA (muy lento) y gasta más; se descartó.
- Todas las baterías LiPo de UNIT Electronics traen circuito de protección y conector JST PH de 2 mm.

---

## 2. Entorno de desarrollo

### Configuración inicial — 2026-10-04
- Se verificó la licencia y los paquetes del SDK de Android.
- Se configuraron `ANDROID_HOME`, `ANDROID_SDK_ROOT` y `JAVA_HOME`, y se agregaron al PATH las herramientas de Android, Java y Flutter.

### Guía de Arduino IDE 2 — 2026-10-11
- Nuevo documento `GUIA_ARDUINO_IDE.md`: instalar Arduino IDE 2, agregar las placas ESP32 de Espressif, elegir **XIAO_ESP32C3** (con "USB CDC On Boot" activado), instalar las librerías **Adafruit LTR390** y **Adafruit SSD1306** (con sus dependencias) y comprobar que compila sin la placa. Incluye cómo cargar el programa cuando llegue la XIAO y qué hacer si no aparece el puerto (modo BOOT).
- Primer programa de prueba: `dispositivo/prueba_xiao/prueba_xiao.ino` (escribe un mensaje cada segundo en el Monitor Serie).

### Cambio a VS Code con PlatformIO — 2026-10-13
- Se decidió programar la placa en **VS Code con la extensión PlatformIO** en lugar de Arduino IDE 2: el usuario ya usa VS Code, las librerías se instalan solas y Claude puede compilar y cargar el programa desde la terminal.
- El programa de la placa queda en el **mismo repositorio que la app**, en su propia carpeta `dispositivo/` (no puede ir en los mismos archivos: la app es Dart y la placa es C++):
  - `dispositivo/platformio.ini`: dos placas, **XIAO ESP32C3** (`xiao_esp32c3`) y **ESP32-C6 DevKit** prestada (`esp32c6`), con la plataforma comunitaria **pioarduino** (Arduino 3.x, necesaria para la C6) y las librerías Adafruit LTR390, SSD1306 y GFX.
  - `dispositivo/src/main.cpp`: el programa de prueba (antes `dispositivo/prueba_xiao/prueba_xiao.ino`).
- Nueva guía `GUIA_VSCODE_PLATFORMIO.md`; `GUIA_ARDUINO_IDE.md` queda como alternativa.

### PlatformIO instalado y primera compilación — 2026-10-13
- El usuario instaló la extensión **PlatformIO IDE** en VS Code.
- Claude compiló el programa de prueba desde la terminal: **compila sin errores para la XIAO ESP32C3 y para la ESP32-C6** (en la XIAO usa 4.3 % de la RAM y 23.6 % de la memoria del programa).
- Problema resuelto: la primera instalación de las herramientas de Espressif falló porque se ejecutó desde Git Bash ("MSys/Mingw is not supported") y el compilador quedó vacío; se borró y se reinstaló desde PowerShell.

---

## 3. App

### Versión inicial — 2026-10-04
- App Flutter con el cálculo de cuándo reaplicar bloqueador según índice UV, tipo de piel, FPS, sudor o agua y resistencia al agua.
- Pantalla de inicio con índice UV, minutos restantes, botón "Ya me puse bloqueador" y alerta de reaplicar.
- Pantalla "Mi perfil" con los datos del usuario.
- El índice UV se simula con un control deslizante mientras no está conectado el sensor por Bluetooth.

### Versión web responsiva e instalable — 2026-10-04
- Diseño adaptable:
  - Celular: barra de navegación inferior.
  - Tablet y computadora: menú lateral, y las pantallas de Inicio y Mi perfil en dos columnas.
- Instalación en celular y computadora ("Agregar a inicio"):
  - Botón "Instalar app" que abre el aviso de instalación del navegador (Android, Chrome y Edge).
  - En iPhone, o navegadores sin ese aviso, el botón muestra los pasos para agregarla a inicio.
- Funciona sin internet una vez abierta (service worker).
- Icono nuevo (sol blanco sobre fondo naranja), nombre "Sensor UV" y colores de la app.
- Pantalla de carga naranja mientras la app arranca.

### Aviso médico — 2026-10-04
- Al abrir la app aparece un aviso que se debe aceptar:
  - Los resultados son estimaciones estadísticas basadas en datos e investigación existente y pueden variar entre personas.
  - La app no sustituye una consulta médica; se recomienda acudir con un médico o dermatólogo para confirmar el tipo de piel y la información.
- Al principio solo aparecía la primera vez; el mismo día se cambió para que aparezca **cada vez que se abre la app**.
- Botón "Aviso médico" en la pantalla de inicio para volver a leerlo.
- Nota fija en "Mi perfil", junto al tipo de piel: elegirlo es una estimación y un dermatólogo puede confirmarlo.

### Nuevo logo e identidad de colores — 2026-10-05
- Nuevo logo: escudo blanco con un sol dorado sobre fondo azul marino (diseñado por Rodrigo en Nano Banana).
  - Original guardado en `diseno/logo-original.png`; versión limpia (sin marca de agua) en `diseno/logo-1024.png`.
- Iconos actualizados con el nuevo logo: icono de la app, icono para Android (adaptable), icono para iPhone, ícono de la pestaña del navegador y pantalla de carga.
- El logo aparece dentro de la app: en el menú lateral (computadora) y junto al título (celular).
- Nueva paleta de colores tomada del logo, aplicada en toda la app:
  - Azul marino `#122746`: botones principales, barra del celular y pantalla de carga.
  - Dorado `#C9A05A` y dorado claro `#F3E6CC`: menú, botón de instalar y cuadros informativos.
  - La escala de colores del índice UV (verde, amarillo, naranja, rojo y morado) se mantiene, porque es el estándar internacional.
- Pantalla de alerta "Hora de reaplicar" rediseñada: fondo azul marino con el sol y el botón en dorado.
- En celular, el título "Sensor UV" se ajustó para que quepa en una línea junto al logo.

### Ajuste del menú lateral — 2026-10-05
- En computadora, el logo y el botón "Instalar app" quedan alineados a la izquierda con los íconos del menú (antes el logo quedaba centrado).

### Ayuda para encontrar el FPS — 2026-10-05
- Primero se agregó un cuadro fijo "¿Dónde veo el FPS?" y un texto de ayuda en "Resistencia al agua".
- El mismo día se reemplazó por una **burbuja "?"** junto a "FPS de tu bloqueador" y junto a "Resistencia al agua que dice el envase".
- Al tocarla se abre una ilustración de un bloqueador genérico (sin marca) con flechas que señalan dónde está el FPS («FPS 50+») y la resistencia al agua, más una explicación corta: si el número no está entre las opciones, conviene elegir el más cercano hacia abajo.

### Perfiles personalizables — 2026-10-05
- En "Mi perfil" hay un selector de perfiles: cada perfil tiene su propio nombre y guarda su tipo de piel, FPS y resistencia al agua.
- Botones para crear un perfil nuevo, cambiarle el nombre y borrarlo (con confirmación). Siempre queda al menos uno.
- El nombre no puede estar vacío, tiene máximo 30 caracteres y no se puede repetir.
- Los perfiles se guardan en el dispositivo y se recuerdan al volver a abrir la app.
- Al cambiar de perfil se reinicia la cuenta de sol, porque es otra persona.
- La pantalla de inicio muestra el nombre del perfil activo junto a sus datos.

### Test de tipo de piel — 2026-10-05
- Nuevo botón "¿No sabes cuál es? Haz el test" en "Mi perfil", debajo de la nota del tipo de piel.
- Test de 6 preguntas de opción múltiple basado en la escala de Fitzpatrick:
  1. ¿Qué le pasa a tu piel al sol? (quemadura) — principal, con opción «No sé».
  2. ¿Cómo cambia el color de tu piel? (bronceado) — principal, con opción «No sé».
  3. Color de la piel donde casi no da el sol (con círculos de color) — apoyo.
  4. Pecas — apoyo.
  5. Color de cabello natural — apoyo.
  6. Color de ojos — apoyo.
- Cálculo: las preguntas 1 y 2 deciden el tipo; las preguntas 3 a 6 solo ajustan el resultado si se contesta «No sé» o si 1 y 2 no coinciden. Si queda entre dos tipos, se elige el más claro para que el aviso llegue antes.
- El resultado muestra el tipo, qué tan exacto es según las respuestas, y el recordatorio de confirmarlo con un dermatólogo; el botón "Usar este tipo" lo guarda en el perfil activo.
- No deja ver el resultado si falta contestar alguna pregunta.
- Aviso de privacidad al final de la encuesta: las respuestas son privadas, no se comparten con nadie y se usan solo para calcular el tipo de piel en el dispositivo; si se elige «Usar este tipo», solo se guarda el resultado en el perfil, también en el dispositivo.
- Se agregaron pruebas automáticas del cálculo (6 casos).

### Lugar, clima y ubicación — 2026-10-05
- Nueva tarjeta "¿Dónde estás?" en la pantalla de inicio.
- **Lugar:** Ciudad, Parque o bosque, Alberca o lago, Playa o Nieve. El cálculo se ajusta por el reflejo del suelo:
  - Ciudad y parque: sin cambio · Alberca o lago: +10 % · Playa (arena y espuma del mar): +25 % · Nieve: +80 %.
- **Clima de tu zona (con permiso de ubicación):** temperatura, sensación térmica, estado del cielo, índice UV actual y UV máximo del día, consultados en Open-Meteo.
  - La ubicación se redondea a ~1 km antes de enviarla y no se guarda; la app lo explica en la misma tarjeta.
  - Opción "Usar el índice UV de tu zona" en lugar del simulador; se actualiza cada 15 minutos.
- **Cielo manual (cuando se usa el simulador):** Despejado, Algo nublado, Nublado o Lluvia; se sugiere solo según el clima de tu zona. Es conservador y la app advierte que las nubes no bloquean tanto. Con el UV de tu zona no hace falta, porque ya incluye las nubes.
- El resumen de inicio muestra el lugar, la etiqueta de arriba indica si el UV viene del simulador o de tu zona, y en "Mi perfil" los ejemplos de aviso se calculan para el lugar elegido.
- Se agregaron 5 pruebas automáticas del ajuste por lugar y nubes.

### "UV de tu zona" más constante — 2026-10-05
- La opción "Usar el índice UV de tu zona" se recuerda: al volver a abrir la app se reactiva sola y consulta el clima.
- Al regresar a la app (después de estar en segundo plano o con la pantalla apagada), si el clima tiene más de 15 minutos se actualiza de inmediato.
- La cuenta de sol ya no se pierde cuando el teléfono congela la app: al volver se cuenta el tiempo real que pasó.
- Nueva opción "Mantener la pantalla encendida" (aparece al usar el UV de tu zona): mientras la app está abierta la pantalla no se apaga y sigue actualizando cada 15 minutos. Gasta más batería, por eso es opcional y también se recuerda.
- Nota en la app: con la app en segundo plano o la pantalla apagada, el teléfono la pausa.

### Icono de la app en celulares que ya la tenían instalada — 2026-10-06
- En un Android con la app ya instalada seguía apareciendo el icono anterior (sol naranja), aunque los iconos publicados ya eran los nuevos: Chrome tarda en actualizar el icono de las apps instaladas.
- Las direcciones de los iconos ahora llevan un número de versión (`?v=2`) para que Chrome los reconozca como nuevos, y se renovó la copia guardada sin internet (`sensor-uv-v2`) para borrar los iconos viejos.
- Si el icono no cambia en uno o dos días, la forma inmediata es quitar la app de inicio y volver a instalarla desde Chrome.

### Conectar el dispositivo por Bluetooth — 2026-10-13
- Nueva tarjeta **"Tu dispositivo"** en la pantalla de inicio con el botón **"Conectar dispositivo"** (Web Bluetooth: Chrome en Android y computadora, Bluefy en iPhone; en otros navegadores explica cuál usar).
- Con el dispositivo conectado ("la placa es el cerebro"):
  - El índice UV, los minutos que faltan y el avance **vienen de la placa**; la app ya no cuenta por su cuenta.
  - La etiqueta de arriba dice **"Dispositivo"**; el simulador y el cielo manual se desactivan (el sensor mide el UV real con todo y nubes) y se oculta "Usar el índice UV de tu zona" (el clima se sigue mostrando).
  - El **perfil, el lugar y si hay sudor o agua se envían solos** a la placa en cuanto cambian; al cambiar de perfil, la placa empieza la cuenta de cero.
  - **"Ya me puse bloqueador"** en la app reinicia también la placa; el **botón de la placa** quita la alerta de la app.
  - Botones **"Silenciar"** (también en la pantalla de alerta: "Silenciar el dispositivo") y **"Dormir dispositivo"** (con aviso de que se despierta solo con su botón), y **"Desconectar"**.
  - Si se pierde la conexión, la app intenta **reconectar** cada 5 segundos durante 1 minuto y vuelve a enviar el perfil.
- Nuevos archivos: `lib/protocolo.dart` (mismo formato que la placa), `lib/dispositivo.dart` (+ `_stub`, `_web`), `lib/tarjeta_dispositivo.dart`; funciones `sensorUvBle*` en `web/index.html`.
- 10 pruebas nuevas (`test/protocolo_test.dart` y `test/dispositivo_test.dart`): **22 pruebas en total, todas pasan**. Se probó en el navegador con un dispositivo simulado: conectar, enviar perfil y lugar, alerta, silenciar, reaplicar, reconectar y desconectar.

### Alerta de reaplicar en todas las pestañas — 2026-10-23
- La pantalla "Hora de reaplicar" ahora tapa toda la app, estés en **Inicio** o en **Mi perfil** (antes solo salía en Inicio). Al tocar "Ya me puse bloqueador" regresas a la pestaña donde estabas. Está en `lib/main.dart`; `AlertaReaplicar` sigue en `lib/pantalla_inicio.dart`.

### Nuevo nombre: Solaris Shield — 2026-10-29
- A pedido del usuario, la app y el dispositivo se llaman ahora **Solaris Shield** (antes "Sensor UV").
- Se cambió en todo lo que ve la persona:
  - **App:** título de arriba, nombre de la pestaña del navegador, aviso médico y tarjeta "Tu dispositivo" ("Conecta tu dispositivo Solaris Shield", "elige Solaris Shield en la lista").
  - **App instalable:** nombre en el manifiesto y en la pantalla de carga (en celulares donde ya está instalada, Chrome puede tardar hasta un día en mostrar el nombre nuevo, igual que pasó con el icono).
  - **Dispositivo:** nombre por Bluetooth ("Solaris Shield") y pantalla de bienvenida de la OLED ("Solaris" / "Shield" en dos renglones, porque con letra grande no cabe en uno).
  - **Versiones nativas:** nombre visible en Android, iPhone, Windows y Linux.
  - Documentos: README, estado del proyecto, plan del código, guía de prueba de componentes y pendientes de Android.
- **No se cambió** (para no romper nada): la dirección de la página (`rodrigohuertaram.github.io/sensor_uv/`), el repositorio, el nombre interno del paquete (`sensor_uv`), el prefijo de los datos guardados (los perfiles se conservan), los UUID del Bluetooth y las entradas anteriores del historial.
- Hay que volver a cargar el programa a la placa para que aparezca con el nombre nuevo.
- Para que el nombre completo quepa en celular, la etiqueta de arriba (Simulación / UV de tu zona / Dispositivo) ahora se ve **solo como icono** en celular (al tocarlo muestra el texto); en computadora sigue con texto.

### Clima de tu zona combinado con el sensor — 2026-10-29
- A pedido del usuario, con el dispositivo conectado el índice UV ya no sale solo del sensor: **se combina con el UV del clima de tu zona** (Open-Meteo), que toma en cuenta la atmósfera del lugar (nubes, ozono y altura).
- La app manda a la placa el UV del clima (cada 15 minutos mientras está conectada) y la placa hace la cuenta, como siempre ("la placa es el cerebro"):
  - **Porcentaje de credibilidad:** normalmente **70 % sensor y 30 % clima**.
  - **Mínimo en sombra:** si el sensor marca mucho menos que el clima (estás en sombra), el UV no baja de la **mitad del UV del clima**, porque en sombra sigue llegando UV rebotado del cielo y del suelo. Si el sensor casi no detecta UV (adentro, de noche o tapado), no se cuenta sol.
  - Si el sensor marca **más** que el clima (reflejo del agua o la arena, altura) se usa el sensor; si el dato del clima tiene **más de 1 hora**, solo el sensor.
- En la tarjeta **"Tu dispositivo"** se ve el índice UV que se usa, el del sensor y el del clima con su porcentaje, y una explicación ("Se combinan…", "Posible sombra…", "Solo el sensor…"). Botón **"Usar también el clima de tu zona"** si todavía no se dio la ubicación. Los porcentajes solo están en la app, no en la pantalla del dispositivo.
- Placas con el programa anterior siguen funcionando (la app las entiende como "solo sensor").
- 4 pruebas nuevas en la app (26 en total, todas pasan) y 6 en la placa (combinación y formato del mensaje). Probado en el navegador con un dispositivo simulado y la ubicación de prueba del centro de Puebla.
- **Hay que volver a cargar el programa a la XIAO** para que combine con el clima.

### Test de tipo de piel: una pregunta por pantalla — 2026-10-30
- A pedido del usuario, el test ya no muestra las 6 preguntas en una lista: **cada pregunta ocupa toda la pantalla**.
- Arriba hay una **barra de avance** con "**Pregunta 2 de 6**" (y cuántas van contestadas) que se va llenando conforme avanzas.
- Al elegir una respuesta **pasa sola a la siguiente** pregunta; con **"Anterior"** se puede regresar y la respuesta sigue marcada. También hay botón "Siguiente".
- Las opciones son más grandes y fáciles de tocar en celular. En la última pregunta están el aviso de privacidad y el botón **"Ver mi resultado"**; el cálculo y el resultado no cambiaron.
- Nueva prueba automática de la pantalla (`test/test_piel_pantalla_test.dart`): **27 pruebas, todas pasan**. Revisado en el navegador en computadora y celular.

### Pantalla de bienvenida y test de piel con tu nombre — 2026-10-30
- La primera vez que se abre la app, después del aviso médico, una pantalla de bienvenida pregunta si quieres llenar tu información del tipo de piel ahora o después. Solo sale una vez; el test sigue en "Mi perfil" (`lib/bienvenida.dart`, con su prueba `test/bienvenida_test.dart`).
- El test de tipo de piel pregunta primero tu nombre (pregunta 0) y lo usa para el perfil (`lib/test_piel.dart`).
- Hecho el 2026-10-30; el usuario confirmó que funciona y se subió el 2026-11-30 (29 pruebas, todas pasan).

### App de Android (APK), primera versión — 2026-11-30
- A pedido del usuario, la app de Android es **la misma app que la web** (mismo código de Flutter), con versiones nativas de lo que en la web hace el navegador:
  - **Guardar perfiles y preferencias** en el teléfono con `shared_preferences` (`lib/almacen_nativo.dart`; se cargan al abrir la app en `main.dart`).
  - **Ubicación** para el clima de tu zona con `geolocator` (`lib/ubicacion_nativo.dart`), con permiso de ubicación aproximada.
  - **Mantener la pantalla encendida** con `wakelock_plus` (`lib/pantalla_nativo.dart`).
  - **Bluetooth con el dispositivo** con `flutter_blue_plus` (`lib/dispositivo_nativo.dart`): mismos canales, mismo formato y misma reconexión (cada 5 s durante 1 minuto) que la web. En lugar de la lista del navegador, busca y se conecta al Solaris Shield más cercano ("Buscando tu Solaris Shield cerca…").
  - Permisos de Android (internet, ubicación aproximada, Bluetooth), icono con el logo (normal y adaptable), pantalla de carga azul marino con el logo e identificador `io.github.rodrigohuertaram.solarisshield`.
- Se quitaron del proyecto las carpetas `windows`, `linux` y `macos` (no se usaban): así los paquetes nativos se instalan sin activar el "Modo de programador" de Windows. Se pueden volver a crear con `flutter create --platforms=windows,linux,macos .`.
- El APK se **compila solo en GitHub Actions** (`.github/workflows/compilar-apk.yml`) con cada cambio de la app y queda para descargar en la página de **Releases** del repositorio (etiqueta `android`). En la computadora no se compiló porque a Android Studio le falta el NDK.
  - Primera compilación exitosa el 2026-11-30 (APK de 55 MB): https://github.com/rodrigohuertaram/sensor_uv/releases/download/android/SolarisShield.apk
  - Hubo que compilar todos los paquetes con Android 36 (`android/build.gradle.kts`): `flutter_blue_plus` 1.34 traía fijada la 33 y sus dependencias piden 34 o más nueva. Si la compilación falla, el motivo sale como aviso en la página de GitHub Actions (se ve sin iniciar sesión).
- Firma: `android/app/build.gradle.kts` usa la llave de Solaris Shield si existe (archivo `android/key.properties` o "secrets" de GitHub); por ahora no hay llave y se firma con una de prueba, así que **para actualizar hay que desinstalar antes**.
- La app web sigue igual (compila y abre sin errores; 29 pruebas pasan). **Falta probar el APK en un celular** y con la placa. Lo pendiente está en `PENDIENTES_ANDROID.md` (funcionar con la app cerrada o la pantalla apagada y notificaciones).

### Llave de firma del APK — 2026-11-30
- Se creó la llave para firmar el APK, a nombre del proyecto ("Solaris Shield", país MX, sin organización ni lugar), válida 27 años. Con ella, cada APK nuevo se instala encima del anterior sin perder los perfiles; también serviría para subir la app a la Play Store algún día.
- Se guarda **fuera del proyecto** (`C:/Innovacion_Frugal/firma/`, con copia en el Drive del usuario). La contraseña se generó al azar y no se escribió en el chat ni en GitHub.
- Falta que el usuario pegue los 3 "secrets" en GitHub (instrucciones en `PARA_GITHUB.txt` de esa carpeta); después, el primer APK firmado se instala desinstalando antes el de prueba.

---

## 4. Publicación y documentación

### Publicación en GitHub — 2026-10-04
- App publicada en https://rodrigohuertaram.github.io/sensor_uv/ (repositorio: https://github.com/rodrigohuertaram/sensor_uv).
- Publicación automática: cada vez que se suben cambios a GitHub, la app se compila y se publica sola.
- Ajuste del manifiesto para que la app instalada funcione bien desde la dirección de GitHub.

### Lista de pendientes para la app nativa de Android — 2026-10-05
- Nuevo documento `PENDIENTES_ANDROID.md` con todo lo que habrá que adaptar o agregar en la app nativa de Android (segundo plano, ubicación, guardado de perfiles, avisos, Bluetooth, icono y nombre). Se actualiza con cada cambio.

### Decisión: app nativa de Android como APK gratis — 2026-10-07
- La app nativa de Android se instalará con un archivo **APK gratis**, sin pasar por la Play Store (que cuesta 25 USD y requiere revisión de Google).
- Ventajas sobre la app web: funciona en segundo plano, mantiene la conexión con el dispositivo y manda notificaciones con el celular bloqueado.
- Se hará **cuando se programe el dispositivo**. La app web seguirá publicada para computadora y iPhone.

### Estado del proyecto — 2026-10-07
- Nuevo documento `ESTADO_PROYECTO.md` para retomar el proyecto sin perder contexto: objetivo, qué funciona y qué falta, estructura de archivos y funciones, decisiones (incluido lo descartado), reglas de trabajo, cómo correr y probar, problemas resueltos y pendientes en orden.

### Plan de código del dispositivo — 2026-10-07
- Nuevo documento `PLAN_CODIGO_DISPOSITIVO.md` con todo lo acordado para programar cuando lleguen los componentes: decisiones, componentes y pines propuestos, cálculo, comportamiento del dispositivo (botón sincronizado, alarma corta, dormir sin sol, silenciar y dormir desde la app), canales Bluetooth, cambios en la app web, APK de Android y orden de trabajo.

### Código QR de la app — 2026-10-29
- Código QR que abre la app (https://rodrigohuertaram.github.io/sensor_uv/) al escanearlo:
  - `diseno/qr_solaris_shield.png`: en azul marino, con el logo al centro y abajo "Solaris Shield · Escanea para abrir la app" (para presentaciones, carteles o la carcasa).
  - `diseno/qr_solaris_shield.svg`: solo el código, sin logo, para imprimirlo del tamaño que sea sin que pierda calidad.
- Tiene la máxima corrección de errores (aguanta que el logo tape el centro). Se comprobó leyéndolo con un lector de QR, también reducido a 15 % de su tamaño.
- Si algún día cambia la dirección de la página, hay que hacer un QR nuevo.

---

## 5. Dispositivo físico

### Selección de componentes (propuesta) — 2026-10-04

Decisiones generales:
- El dispositivo es el "cerebro": mide, calcula y avisa con sonido y en la pantalla, aunque no haya celular cerca. La app configura el perfil, muestra los datos y también avisa.
- El botón "Ya me reapliqué" del dispositivo y el de la app se sincronizan en ambos sentidos.
- Primero Android; iPhone se evaluará después (opción gratuita: navegador Bluefy).
- Prototipo con módulos ya armados, sin diseñar una PCB.

#### Tabla comparativa de componentes

| Componente | Decisión | A favor | En contra | Precio aprox. |
|---|---|---|---|---|
| Placa Seeed XIAO ESP32-C3 | ✅ Usar | Muy pequeña, Bluetooth de bajo consumo, carga batería por USB-C, barata | Pocos pines (suficientes); lectura analógica imprecisa; hay que conectarle su antena | 5 USD |
| Sensor UV GUVA-S12SD | ❌ Descartado | Barato y simple | Señal analógica débil y con ruido en la ESP32-C3; requiere calibrar a mano | 3–5 USD |
| Sensor UV LTR390-UV | ✅ Usar | Digital (I2C), lectura estable, fórmula de índice UV documentada por el fabricante | Algo más caro | 5–8 USD |
| Pantalla OLED 0.96" 128×64 I2C (SSD1306, 4 pines) | ✅ Usar | Barata, nítida, bajo consumo, comparte cables con el sensor | Se lee mal bajo el sol directo (se compensa con sonido y pantalla hundida en la carcasa) | 3–5 USD |
| Buzzer pasivo en módulo de 3 pines (con transistor incluido) | ✅ Usar | Suena bien y fuerte, se conecta con 3 cables, sin piezas extra | Ninguno importante | 1–2 USD |
| Batería LiPo 3.7 V 500 mAh | ✅ Usar | La placa la carga sola; aprox. 10 h de uso | Hay que soldarla; mejor comprarla en México (envío aéreo restringido) | 4–6 USD |
| Botón pulsador | ✅ Usar | Botón físico "Ya me reapliqué" | Ninguno | < 1 USD |
| Interruptor deslizable | ✅ Usar | Apagar el dispositivo sin desconectar la batería | Ninguno | < 1 USD |
| Placa de expansión Seeed XIAO (alternativa) | Opcional | Ya trae pantalla OLED 0.96", buzzer, botón, conector de batería y conectores Grove: casi sin soldar | Más grande (carcasa más grande) y más cara | 16–18 USD |

#### Tipos de buzzer y qué tan difícil es conectarlos

| Tipo | Cómo suena | Conexión | Dificultad | Piezas extra |
|---|---|---|---|---|
| Buzzer en placa de expansión XIAO | Bien (pasivo, tono a elegir) | Ya viene conectado | ⭐ Muy fácil | Ninguna |
| **Módulo buzzer pasivo de 3 pines (con transistor)** — recomendado | Bien y fuerte; se elige el tono | 3 cables: VCC, GND y señal | ⭐ Muy fácil | Ninguna |
| Módulo buzzer activo de 3 pines | Un solo pitido fijo, chillón; más bajo a 3.3 V | 3 cables: VCC, GND y señal | ⭐ Muy fácil | Ninguna |
| Buzzer pasivo suelto (2 patas) directo a la placa | Se oye bajito | 2 cables | ⭐ Muy fácil | Ninguna |
| Buzzer pasivo suelto + transistor | Bien y fuerte | Transistor, resistencia y buzzer en una placa perforada | ⭐⭐ Media | Transistor S8050 o 2N2222 + resistencia 1 kΩ |
| Bocina pequeña + amplificador MAX98357A | El mejor; puede reproducir sonidos grabados | 5 cables al amplificador y 2 a la bocina | ⭐⭐⭐ Difícil | Amplificador + bocina 8 Ω |

### Decisiones de componentes — 2026-10-05
- Placa: XIAO ESP32C3 (preferida) o XIAO ESP32C6; el programa funcionará con ambas.
- Descartadas: XIAO ESP32S3 (gasta más y carga muy lento), FireBeetle 2 ESP32-C6 (demasiado grande) y el buzzer KY-006 (sin transistor, suena bajo).
- Batería: LiPo 3.7 V 1500 mAh, compatible con las dos XIAO.
- Para pruebas en mesa se pueden usar las placas ESP32-C6 DevKit y ESP32 DevKit que ya se tienen.

### Compras y decisiones finales — 2026-10-06
- Pedido hecho en AliExpress: Seeed Studio XIAO ESP32C3 con antena, pantalla OLED 0.96" blanca (SSD1306) y sensor UV LTR390. Llegada estimada: 10 a 25 de octubre.
- Placa definitiva: **XIAO ESP32C3**.
- Batería definitiva: **LiPo 3.7 V 1500 mAh** (UNIT Electronics), compatible también con la XIAO ESP32C6.
- Pendiente de pedir en UNIT Electronics: 2 buzzers UNIT DevLab 80 dB, 2 interruptores deslizables y la batería.
- Se propuso que la placa sea el "cerebro" (mide, calcula y avisa aunque el celular no esté) y la app envíe los datos del usuario y muestre el estado; pendiente de confirmar.

### Decisión: la placa es el "cerebro" — 2026-10-07
- Se confirmó que **la placa es el cerebro**: mide el UV con el sensor, hace la cuenta y avisa con el buzzer y la pantalla OLED aunque el celular esté lejos, apagado o con la app cerrada.
- Se descartó que la app fuera el cerebro: con la pantalla apagada el teléfono congela la app y el aviso no llegaría; además, en iPhone dependería de tener Bluefy abierto.
- Qué hace cada parte:
  - **App → placa:** envía tipo de piel, FPS, resistencia al agua, sudor o agua y lugar. La placa los guarda en su memoria y los sigue usando sin el celular.
  - **Nubes:** con el dispositivo ya no hace falta elegir el cielo, porque el sensor mide el UV que de verdad pasa entre las nubes.
  - **Lugar:** se sigue usando, porque el sensor apunta hacia arriba y no mide bien el reflejo del suelo (arena, agua, nieve).
  - **Placa → app:** manda el UV medido, cuánto falta para reaplicar, si ya toca reaplicar y la batería.
  - **Botón "Ya me reapliqué" sincronizado:** si se presiona en el celular se silencia el buzzer y se quita la alerta del dispositivo; si se presiona en el dispositivo se quita la alerta del celular.
- El programa de la placa se hará **cuando llegue la placa**.

### Cómo va a funcionar el dispositivo — 2026-10-07
Diseño acordado para cuando se programe la placa:
- **Datos del usuario:** la app envía a la placa el tipo de piel, FPS, resistencia al agua, sudor o agua y lugar del **perfil activo**. La placa los guarda en su memoria y los sigue usando aunque se apague o el celular no esté.
- **Cambio de perfil:** si se elige otro perfil en la app con el dispositivo conectado, la placa recibe los datos del nuevo y **la cuenta empieza desde cero** (es otra persona). Si se cambia sin conexión, se envía al volver a conectarse. La pantalla puede mostrar el nombre del perfil activo.
- **Nubes y UV de tu zona:** con el dispositivo no se usan; el sensor mide el UV real donde está la persona, incluidas las nubes. El lugar sí se sigue aplicando (reflejo del suelo).
- **Botón "Ya me reapliqué" sincronizado:** presionarlo en el celular calla el buzzer, quita la alerta del dispositivo y reinicia la cuenta; presionarlo en el dispositivo quita la alerta del celular. Si la app web estaba congelada, se pone al día al abrirla.
- **Para que no suene todo el día:**
  1. **Alarma corta:** al tocar reaplicar, el buzzer suena unos 10 segundos y se calla; si no se presiona el botón, lo recuerda cada 10 minutos, máximo 3 veces, y después deja solo la alerta en la pantalla.
  2. **Se duerme sola sin sol:** si el sensor no detecta sol durante 30 minutos (dentro de casa, de noche, en la mochila), la placa se duerme (pantalla, buzzer y Bluetooth apagados) y despierta al presionar el botón.
  3. **Desde la app:** botón **"Silenciar"** (calla el buzzer sin reiniciar la cuenta) y botón **"Dormir dispositivo"**. Una vez dormido, se despierta con el botón del dispositivo, no desde la app, porque el Bluetooth queda apagado para ahorrar batería.
- **Apagado total:** con el interruptor deslizable, que desconecta la batería.
- Se descartó que la placa se apague sola al perder la conexión con el celular, porque dejaría de avisar justo cuando el celular está lejos.

### Base para la XIAO ESP32C3 — 2026-10-08
- Se empezó a diseñar la carcasa por los **soportes (bases) de cada componente**, para que al llegar las piezas solo haya que cambiar algunas medidas.
- El usuario hizo en SolidWorks una base con el hueco del USB-C en forma de "U" abierta por arriba, agrandado 0.3 mm por lado (en la cota se veía 0.20; revisar cuál quedó).
- Observaciones a su diseño: el plástico del cable USB-C (11–13 × 6–7 mm) es más grande que el conector, así que la pared frente al USB-C debe ser delgada o tener un rebaje por fuera; los puntos BAT+ y BAT− están **debajo** de la placa y necesitan espacio para las soldaduras y una salida para los cables; no tapar los botones BOOT y RESET ni el conector de la antena. Se sugirió usar **Variables globales** (Herramientas → Ecuaciones) en SolidWorks.
- Versión en **FreeCAD 1.1** (`carcasa/base_xiao/`): el script `generar_base_xiao.py` crea `base_xiao.FCStd` con una hoja **"Medidas"** (placa, USB-C, holgura, paredes, hueco bajo la placa, ranura de cables), y exporta `base_xiao.step` (para SolidWorks o CATIA) y `base_xiao.stl` (para imprimir). Al cambiar un número de la hoja, la pieza se actualiza sola.
- Medidas iniciales de la hoja técnica (hay que comprobarlas con calibrador): placa 21 × 17.8 mm, grosor 1 mm, USB-C 8.94 × 3.26 mm. Base resultante: 24.2 × 21.6 × 6.7 mm.
- El usuario cambió su base de SolidWorks a una placa "volando" sobre patas (esquinas y una barra al centro) con espacio abajo para las soldaduras y ventanas para sacar los cables. El grosor bajo el USB-C quedó en 1 mm (suficiente).
- **Cambio de pines:** como las patas quedan bajo los pines de las 4 esquinas (D0, 5V, D6 y D7), no se usará ninguno. El buzzer pasa de D2 a **D3 (GPIO5)** y la medición de batería (mejora a futuro) de D0 a **D2 (GPIO4)**. Quedan: botón D1, SDA D4, SCL D5, 3V3 y GND.
- Revisión de la base del usuario: el USB-C, las ventanas para los cables y las patas de las esquinas quedaron bien. El usuario corrigió la barra del centro (soldaduras BAT+ y BAT−), el tamaño del marco y el redondeo de las esquinas del hueco. **Pendiente:** una "barra" que se ponga y se quite para sujetar la placa por arriba, después de probar el soporte.
- Base corregida: marco más delgado, 4 patas en las esquinas y una pata central de 7.5 mm (en lugar de la barra). El espacio bajo la placa se deja abierto a propósito para pasar cables; el saliente se imprimirá con soportes de Ultimaker Cura. El usuario piensa agregar otro hueco atrás para cables.
- Con la foto de la parte de abajo de la XIAO se vio que BAT+ y BAT− están a la mitad del largo (a la altura de D2–D3), corridos hacia el lado de D0–D6, justo sobre la orilla de la pata central. **Decisión:** se quita la pata central y la placa queda solo sobre las **4 patas de las esquinas** (la placa es pequeña y rígida); patas de al menos 2.5 × 2.5 mm y todas de la misma altura. Abajo queda libre el espacio para las soldaduras y los cables.

### Base para el sensor LTR390 — 2026-10-09
- El módulo comprado es del diseño de **Adafruit** (con dos conectores blancos STEMMA QT). Adafruit no tiene modelo 3D de él en `Adafruit_CAD_Parts`; las medidas exactas se sacaron del diseño de su placa (https://github.com/adafruit/Adafruit-LTR390-PCB): placa **25.4 × 17.78 mm**; 4 agujeros de 2.5 mm a 2.54 mm de cada orilla (separación 20.32 × 12.7 mm); fila de 6 pines centrada a 2.54 mm de una orilla larga; sensor exactamente al centro; conectores blancos en los lados cortos, del mismo lado que el sensor (sobresalen unos 3 mm, hay que dejarles hueco en la tapa).
- Diseño del usuario en SolidWorks: hueco de la placa con 0.3 mm de holgura y pared de 1.6 mm (exterior 29.2 × 21.6 mm), altura total 3 mm; la placa se apoya en el fondo y queda al ras de la pared (no hace sombra al sensor). Bajo la fila de pines, un hueco que atraviesa el fondo (unos 16.2 × 4.5 mm) para las soldaduras; 4 pernos de 2.2 mm en los agujeros de las esquinas.
- Los cables se sueldan directo (pasan por abajo y se sueldan por arriba), sin la tira de pines, para que la cara de arriba quede plana. Se usan VIN (a 3V3), GND, SCL (D5) y SDA (D4).

### Base para la pantalla OLED — 2026-10-09
- El usuario ya tiene una base para la OLED 0.96" de un proyecto anterior y la va a reutilizar. Cuidados: sujetar la placa y nunca el vidrio (va pegado con cinta), no doblar ni aplastar la cinta flexible del vidrio, y dejar espacio para los componentes de atrás.

### Base para la batería — 2026-10-09
- Batería LiPo 1500 mAh "103050" = 10 × 30 × 50 mm; cable y circuito de protección en un lado corto.
- Base: hueco **52 × 32 mm** (1 mm de holgura por lado), pared 1.6 mm (exterior 55.2 × 35.2 mm), fondo 1.2 mm, hueco de **6 mm de profundidad** (altura total 7.2 mm), salida del cable de 8 mm en un lado corto.
- Cuidados: nada que la presione o la pique, 1 mm de aire arriba porque se infla un poco, sujetarla con algo suave (cinta doble cara espumosa o pestaña con espacio), lejos de la XIAO y del sol directo. Comprobar el largo al recibirla (algunas miden 52–55 mm).

### Base para el buzzer — 2026-10-12
- Módulo UNIT DevLab: placa **23.88 × 10.16 mm**, buzzer cuadrado (~9 × 9 mm) en un extremo con la salida del sonido arriba (círculo con cruz), un agujero al centro y 3 pines (+5V, Signal, GND) en el otro extremo; todos los componentes por arriba.
- Base: hueco **24.5 × 10.8 mm**, pared 1.6 mm (exterior 27.7 × 14.0 mm), altura 3.0 mm, hueco de 1.6 mm de profundidad (placa al ras), fondo 1.4 mm, perno al centro y hueco de 8 × 4 mm bajo los pines.
- El buzzer debe mirar a una pared con 5–7 agujeros de 1.5–2 mm frente a la salida del sonido, con 0.5–1 mm de aire. Se alimenta con 3V3 (suena algo más bajo que a 5 V); se probará en mesa.
- Nuevo documento `carcasa/MEDIDAS_BASES.md` con la tabla de medidas de todas las bases.


### Pernos comprobados con las piezas reales — 2026-10-14
- Con los componentes ya en mano: la base del **sensor** queda firme con pernos de **2.7 mm** y la de la **OLED** (rehecha: placa 26.7 × 26.6 mm + 0.3 mm por lado) con pernos de **2.4 mm**.
- La **XIAO no tiene agujeros**, así que no puede llevar pernos. Propuesta: un **puente** sobre el USB-C en la pared de ese lado y una **pestaña de presión** del lado de los pines que no se usan (D8–D10); la "barra" queda de respaldo.


### Carcasa BMO, versión 2 — 2026-11-26
- La carcasa del usuario tiene forma de **BMO** (Hora de Aventura): cuerpo de 50 × 70 × 41 mm (97 × 100 mm con brazos y patas), paredes de 2 mm, tapa trasera deslizable que entra por arriba, hueco del sensor arriba, rejilla de 7 agujeros a los lados para el buzzer y hueco en el piso para la batería parada junto a la pared izquierda. Por dentro: 46 × 63 × 34 mm.
- **Por qué se ondulaba la pantalla:** la ventana por dentro mide 24.65 × 15.15 mm y el vidrio de la OLED (tipo 26 × 26) mide 24.74 × 16.90 mm: el vidrio chocaba con la orilla y los pernos (Ø2.75, a 22.10 × 22.56) doblaban la placa.
- Decisiones del usuario: **USB-C abajo, entre las patas**; el **botón redondo grande** de la cara (ya atraviesa la pared, Ø10) es el botón "Ya me reapliqué"; **ya no lleva interruptor de encendido**; pernos de la OLED a **22 × 22, Ø1.8**.
- Script `carcasa/modificar_carcasa_bimo.py` (FreeCAD) que lee `Carcasa_BIMO.STEP` (sin modificarlo) y guarda `Carcasa_BIMO_v2.step/.stl` junto a él: quita los pernos viejos; pone 4 **postes de Ø4 × 1.8 mm** con **pernos de Ø1.8** a 22 × 22 (centro original de la pantalla), para que el vidrio no toque la pared; **hueco del USB-C** en el piso (conector + 0.3) con **rebaje por fuera de 12.4 × 7 × 4 mm** (el piso mide 5 mm); y **2 guías con ranura** que sujetan las orillas de la XIAO junto al USB-C (solo en los pines de las esquinas, que no se usan). Los archivos STEP no se suben al repositorio (es público).
- Falta: émbolo y soporte del botón (se necesitan las medidas del botón), ventana del sensor con PTFE y comprobar la pieza impresa.

### Carcasa BMO, versión 3 — 2026-11-26
- A pedido del usuario: (1) la XIAO va **parada, con el USB-C hacia abajo**, en un **soporte aparte que entra a presión** en una ranura del piso; (2) el hueco del USB-C se puso **en vertical** (rebaje de 7 × 12.4 mm), porque el horizontal quedaba a 0.3 mm de las patas; (3) los postes de la OLED invadían ~1 mm el vidrio: ahora son en **"D"** (planos a 0.8 mm del centro, del lado de la pantalla); (4) **retenedor de la batería** removible que entra a presión en el piso, la presiona contra la pared izquierda y la detiene por arriba con dos pestañas (el cable sale por en medio).
- **Soporte de la XIAO:** la cara de abajo de la placa (BAT+ y BAT−) mira hacia la batería; 4 patas de 3 mm en las esquinas para las soldaduras, ventana para los cables, canales con ceja de 0.6 mm solo en los pines de las esquinas (sin usar) y un tope arriba. La placa entra deslizándose desde abajo hasta el tope; luego el soporte se mete en el piso con el USB-C en su hueco.
- El hueco de la batería se ensanchó de 9.98 a 10.68 mm (no se alargó hacia atrás porque ahí pasa el riel de la tapa).
- Comprobado con maquetas de cada pieza: la XIAO, el conector, la batería (10 y 10.5 mm), la placa y el vidrio de la OLED (en las dos orientaciones) no chocan con la carcasa ni entre sí. **Única excepción:** si la batería mide más de 10.0 mm, roza la orilla de la placa de la OLED (por dentro, zona de 0.1 mm).
- Archivos (en la carpeta de OneDrive del usuario): `Carcasa_BIMO_v3`, `Soporte_XIAO` y `Retenedor_Bateria` (.step y .stl, acostados para imprimir) y `*_colocado` (en su lugar, para revisar).
- Orden de armado: batería → retenedor → XIAO en su soporte → soporte en el piso → pantalla → tapa.

### Tapa trasera de la carcasa BMO — 2026-11-26
- La abertura de atrás mide 30 mm de ancho (de y = −28 hasta arriba) en una pared de 4.05 mm; arriba, por dentro, la ranura se ensancha a 40 mm (forma de "T"). La batería queda a 0.7 mm de la pared de atrás, así que la tapa no puede llevar una ceja a todo lo largo.
- **Tapa trasera** (`Tapa_Trasera`, 39.6 × 68 × 7.8 mm): placa que llena la abertura (0.2 mm de holgura por lado, al ras por fuera), **ceja en "T" arriba** (de y = 24 a 35, por encima de la batería) que engancha en la ranura del techo para que no se salga hacia afuera, y **pestaña abajo con un tornillo M2 × 6** (agujero de 2.4 en la tapa y de 1.7 en la carcasa) para que no se suba. Se mete deslizándola desde arriba.
- Comprobado: entra sin chocar en todo el recorrido (75 mm), no choca con la batería, el retenedor ni el soporte de la XIAO, y una vez puesta no se mueve hacia afuera, hacia adentro ni hacia abajo.
- `Ensamble_BMO_v3.step` ahora incluye la tapa.

### Pantalla sin bases en los pernos — 2026-11-26
- A pedido del usuario se quitaron las bases (postes) de los pernos de la OLED: ahora son **solo pernos de Ø1.8 × 2 mm** que salen directo de la pared, a 22 × 22 mm.
- Para que el vidrio no vuelva a doblar la placa, se hizo **por dentro un hueco para el vidrio** de 25.34 × 17.5 mm (vidrio + 0.3 por lado) y 1.52 mm de fondo. Los pines de la pantalla van **arriba** (lado del sensor), así que el vidrio queda corrido hacia abajo (de y = −1.43 a 15.47 según la hoja técnica del tipo 26 × 26). La placa se apoya directo en la pared y el vidrio queda metido en la ventana.
- Por fuera la carcasa no cambia, salvo que la ventana se ve un poco más grande (≈2.3 mm abajo y 0.3 mm a los lados), donde ahora se ve el borde negro del vidrio. Comprobado: la placa y el vidrio no chocan y la capa del frente queda igual.


### Tapa que cubre la ranura del techo y batería sin juego — 2026-11-26
- La ranura del techo por donde entra la tapa es más ancha de lo medido al principio: por dentro va de x = −22 a +23 (con un escalón del lado izquierdo). La ceja de la tapa ahora tiene esa misma forma (0.2 mm de holgura), así que **la ranura queda tapada** (antes se veían dos huecos en las puntas).
- **Batería sin juego** (antes tenía 0.78 mm de lado y 3 mm hacia adelante y atrás): el hueco del piso se rehízo a la medida de la batería + 0.15 mm (10.15 × 30.15 mm) y el retenedor se acercó para dejar 10.15 mm. Se agregó al retenedor una pestaña que baja 3 mm por delante de la orilla de arriba de la batería, para que no se incline hacia la pantalla.
- Comprobado con una maqueta de 10 × 30 × 50 mm: la batería no se mueve más de 0.3 mm en ninguna dirección ni se inclina; la tapa entra sin chocar y no se mueve. Las medidas de la batería están en `BATERIA_GROSOR`, `BATERIA_ANCHO` y `BATERIA_LARGO` del script: si la batería real mide distinto, se cambian ahí y se vuelve a correr.
- Para meter el retenedor: levantarlo unos 4 mm, pasarlo sobre la batería y bajarlo hasta que entre la lengüeta en el piso.

### Ventana limpia y pared de la batería integrada — 2026-11-30
- **Ventana:** el hueco para el vidrio dejaba un escalón de 0.3 mm a cada lado en la parte de arriba de la ventana. Ahora el hueco llega hasta la orilla de arriba de la ventana (y = 18): la abertura queda como un rectángulo limpio.
- **Batería:** a pedido del usuario, el retenedor aparte se cambió por una **pared que es parte de la carcasa**: una "L" de 1.5 mm de grueso y 8 mm de alto (al lado y por delante de la batería) que, con el hueco del piso de 3 mm, sujeta los 11 mm de abajo de la batería. No puede ser más alta porque la batería se mete por atrás, se levanta por encima de la pared (11.2 mm), se recorre a la izquierda y se baja; arriba, por dentro, solo hay espacio hasta y ≈ 29.
- Comprobado: la batería (maqueta de 10 × 30 × 50) entra por ese camino sin chocar, y ya puesta no se mueve más de 0.3 mm. Falta detenerla por arriba: eso lo hará la tapa nueva (con un "dedo" que presione la orilla de arriba de la batería).
- Tapa sin tornillos: se propusieron 4 opciones (A pestaña de clic tipo control remoto, B clics a los lados, C imanes, D seguro giratorio). El usuario eligió la **A**.

### Tapa trasera con clic — 2026-11-30
- La tapa ya **no lleva tornillo**. Abajo, al centro, tiene una **lengüeta flexible** (10 mm de ancho, 1.2 mm de grueso, 16 mm libres) con un **diente** en la punta (rampa abajo, cara recta arriba). En la pared de abajo de la carcasa hay una ranura por dentro donde entra la lengüeta y una **ventanita de 6 × 1.6 mm** por fuera donde asoma el diente.
- **Cerrar:** deslizar la tapa hacia abajo; en los últimos 3 mm la rampa dobla la lengüeta 0.76 mm y el diente hace clic en la ventanita. **Abrir:** empujar el diente hacia adentro por la ventanita (uña o punta de pluma) y subir la tapa.
- La ceja de arriba ahora tiene un **"dedo"** que baja hasta la orilla de arriba de la batería (del lado de la pared): con la pared de la carcasa, la batería queda sujeta por abajo, por los lados y por arriba.
- Comprobado por simulación: la tapa baja sin chocar (solo la lengüeta se dobla al pasar la rampa), cerrada no se puede subir sin empujar el diente, empujándolo sí abre, y no se mueve hacia afuera, adentro ni abajo; la batería no se levanta ni se inclina.
- Ya no se usan `Retenedor_Bateria` ni el tornillo M2 de la tapa. El ensamble `Ensamble_BMO_v3.step` tiene ahora carcasa, soporte de la XIAO y tapa.
- **"T" simétrica (a pedido del usuario):** la ranura del techo de la carcasa se hizo simétrica (x = ±22, sin el escalón del lado izquierdo; se recortó también el borde de 0.65 mm que seguía hacia abajo, solo donde pasa la ceja) y la ceja de la tapa quedó igual de los dos lados (±21.8, 3.95 mm de grueso). El "dedo" sobre la batería ahora es una pieza delgada aparte de la T (4 × 2 mm). Se volvieron a comprobar el clic, la ranura tapada y la batería: todo bien.
### Primera impresión de las bases — 2026-10-12
- Se imprimieron en PLA morado las bases de la XIAO, el sensor, la batería, el buzzer y la OLED (la del proyecto anterior), antes de lo previsto en el cronograma (30 oct).
- Ajustes acordados en el diseño: pernos del sensor de 2.2 mm (no 2.4), perno del buzzer de 2.7 mm provisional, salida del cable de la batería de 8 mm y hueco de 8 × 4 mm bajo los pines del buzzer.
- Las piezas se probarán con los componentes cuando lleguen; mientras, se miden los huecos impresos con calibrador para saber qué tan exacta es la impresora.
- El usuario midió las piezas impresas con calibrador y **salieron con las medidas del diseño**: la impresora es exacta y se mantiene la holgura de 0.3 mm. Se agregó al diseño de la batería la ranura en "U" de 8 × 6 mm para el cable.

### Pedido en UNIT Electronics — 2026-10-10
- Se hizo el pedido en UNIT Electronics: 2 módulos zumbadores pasivos 80 dB (UNIT DevLab), 2 interruptores deslizables y la batería LiPo de 1500 mAh. Con esto ya están pedidos todos los componentes del dispositivo.

### Corrección: placas para pruebas — 2026-10-11
- El usuario **no tiene una ESP32-C6 DevKit** (lo anotado el 2026-10-05 era un error). El programa se hará solo para la **XIAO ESP32C3**.

### Bases corregidas y reimpresas — 2026-10-12
- Se hicieron las 3 correcciones (pernos de 2.2 mm en la base del sensor, salida del cable de 8 mm en la de la batería y hueco de 8 × 4 mm bajo los pines del buzzer), se reimprimieron las bases y se midieron con calibrador: **quedaron bien**.
- Falta probarlas con los componentes reales cuando lleguen, y siguen pendientes la base del botón, el lugar del interruptor y de la antena, y la "barra" de la XIAO.

### Llegada de componentes y placa prestada — 2026-10-13
- Ya llegaron el **sensor UV LTR390** y la **pantalla OLED**. El **buzzer** y la **batería LiPo** llegan esta semana; la XIAO ESP32C3, a más tardar el 25 de octubre.
- Para empezar a probar el sensor y la pantalla antes de que llegue la XIAO, el usuario pedirá **prestada una placa ESP32 de desarrollo**. Recomendada: la **ESP32-C6 DevKit**, por ser de la misma familia que la ESP32-C3 (mismo tipo de procesador y Bluetooth 5). Los programas de prueba se adaptarán a sus pines y después se pasan a la XIAO.

### Pieza de prueba de tolerancias diseñada — 2026-10-13
- El usuario ya diseñó la pieza de prueba de tolerancias; falta imprimirla y medirla (Jira DT-62, en curso).

### Programa de prueba del sensor y la pantalla — 2026-10-13
- `dispositivo/src/main.cpp` ahora es la **prueba del sensor UV y la pantalla OLED**: busca qué piezas responden en el I2C (sensor en 0x53, pantalla en 0x3C o 0x3D), lee el índice UV cada segundo y lo muestra en la pantalla (número grande y nivel: Bajo, Moderado, Alto, Muy alto o Extremo) y en el Monitor Serie. Si una pieza no responde, lo avisa.
- Índice UV = cuentas del sensor ÷ 2300 (hoja técnica del LTR390 con ganancia 18x y 20 bits); se ajustará con la calibración.
- Nuevo `dispositivo/src/pines.h` con los pines de cada placa: XIAO ESP32C3 (SDA D4, SCL D5, botón D1, buzzer D3) y ESP32-C6 prestada (SDA GPIO23, SCL GPIO22, botón GPIO2, buzzer GPIO19). Al cambiar de placa en PlatformIO, el programa usa sus pines solo.
- Compila sin errores ni avisos para las dos placas. Falta probarlo con la placa.

### Cálculo de la dosis en la placa — 2026-10-13
- Nueva librería `dispositivo/lib/CalculoUV` con el **mismo cálculo que la app** (`lib/modelo.dart`): dosis por tipo de piel (200, 250, 350, 450, 600, 1000 J/m²), × FPS × 0.3 × 0.6; tope de 120 min (80 o 40 con sudor o agua); solo cuenta con UV de 1 o más; factor de lugar (ciudad y parque 1.0, agua 1.1, playa 1.25, nieve 1.8). **Las nubes no se aplican**, porque el sensor ya mide el UV real.
- 12 pruebas en `dispositivo/test/test_calculo` con los mismos casos que las pruebas de la app (playa +25 %, nieve avisa antes, tipo 2 con FPS 15 avisa a los 45 min con UV 10, sudor o agua, sin sol no cuenta, etc.). Compilan; **se corren con la placa conectada** (`pio test -e esp32c6`), porque la computadora no tiene compilador de C++ para correrlas ahí.

### Diagrama de conexiones — 2026-10-13
- Nuevo `DIAGRAMA_CONEXIONES.md` con el dibujo `dispositivo/diagrama_conexiones.svg` (se ve en GitHub) y las tablas de conexión de la **XIAO ESP32C3** y de la **ESP32-C6 prestada**.
- Todo va a **3V3** (el pin 5V de la XIAO solo tiene voltaje con USB). Sensor y pantalla comparten 3V3, GND, SDA (D4) y SCL (D5); buzzer en D3; botón entre D1 y GND; batería: rojo (+) a la pata del centro del interruptor, una pata lateral a BAT+, negro (−) a BAT− (abajo de la XIAO).

### Programa del dispositivo: pantalla, alarma, botón y modo dormir — 2026-10-13
- Primer programa completo de la placa (`dispositivo/src/main.cpp` y módulos), sin Bluetooth todavía:
  - Lee el sensor cada segundo, cuenta la dosis con el perfil guardado y muestra en la **pantalla**: perfil y FPS, índice UV grande con su nivel, barra de avance y "Faltan X min" (o "Sin sol: en pausa").
  - **Alarma corta:** al tocar reaplicar, melodía de ~10 s y alerta "HORA DE REAPLICAR" parpadeando; lo recuerda cada 10 min, máximo 3 veces.
  - **Botón** = "Ya me reapliqué" (cuenta desde cero, melodía corta).
  - **Modo dormir** tras 30 min sin sol; despierta con el botón y sigue con la cuenta. Con el interruptor, la cuenta empieza de cero (el perfil se conserva).
  - **Perfil guardado** en la memoria flash de la placa.
  - Órdenes por el Monitor Serie para probar sin la app (`r`, `s`, `d`, `p`, `uv 7.5`).
- Nueva librería `lib/Avisos` (alarma corta y modo dormir) con 6 pruebas en `test/test_avisos`.
- Nuevos entornos: `demo_*` (cada segundo cuenta como 1 minuto) y `prueba_sensor_*` (el programa de prueba del sensor y la pantalla, ahora aparte).
- Compila sin errores en la XIAO (RAM 4.5 %, memoria 28 %) y en la ESP32-C6. Falta comprobar con la placa el despertar con el botón y el sonido.
- Se descartó por ahora el simulador Wokwi: no tiene el sensor LTR390 y pide una cuenta; en su lugar están las órdenes del Monitor Serie.

### Bluetooth en la placa — 2026-10-13
- La placa se anuncia por Bluetooth como **"Sensor UV"** con tres canales: **Configuración** (la app manda el perfil y el lugar; la placa lo guarda), **Estado** (la placa manda cada segundo el UV, el avance, los minutos que faltan, si toca reaplicar y si está silenciada) y **Órdenes** ("reaplicado", "silenciar", "dormir"; la placa avisa "reaplicado" cuando se presiona su botón).
- Si llega el perfil de otra persona, la cuenta empieza de cero y la pantalla muestra su nombre. Al desconectarse, vuelve a anunciarse sola para reconectar.
- El formato de los mensajes está en `dispositivo/lib/Protocolo`, con 6 pruebas (`test/test_protocolo`); también se puede leer con nRF Connect.
- Compila en la XIAO (memoria del programa 53 %) y en la ESP32-C6 (63 %). Falta probar la conexión con la placa real (probada el 2026-10-19, ver abajo).

### Prueba de componentes con la ESP32-C6 prestada — 2026-10-14
- Al usuario le prestan una **ESP32-C6 (módulo WROOM-1)** el 2026-10-15 para probar todas las piezas antes de que llegue la XIAO.
- El programa de prueba ahora prueba **cada pieza**: sensor UV, pantalla, buzzer (melodías y tonos de 500 a 4000 Hz para ver cuál suena más fuerte), botón (cuenta las veces) y dormir/despertar con el botón. Entornos renombrados de `prueba_sensor_*` a **`prueba_componentes_*`** (archivo `src/prueba_componentes.cpp`).
- Nueva guía paso a paso **`GUIA_PRUEBA_COMPONENTES.md`**: qué llevar, cómo revisar la placa, conexiones de cada pieza, qué debe pasar, programa completo en modo demo, Bluetooth con la app y una lista para anotar resultados.
- Compilan sin errores `prueba_componentes_esp32c6`, `esp32c6`, `demo_esp32c6`, `prueba_componentes_xiao` y `xiao_esp32c3`.

### Bluetooth probado con la XIAO ESP32C3 — 2026-10-19
- Llegó la **XIAO ESP32C3**. Se le cargó el programa completo en modo demo (`demo_xiao_esp32c3`) **solo para probar el Bluetooth**, sin sensor, pantalla, buzzer ni botón (el usuario los va a soldar con cables antes de probarlos). El UV se fijó a mano en 7 desde el Monitor Serie.
- **Todo funcionó entre el celular y la placa:**
  - El celular encontró y se conectó a **"Sensor UV"**, y la app mostró el UV de la placa (7).
  - **Configuración:** la placa recibió el perfil y cada cambio (tipo de piel, lugar: nieve, playa, agua).
  - **Órdenes desde la app:** "Silenciar", "Ya me reapliqué" (la cuenta volvió a cero) y "Dormir" (la placa se durmió).
  - **Órdenes desde la placa:** se simuló el botón con la orden `r` del Monitor Serie; la placa reinició su cuenta y la app también regresó a cero.
- Al volver de dormir, la placa regresa a UV 0 porque el valor puesto a mano no se guarda (normal; con el sensor conectado mide el real).
- Sin la pantalla conectada, el Monitor Serie llena la pantalla con errores de I2C (`i2cWrite ... ESP_ERR_INVALID_STATE`); también sale un aviso sin importancia del buzzer (`noTone(): Tone is not running`). No afectan; se revisarán al conectar las piezas.
- **Botón físico (sin soldar, con el cable solo apoyado en D1 y GND):** la placa lo detectó **solo 1 de 4 veces**; esa vez reinició la cuenta. Las otras veces la cuenta siguió y la app también (la app copia el avance de la placa, así que hizo lo correcto). Conclusión: **mal contacto del cable**, no falla del programa ni de la app. Se repite al soldarlo.
- Cuidado anotado: el botón va **entre D1 y GND, sin 3V3** (con 3V3 y GND, al presionarlo haría un corto).
- Falta: soldar y probar sensor, pantalla, buzzer y botón en la XIAO (y despertar con el botón real).

### Pruebas en protoboard — 2026-10-20
- El usuario empezó a probar las piezas en protoboard: **solo funcionó el Bluetooth**; el resto todavía no.
- Ya están **soldados con cables el buzzer y la pantalla OLED**; falta soldar el sensor UV, el botón y lo demás.

### Estado de la carcasa — 2026-10-20
- El **prototipo 1 de la carcasa ya está impreso**; necesita varias modificaciones para la versión final.
- **Batería:** acomodarla acostada en la parte de atrás **no convenció**; falta decidir cómo y dónde va.
- **Buzzer:** su lugar en la carcasa se decide **después de probarlo en físico**, para saber cómo se escucha y dónde conviene la salida del sonido.
- La OLED y el buzzer ya soldados aún no se prueban.

### Pantalla, sensor y buzzer funcionando en la XIAO — 2026-10-21
- Con **cables largos soldados**, en la XIAO ya funcionan la **pantalla OLED** (responde en 0x3C), el **sensor UV** (responde en 0x53; falta la prueba al sol) y el **buzzer**.
- **El buzzer funciona alimentado a 3V3**, así que no hace falta el pin 5V.
- Mejoras para encontrar fallas de conexión del I2C:
  - La pantalla ahora pregunta primero si la OLED contesta antes de usarla; antes, una pantalla mal conectada podía trabar el I2C y con él el sensor (`src/pantalla.cpp`).
  - Programa de prueba con nuevas órdenes: `v` revisa si SDA y SCL llegan a un módulo con corriente y si están unidas entre sí; `x` busca el sensor y la pantalla en todas las parejas de pines (por si un cable quedó en otro pin); `c` busca pines unidos entre sí o pegados a GND. Explicado en `GUIA_PRUEBA_COMPONENTES.md`.
- Pendientes: **volver a soldar el cable de 3V3 del sensor** y **soldar el botón** (D1 y GND) para probarlo.

### Buzzer hasta el botón y animaciones en la pantalla — 2026-10-23
- Prueba al sol: el usuario confirmó que el sensor UV funciona bien afuera.
- **Buzzer:** al tocar reaplicar suena **5 s, calla 3 s y vuelve a sonar**, hasta presionar "Ya me reapliqué" (botón o app) o "Silenciar" en la app. Si pasan 30 min sin sol (mochila, adentro), la placa se duerme y con eso se calla. Reemplaza la alarma corta del 2026-10-07 (10 s, recordatorio cada 10 min, máximo 3 veces). `lib/Avisos`, con sus pruebas actualizadas (6 de 6 pasan en la XIAO).
- **Animaciones en la OLED:** mientras corre la cuenta, cada 2 a 6 min al azar sale por 3 s una animación elegida al azar: sol con rayos que giran ("Protegete del sol"), sol con lentes de sol ("Disfruta con cuidado") o bote de bloqueador que suelta gotas ("No olvides tu bloqueador"). Nunca tapa la alerta ni los mensajes. En modo demo salen cada 20 a 40 s. Orden `a` en el Monitor Serie para ver una ya. `src/pantalla.cpp`, `src/main.cpp`, ajustes en `src/config.h`.
- Probado en la XIAO: animaciones y alarma funcionan.

### Botón soldado y pantalla sin cortes — 2026-10-28
- **Botón soldado (D1 y GND): funciona.** Con la placa sola contó **3 de 3** presiones, sin dobles ni reinicios. Con la app conectada, el botón físico quitó la alerta "Hora de reaplicar" y la app regresó a cero.
- **El buzzer se desoldó** de la placa; falta volver a soldarlo (señal en D3).
- **La pantalla se veía partida, recorrida y con pedazos de la imagen anterior.** Se investigó con dos órdenes nuevas del programa de prueba (`e` cuenta fallas del I2C, `q` deja una imagen fija; ver `GUIA_PRUEBA_COMPONENTES.md`):
  - El sensor nunca falló (0 de 300) y la pantalla sí (6 a 47 de 300, más a menor velocidad), aunque comparten los cables de datos: la falla es de la pantalla y su energía (ruido en VCC/GND), no de la XIAO ni del programa. Con la imagen fija, la imagen llegaba incompleta pero quieta: el vidrio está bien.
  - La librería de Adafruit manda la imagen de corrido sin revisar si llega. Ahora `src/pantalla.cpp` la manda en **pedazos de 16 bytes**, cada uno con su lugar exacto, revisa que llegue y **reintenta** (hasta 10 veces, reiniciando el I2C de la ESP32, que se queda trabado tras un error). Antes de cada imagen repite los ajustes de posición. Resultado: cientos de pedazos reenviados pero **0 perdidos**; la imagen ya se ve completa.
  - Velocidad del I2C en 400 kHz (`VELOCIDAD_I2C` en `src/config.h`): a 100 kHz fallaba más. La orden `p` del Monitor Serie dice cuántos pedazos se reenviaron.
- Se probó una alerta con marco que parpadea (sin poner la pantalla toda en blanco, donde se notan líneas negras al verla de lado), pero el usuario prefirió **dejarla como antes** (toda la pantalla alternando negro y blanco).
- Recomendado para el armado final: GND y VCC de la pantalla con cables cortos directo a la XIAO y un capacitor de 10 a 100 µF entre VCC y GND junto a la pantalla.

### Pendiente: revisar la pantalla — 2026-11-03
- Se anotó como pendiente revisar **por qué está fallando la pantalla OLED** del dispositivo.

### BMO más ancho, pantalla en marco y borde de atrás corregido — 2026-11-30
- **BMO 3 mm más ancho de cada lado** (de 50 a 56 mm de cuerpo; 103.5 mm con brazos). El modelo se estiró cortándolo en planos que no pasan por ningún adorno: del lado de la batería por dentro (x = −22.5; el hueco de la batería crece 3 mm y queda a 2.6 mm de la placa de la pantalla) y del lado derecho dentro de la pared (x = +23.5, antes de las letras "BMO" y la rejilla, que no se deforman; esa pared queda 3 mm más gruesa). Los brazos se recorren con los lados y los dos botones alargados de la cara se recorren 1.5 mm.
- **Pantalla sin pernos:** los pernos no entraban; ahora la placa (26.7 × 26.6 mm, medida del usuario) entra a presión en un **marco de 4 escuadras** (0.15 mm de holgura, 2 mm de alto) y se apoya en la pared, con el vidrio en su hueco. El centro de arriba (pines) y el de abajo (cinta flexible) quedan libres.
- **Borde de atrás:** del borde de 0.65 mm por dentro de la pared de atrás quedaba una tirita con escalón junto a la ranura del techo; ahora se quita completo arriba de la batería (abajo se queda porque detiene la batería por detrás).
- Comprobado: la batería entra (por atrás, subiéndola y bajándola en su pared) y no tiene juego; la placa y el vidrio entran en el marco y no se corren; la tapa con clic sigue funcionando y tapa la ranura.

### Tapa sin el "dedo" de la batería — 2026-11-30
- A pedido del usuario se quitó el "dedo" de la tapa que detenía la batería por arriba. Ahora la batería solo la sujeta la pared de abajo (11 mm): puede subir hasta 7 mm (hasta la ceja de la tapa) pero sigue metida 4 mm en su pared. Si se mueve, poner cinta espumosa encima o cinta doble cara abajo. El clic de la tapa sigue funcionando igual.
- Los STL ahora se guardan en formato binario (la carcasa pasó de 24 MB a 1.1 MB) y los dos botones de la cara quedan unidos al cuerpo, para que la malla salga cerrada y sin errores.

### Base de la pantalla con clics — 2026-11-30
- A pedido del usuario, la pantalla tiene ahora **base abajo y sujeción atrás hasta la mitad** (para no chocar con los pines soldados de arriba), manteniendo el marco: arriba siguen las 2 escuadras; abajo hay una **repisa** a todo lo ancho donde se apoya la placa y **2 pestañas de clic** a los lados que suben hasta la mitad (y = 6) con un **gancho con rampa** que se cierra detrás de la placa. Las pestañas no tocan la pared para poder doblarse.
- Para meter la pantalla: empujarla desde atrás hacia su lugar; las pestañas se abren 0.65 mm y hacen clic detrás de la placa. Para sacarla: abrir las pestañas hacia afuera con la uña.
- Comprobado por simulación: la placa entra sin chocar con nada fijo, se apoya en la repisa, no se sale hacia atrás ni se recorre, y detrás de la mitad de arriba no hay nada (pines libres).

### Guías de arriba de la pantalla sin "techo" — 2026-11-30
- A pedido del usuario se quitó la parte horizontal ("techo") de las escuadras de arriba de la pantalla; quedan solo las guías de los lados. La pantalla se mete empujándola desde atrás hasta el clic de las pestañas de abajo (no se puede deslizar desde arriba: 7 mm arriba está el techo interior de BMO). Sin el techo, la pantalla puede subir hasta 7 mm si BMO se voltea; si hace falta, se pueden agregar dos topes pequeños en las esquinas o una gota de silicón.

### Base de la pantalla con paredes gruesas y barra-seguro — 2026-12-01
- A pedido del usuario, las guías delgadas y las pestañas de clic de 1 mm de la pantalla (frágiles al quitar los soportes) se cambiaron por **paredes gruesas a los lados** (2.3 mm del lado de la batería, 3 mm del otro; a todo lo alto de la placa) y una **repisa** abajo, todo de 4.8 mm de fondo.
- Para que la pantalla no se vaya hacia atrás: una **barra-seguro** aparte (`Seguro_Pantalla`, 29.4 × 4 × 3 mm) que baja por dos ranuras de las paredes hasta la mitad de la placa (y = 2 a 6), lejos de los pines de arriba. Solo toca las orillas de la placa (2.5 mm de cada lado); en medio tiene un hueco de 1.8 mm para los componentes de atrás.
- Armado: meter la pantalla desde atrás en su marco y bajar la barra por las ranuras hasta que tope. Comprobado: la pantalla y la barra entran sin chocar, con la barra la pantalla no se va hacia atrás, y no chocan con la batería, la tapa ni el soporte de la XIAO.

### Pantalla entra desde arriba por el hueco del sensor — 2026-12-01
- La pantalla no podía bajar desde arriba porque los dos topes bajo el techo (los que sostienen la base del sensor, de y = 29 a 32) se metían 1.3 mm en su camino. Se les hizo una **muesca de 1.5 mm** solo al frente, por donde pasa la placa; el resto de los topes sigue sosteniendo la base del sensor.
- Ahora la pantalla entra **deslizándola desde arriba por el hueco del sensor**, entre las paredes gruesas (comprobado también con los pines y cables soldados). Después se baja la barra-seguro por sus ranuras desde adentro (por la abertura de atrás).

### Paredes de la pantalla solo en la mitad de abajo — 2026-12-01
- A pedido del usuario, las paredes gruesas de los lados de la pantalla ahora llegan solo hasta la mitad de la placa (y = 8.5, donde va la barra-seguro); la mitad de arriba queda libre para meter la pantalla sin chocar con el techo. Comprobado: la pantalla entra desde arriba y desde atrás, no se recorre, y la barra sigue funcionando.

### Pestaña de llavero — 2026-12-03
- Se agregó arriba, al centro, una **pestaña de llavero** (12 mm de ancho, 4 mm de grueso, sale 9.5 mm del techo, punta redondeada) con un **orificio alargado de 6 × 3.5 mm** de enfrente hacia atrás, para un cincho (de hasta 4.8 mm) o una argolla. Va en el espacio entre el hueco del sensor y la ranura de la tapa (a 2 mm de cada uno). BMO ahora mide 109.5 mm de alto.
- Comprobado: pasa un cincho de 4.8 × 1.2 mm, y siguen entrando la tapa, la pantalla y la base del sensor.
- El script ahora genera también `Ensamble_BMO_v3.step` (antes se hacía con un script temporal).

### Botón "Ya me reapliqué" en la cara — 2026-12-03
- El usuario va a usar un **botón táctil de 6 × 6 mm de 2 patas**. Se rellenó el agujero redondo de 10 mm de la cara (el botón rojo de BMO) y quedó: un **círculo de adorno** de 0.4 mm, un **asiento cuadrado de 6.3 × 6.3 × 1 mm** para el cuerpo del botón (que queda por fuera y se presiona directo) y una **ranura de 7.4 × 1.4 mm** por donde pasan las 2 patas hacia adentro (sirve para patas a 4.5 o 6.5 mm). Por dentro, un **refuerzo redondo** de 11 mm × 1.5 mm detrás del botón (la pared ahí mide solo 2 mm).
- Comprobado: el botón entra en su asiento, las patas pasan y el refuerzo no choca con la pantalla. Las patas se doblan o se sueldan por dentro, y eso detiene el botón.
- **Cambio a pedido del usuario:** se queda el asiento cuadrado, pero la ranura larga se cambió por **2 agujeros (tubos)** de 2.2 × 1.2 mm y 3.5 mm de largo, uno por pata, un poco alargados para que sirvan con patas a 4.5 o 6.5 mm. Se hizo también `Prueba_Boton.stl` (placa de 16 × 16 mm con lo mismo) para probar el botón antes de imprimir la carcasa.
- **2026-12-03:** el usuario imprimió `Prueba_Boton` y **el botón entró bien**. La carcasa ya tiene exactamente el mismo asiento y los mismos tubos.

### Avances del dispositivo — 2026-11-30
- El **sensor UV se probó al sol** y funcionó bien.
- Ya se tiene el **cable delgado** para el armado.
- **nRF Connect** instalado en el celular: la conexión Bluetooth funciona.

### Pantalla OLED dañada — 2026-12-02
- Al volver a probar la XIAO: el sensor no contestaba (cables de datos; ya corregido) y la pantalla no prendía. Se encontró el GND de la pantalla mal conectado y se corrigió.
- Aun así la pantalla **no prende**: contesta todos los mensajes sin fallas (0 de 300 a 100 kHz), no se ve la imagen fija del programa de prueba (librería normal) y tampoco se ilumina con la orden de prender todos los pixeles (nueva orden `w` del programa de prueba). Entre sus patitas VCC y GND hay **3.3 V**. Conclusión: **la pantalla está dañada** (probablemente el vidrio o su cinta flexible, que en fotos de octubre se veían despegados y doblados). **Hay que cambiarla** por otra OLED 0.96" I2C SSD1306 de 4 pines (GND, VCC, SCL, SDA); el programa ya sirve para ella.
- Mientras tanto el dispositivo funciona sin pantalla (sensor, cuenta, buzzer, botón y la app por Bluetooth).
- **Probado ese mismo día sin pantalla (modo demo, UV fijado en 13):**
  - **Buzzer** (conectado en el protoboard, sin soldar): suena **5 s, calla 3 s y repite** hasta que se presiona el botón. ✅
  - **Botón físico**: calla el buzzer, suena "listo" y la cuenta empieza de cero. ✅
  - **App por Bluetooth**: al conectarse la placa recibe el perfil (resuelve la duda del 2026-10-28 de si lo mandaba al reconectar); **"Silenciar el dispositivo"** calla el buzzer y la alerta sigue; **"Ya me puse bloqueador"** reinicia la cuenta. Probado en 3 vueltas seguidas. ✅
- Se descartó que la causa fuera el programa: se quitó de cada imagen la repetición de los ajustes de arranque de la pantalla (fuente de voltaje, relojes), que según el fabricante solo van al encender.

### Arreglos del I2C en la placa, subidos — 2026-12-02
- Se suben (a pedido del usuario) los cambios del programa de la placa hechos del 2026-10-30 al 2026-12-02:
  - **Velocidad del I2C automática** (`src/i2c.cpp`): al encender, con la pantalla ya prendida, prueba 100 y 50 kHz con la pantalla y el sensor y se queda con la que falle menos; si un pedazo de imagen no llega ni con 10 intentos, baja a 50 kHz. Ya no se usa 400 kHz (ahí llegaban mensajes alterados sin aviso).
  - **Lecturas fallidas del sensor se ignoran** (`src/sensor_uv.cpp`): antes una lectura fallida se tomaba como UV de 1 867 377.
  - **Pantalla** (`src/pantalla.cpp`): antes de cada imagen repite los ajustes de posición, contraste y "prende la pantalla" (no los de arranque de la fuente de voltaje).
  - **Programa de prueba**: orden `w` (prender todos los pixeles) y lecturas fallidas del sensor avisadas.
- Probado el 2026-12-02 en la XIAO: elige 100 kHz con 0 fallas, el sensor lee bien y funcionan alarma, botón y app. **La imagen de la pantalla no se pudo comprobar** porque la pantalla está dañada; revisarla con la pantalla nueva.

### Armado final: sin interruptor, apagar con el botón y dormir desde la app — 2026-12-04
- **Carcasa armada** (estilo BMO) con la **pantalla nueva** (OLED 0.96" SSD1306 I2C, con patas ya soldadas): se ve completa y conecta por Bluetooth.
- **Decisiones del usuario:**
  - **Sensor UV totalmente descubierto**, por fuera de la carcasa, sin ventana ni lámina de PTFE (ya no hay que comprarla). Cuidar que no le caiga agua ni se raye.
  - **Sin capacitor** en la pantalla: no es obligatorio (las fallas venían de la pantalla dañada; el programa reintenta lo que no llega).
  - **Sin interruptor:** la batería (UNIT 103050, 1500 mAh) se suelda **directo** a BAT+ (rojo) y BAT− (negro), cortando el conector JST PH un cable a la vez (no había conector PH 2.0 en Steren).
  - **Ya no se duerme sola** tras 30 min sin sol.
- **Botón** (`src/main.cpp`): un toque = "Ya me reapliqué" (o despertar si está dormido); **mantenerlo 3 s = apagar** (sueño profundo, guarda la cuenta); un toque apagada = prender y seguir la cuenta. Orden `o` del Monitor Serie para apagar.
- **Dormir y despertar desde la app**: "Dormir dispositivo" apaga la pantalla y el sonido y pausa la cuenta, pero deja el Bluetooth prendido; la app muestra "Despertar dispositivo". Nuevo dato `dor` en el Estado y orden `despertar` (placa y app, con sus pruebas: 30 en la app). Probado: la placa se durmió con la orden y despertó con `w` desde la computadora.
- **Pendiente:** el **botón físico no hace contacto** dentro de la carcasa (al presionarlo ningún pin cambia): revisar cables, soldaduras y patas con el multímetro. Por eso **no se ha probado** apagar con 3 s ni prender con el botón. La XIAO quedó con el **programa en tiempo real** (`xiao_esp32c3`), ya no el de demo.

---

## 6. Mejoras a futuro

Ideas para después del prototipo final (XIAO ESP32C3, sensor LTR390, pantalla OLED 0.96", buzzer UNIT DevLab, batería de 1500 mAh y carcasa de PLA). Cada una indica la fecha en que se anotó.

### App para iPhone — anotada 2026-10-07
- Opción gratuita: usar la app web dentro del navegador **Bluefy**, que sí permite Bluetooth. Funciona mientras la app está abierta; con la pantalla apagada avisa el dispositivo.
- Opción completa: app nativa de iPhone con avisos en segundo plano. Requiere una Mac y la cuenta de desarrollador de Apple (99 USD al año), o el programa para universidades de Apple si la Ibero está inscrita.

### Carga solar del dispositivo — anotada 2026-10-07
- Agregar un panel solar pequeño (5 V, 0.5–1 W) en la carcasa para que la batería se cargue mientras el dispositivo está al sol.
- La XIAO ESP32C3 no tiene entrada solar: se necesita un **módulo cargador solar** entre el panel y la batería (por ejemplo, uno basado en el chip CN3065 o CN3791).
- El panel y el sensor UV van arriba; el diseño debe cuidar que el panel no le haga sombra al sensor.

### Ahorro de batería — anotada 2026-10-07
- Apagar la pantalla OLED después de unos segundos sin usarla y encenderla al presionar el botón.
- Dormir la placa entre lecturas del sensor (modo de bajo consumo) para que la batería dure varios días.

### Nivel de batería — anotada 2026-10-07
- Medir el voltaje de la batería con un divisor de voltaje (2 resistencias de 220 kΩ) en un pin de la XIAO y mostrar el porcentaje en la pantalla y en la app.
- Avisar con un tono distinto cuando la batería esté baja.

### Calibración del sensor con el UV de tu zona — anotada 2026-10-07
- La ventana de teflón (PTFE) de la carcasa reduce un poco la luz UV que llega al sensor.
- Comparar la lectura del sensor con el índice UV de Open-Meteo en un día despejado para calcular un factor de corrección.

### Aviso por vibración — anotada 2026-10-07
- Agregar un motor de vibración pequeño para avisar en lugares ruidosos (playa, alberca) o cuando no se quiere hacer ruido.

### Carcasa más resistente — anotada 2026-10-07
- El PLA sirve para el prototipo, pero se deforma con el calor (55–60 °C, por ejemplo dentro de un coche o al sol en la playa). Para la versión final: **PETG o ASA**, en un color claro.
- Proteger contra salpicaduras de agua y arena (empaques o tapas en el puerto USB-C y el botón).

### Actualizar el programa sin cable — anotada 2026-10-07
- Actualizar el programa de la placa desde la app por Bluetooth (o por Wi-Fi), sin conectarla a la computadora.

### Historial de exposición al sol — anotada 2026-10-07
- Guardar cuánto sol recibió la persona cada día y mostrarlo en gráficas en la app.

### Consejos según el nivel de UV — anotada 2026-10-07
- Mostrar recomendaciones cuando el UV es alto o extremo: buscar sombra, usar sombrero y lentes, hidratarse.

### Mejoras de la app — anotada 2026-10-07
- App nativa de Android con avisos y actualización en segundo plano (detalle en `PENDIENTES_ANDROID.md`).
- Mostrar el nombre de la ciudad junto al clima.
- Cuentas de usuario para ver los mismos perfiles en todos los dispositivos.

### Miniaturizar el dispositivo — anotada 2026-10-07
- Diseñar una PCB propia que una todos los componentes para hacer el dispositivo más pequeño y fácil de armar.

---

## 7. Jira (cronograma)

### Organización del proyecto en Jira — 2026-10-07
- Se conectó Jira (sitio `iberopuebla-dreamteam-01234.atlassian.net`, proyecto **DreamTeam ÑAÑAÑA**, clave **DT**).
- Las tareas de ejemplo que trae Jira (DT-3, DT-4 y DT-6) se cerraron y se marcaron como "(no usar)", porque no se pudieron borrar sin permisos especiales.
- **Epic DT-1 "Componentes Electrónicos"** (2 al 24 de octubre):
  - DT-7 "Pedir componentes en AliExpress" (2 al 6 de octubre), con la lista de lo pedido.
  - DT-8 "Pedir componentes en UNIT Electronics" (2 al 20 de octubre), con la lista y los enlaces.
  - DT-5, antes "Comprar componentes", ahora "Probar componentes" (21 al 24 de octubre).
- **Epic DT-2 "App"** (2 de octubre al 1 de noviembre): cronograma de cómo debería avanzar la app desde cero hasta tener la página terminada (sin pruebas con Bluetooth), con 11 tareas y 33 subtareas, todas con fecha de inicio y de vencimiento:
  1. Investigación del tema (2–6 oct)
  2. Preparar herramientas de desarrollo (5–7 oct)
  3. Diseño de la interfaz (7–10 oct)
  4. Logo e identidad visual (9–12 oct)
  5. Imágenes e ilustraciones (11–13 oct)
  6. Cálculo y simulador del sensor (12–16 oct)
  7. Desarrollo de pantallas principales (15–21 oct)
  8. Perfiles, test de piel y ayuda del FPS (20–24 oct)
  9. Lugar, clima y ubicación (23–27 oct)
  10. App instalable y publicación (26–29 oct)
  11. Pruebas y correcciones finales (28 oct – 1 nov)
- El cronograma se ve como diagrama de barras en la vista **Cronograma** de Jira.

### Cronograma de la carcasa — 2026-10-08
- La epic **DT-3** (antes "(no usar) Quality assurance testing") se reabrió y se renombró **"Carcasa"**: del **25 de octubre al 13 de noviembre**.
- Diseño en **SolidWorks o CATIA**, empezando con los modelos 3D de internet de cada componente y ajustando con las medidas reales (la XIAO llega a más tardar el 25 de octubre). Impresión en PLA en las impresoras de la universidad, **en las noches**.
- Primero se diseñan las **bases de cada componente** para que no se muevan dentro de la carcasa; la prueba de las bases es el **sábado 31 de octubre** (día libre completo), con los archivos listos el viernes 30.
- 6 tareas (DT-53 a DT-58) y 23 subtareas (DT-59 a DT-81), todas con fecha de inicio y de vencimiento:
  1. Modelos 3D y preparación (25–27 oct): modelos 3D, medir con calibrador, comprar PTFE 0.5 mm y tornillos M2, pieza de prueba de tolerancias.
  2. Bases de los componentes (27–31 oct): XIAO y antena, sensor, OLED, buzzer/botón/interruptor, batería, imprimir el 30 en la noche, probar y corregir el sábado 31.
  3. Diseño de la carcasa (1–4 nov): acomodo y cables, cuerpo y tapa, aberturas.
  4. Primera impresión (4–6 nov).
  5. Ajustes y segunda impresión (7–10 nov).
  6. Carcasa final (11–13 nov), con el 13 como día de margen.

### Pedido de UNIT finalizado — 2026-10-10
- DT-8 "Pedir componentes en UNIT Electronics" se marcó como **Finalizada**.

### Probar componentes, nuevas fechas — 2026-10-10
- DT-5 "Probar componentes" se movió del 21–24 al **25–28 de octubre**, porque la XIAO llega a más tardar el 25. La epic DT-1 ahora termina el 28 de octubre.

### Diseño de la interfaz completo — 2026-10-10
- Las subtareas DT-27 (bocetos de las pantallas), DT-28 (navegación para celular y computadora) y DT-29 (textos y aviso médico) se marcaron como **Finalizadas**, porque ya están hechas en la app. No hay bocetos aparte: el diseño se hizo directo en código; si se piden, se usan capturas de la app.

### App al día en Jira — 2026-10-10
- Como la app ya está hecha y publicada, se marcaron como **Finalizadas** las tareas DT-12 a DT-18 (logo, imágenes, cálculo, pantallas, perfiles y test de piel, lugar y clima, app instalable y publicación) y sus subtareas pendientes (DT-38 a DT-49).
- Queda pendiente solo **DT-19 "Pruebas y correcciones finales"** (28 oct – 1 nov) con DT-50, DT-51 y DT-52.

### Cronograma hasta la entrega final — 2026-10-11
- Entrega final del proyecto: **4 de diciembre**. Meta: terminar todo **a más tardar el 27 de noviembre** (una semana antes).
- **DT-4** (antes "(no usar) Penetration testing IOS gateway") se reabrió como epic **"Programa del dispositivo"** (22 oct – 20 nov), con 7 tareas (DT-82 a DT-88) y 22 subtareas (DT-93 a DT-114):
  1. Guía de Arduino IDE 2 y diagrama de conexiones (22–25 oct)
  2. Sensor, cálculo y pantalla (29 oct – 3 nov)
  3. Buzzer, botón, alarma corta y modo dormir (3–6 nov)
  4. Bluetooth en la placa (6–10 nov)
  5. App: conectar el dispositivo (9–13 nov)
  6. APK de Android (13–18 nov)
  7. Pruebas del programa (18–20 nov)
- **DT-6** (antes la historia "(no usar) CRFFG") se cambió a epic y se reabrió como **"Armado, pruebas y presentación"** (14–27 nov), con 4 tareas (DT-89 a DT-92) y 11 subtareas (DT-115 a DT-125):
  1. Armado final en la carcasa (14–16 nov)
  2. Pruebas reales al sol: calibración con Open-Meteo, duración de la batería, alcance del Bluetooth (17–21 nov)
  3. Correcciones finales (21–24 nov)
  4. Entregables: fotos, video, documento y presentación (23–27 nov)
- Del 28 de noviembre al 4 de diciembre queda como margen.
- Ya no queda ninguna tarea "(no usar)": las 5 epics del proyecto son Componentes Electrónicos, App, Carcasa, Programa del dispositivo y Armado, pruebas y presentación.

### Guía de Arduino IDE terminada — 2026-10-11
- DT-93 "Guía para instalar Arduino IDE 2, el soporte de la ESP32 y las librerías" se marcó como **Finalizada** (se adelantó; estaba para el 22–23 de octubre).

### Avance de las bases en Jira — 2026-10-12
- **DT-68** "Dejar listos los archivos de las bases e imprimirlas en la noche" → **Finalizada**, con un comentario: impresión de prueba del 12 de octubre (antes de lo previsto) y las 3 correcciones pendientes (pernos del sensor, salida del cable de la batería, hueco de los pines del buzzer).
- **DT-54** "2. Bases de los componentes" y **DT-63** "Base de la placa XIAO y su antena" → **En curso** (falta el lugar de la antena y la "barra").
- **DT-65** "Marco de la pantalla OLED" → **Finalizada** (se reutiliza la base de un proyecto anterior).
- A pedido del usuario: **DT-64** (base del sensor), **DT-66** (bases del buzzer, botón e interruptor) y **DT-67** (compartimento de la batería) → **Finalizada**. Las correcciones antes de la impresión definitiva siguen anotadas en `carcasa/MEDIDAS_BASES.md` (y en DT-68); la base del botón y el interruptor (en la pared de la carcasa) aún están pendientes.

### Avance de la carcasa y del programa en Jira — 2026-10-12
- **DT-59** "Descargar los modelos 3D de los componentes" → **Finalizada** (se usaron los modelos de la XIAO, el LTR390 de Adafruit, el buzzer y la batería dibujada como caja).
- **DT-53** "1. Modelos 3D y preparación" y la epic **DT-3 "Carcasa"** → **En curso** (las bases empezaron el 8 de octubre, antes de la fecha planeada del 25).
- **DT-82** "1. Guía de Arduino IDE 2 y diagrama de conexiones" y la epic **DT-4 "Programa del dispositivo"** → **En curso** (la guía ya está hecha; falta el diagrama).

### Pendientes del usuario y Arduino IDE en curso — 2026-10-12
- Arduino IDE 2 ya está **descargado**; falta instalar lo necesario para programar la XIAO (placas ESP32, librerías y verificar el programa de prueba). **DT-95** "Instalar Arduino IDE 2 y probar la placa con un programa de ejemplo" → **En curso**.
- Siguen pendientes: reimprimir las bases con las correcciones (DT-69), imprimir la pieza de prueba de tolerancias (DT-62) y comprar la lámina de PTFE y los tornillos M2 (DT-61).
- Por indicación del usuario, **las fechas del cronograma no se cambian** aunque se adelante trabajo: solo se marcan las tareas como "En curso".

### Bases reimpresas en Jira — 2026-10-12
- **DT-69** "Probar las bases, corregir y reimprimir (sábado)" → **Finalizada** (fechas sin cambiar). DT-54 sigue **En curso** porque falta DT-63 (antena y "barra" de la XIAO).

### Pieza de tolerancias imprimiéndose — 2026-10-12
- El usuario está imprimiendo la pieza de prueba de tolerancias. **DT-62** → **En curso** (fechas sin cambiar).

### Nueva epic de entregables — 2026-10-13
- Se creó la epic **DT-126 "Entregables y documentación"** para los documentos, mapas mentales, collages y demás materiales que hay que entregar. Por ahora sin tareas ni fechas.

### Primeros entregables — 2026-10-13
- En la epic DT-126 "Entregables y documentación" se agregaron **DT-127 "Entrega de Collage"** y **DT-128 "Entregar metodología"**, las dos con fecha del **9 de octubre**.
- DT-127 y DT-128 se marcaron como **Finalizadas** (ya se entregaron).

### Fechas importantes — 2026-10-13
- Nueva epic **DT-129 "Fechas importantes"**: cada entrega o evento es una tarea con inicio y fin el mismo día.
- Primera fecha: **DT-130 "Entrega de Avance de proyecto final con observaciones"** el **30 de octubre** (descripción: "Innovation Lab").
- Las demás fechas se agregan cuando el usuario las indique.

### Preparación del avance en el cronograma — 2026-10-13
- En la epic DT-126 "Entregables y documentación" se agregó **DT-131 "Preparar el avance del proyecto final"** (28–29 oct), para la entrega del 30 de octubre (DT-130), con 3 subtareas: fotos y capturas (DT-132, 28 oct), documento o presentación (DT-133, 28–29 oct) y revisar y ensayar (DT-134, 29 oct).

### Carcasa adelantada — 2026-10-13
- Como las bases ya se imprimieron y corrigieron, a pedido del usuario se adelantó el cronograma de la carcasa (DT-3 ahora va del **19 de octubre al 7 de noviembre**, antes hasta el 13). Las impresiones solo se hacen entre semana, porque la universidad no abre en domingo:
  - DT-55 Diseño de la carcasa: **19–22 oct** (acomodo 19–20, cuerpo y tapa 20–21, aberturas 21–22).
  - DT-56 Primera impresión: **23–27 oct** (imprimir el **viernes 23** en la noche, armar 24–26, lista de correcciones 26–27). Así el prototipo 1 llega al avance del 30 de octubre.
  - DT-57 Ajustes y segunda impresión: **31 oct – 4 nov** (corregir 31 oct – 1 nov, imprimir el lunes 2, probar 3–4).
  - DT-58 Carcasa final: **5–7 nov** (PTFE e impresión final el jueves 5, armado el 6, margen el sábado 7).
- DT-53 y DT-54 (preparación y bases) conservan sus fechas.

### Pendientes menores fuera de Jira — 2026-10-13
- Por decisión del usuario, los pendientes menores (base del botón e interruptor, "barra" de la XIAO, cables y termofit, soldar para las pruebas, pruebas con la ESP32-C6 prestada, nRF Connect) **no se agregan a Jira**: se llevan en la lista de pendientes de `ESTADO_PROYECTO.md`.

### Tareas renombradas por el cambio a VS Code — 2026-10-13
- **DT-82** → "1. Guía de programación (VS Code + PlatformIO) y diagrama de conexiones" y **DT-95** → "Instalar VS Code + PlatformIO y probar la placa con un programa de ejemplo" (fechas sin cambiar).

### Programa del sensor en curso — 2026-10-13
- **DT-96** "Leer el índice UV del sensor LTR390" → **En curso** (programa de prueba listo; fechas sin cambiar).

### Diagrama terminado — 2026-10-13
- **DT-94** "Diagrama de conexiones (XIAO ESP32C3)" → **Finalizada**; **DT-97** "Cálculo de la dosis igual que en la app" → **En curso** (falta correr las pruebas en la placa). Fechas sin cambiar.

### Programa del dispositivo en curso — 2026-10-13
- **En curso** (fechas sin cambiar): DT-83 y DT-84 con sus subtareas DT-98 (pantalla), DT-99 (alarma corta), DT-100 (botón), DT-101 (dormir), y DT-103 (guardar el perfil en la placa).

### Bluetooth de la placa en curso — 2026-10-13
- **En curso** (fechas sin cambiar): DT-85 "Bluetooth en la placa" y DT-102 "Canales Configuración, Estado y Órdenes".

### App conectada al dispositivo en curso — 2026-10-13
- **En curso** (fechas sin cambiar): DT-86 "App: conectar el dispositivo" con DT-105 (botón Conectar), DT-106 (datos de la placa y perfil) y DT-107 (botón sincronizado, Silenciar y Dormir). Falta probar con la placa real (DT-108).

### Jira al día con lo que ya se hizo — 2026-10-20
- **Finalizadas** (fechas sin cambiar): DT-82 y DT-95 (herramientas instaladas y programa cargado en la XIAO), DT-60 (piezas reales medidas el 14 de octubre), DT-73 (prototipo 1 de la carcasa impreso), DT-102 y DT-104 (canales Bluetooth probados con la XIAO), DT-105, DT-106 y DT-107 (conectar desde la app, perfil y órdenes en los dos sentidos).
- **En curso:** DT-1 y DT-5 (probar componentes), DT-55 con DT-70, DT-71 y DT-72 (diseño de la carcasa: faltan batería y buzzer), DT-56 y DT-75 (correcciones del prototipo 1) y DT-108 (falta probar en computadora y en Bluefy).
