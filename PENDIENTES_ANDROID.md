# Pendientes para la app nativa de Android — Solaris Shield

La app instalada desde Chrome ("Agregar a inicio") es la misma que la página web y recibe
todos los cambios automáticamente. Esta lista es para la **app nativa de Android** (APK):
aquí se anota todo lo que en la versión web funciona gracias al navegador y que en la app
nativa hay que hacer de otra forma.

**Estado (2026-11-30):** primera versión del APK hecha, **igual que la app web**. Se compila sola
en GitHub Actions (`.github/workflows/compilar-apk.yml`) y se descarga en la página de Releases del
repositorio (etiqueta `android`): https://github.com/rodrigohuertaram/sensor_uv/releases/download/android/SolarisShield.apk . **Falta probarla en un celular** (marcado abajo con "falta probar").
Lo que sigue sin hacer es lo que la web tampoco hace: funcionar con la app cerrada o la pantalla apagada.

Lo más reciente va arriba. Cada punto indica la fecha en que se anotó.

---

## Firma del APK *(anotado 2026-11-30)*
- [x] Llave de Solaris Shield creada el 2026-11-30 (a nombre de "Solaris Shield, MX", válida 27 años, alias `solaris`). Está en `C:/Innovacion_Frugal/firma/` (fuera del proyecto y de GitHub), con copia de respaldo en el Drive del usuario. En la computadora la usa `android/key.properties` (no se sube a GitHub).
- [ ] Pegar en GitHub los 3 "secrets" (`LLAVE_ALIAS`, `LLAVE_CLAVE`, `LLAVE_BASE64`) siguiendo `C:/Innovacion_Frugal/firma/PARA_GITHUB.txt`. Mientras no estén, el APK de GitHub se sigue firmando con la llave de prueba.
- [ ] Al instalar el primer APK firmado con la llave, desinstalar antes el de prueba (una sola vez).

## Forma de distribución *(anotado 2026-10-07)*
- [x] **APK gratis, sin Play Store** (la Play Store cuesta 25 USD y requiere revisión; queda como mejora a futuro). Hecho 2026-11-30.
- [x] Explicar cómo instalarlo: la página de descarga dice que se abre el archivo en el celular y se permite instalar apps de esa fuente (2026-11-30).

## Funcionar en segundo plano *(anotado 2026-10-05)*
En la web, Chrome congela la app en segundo plano o con la pantalla apagada. Como solución
parcial, la versión web: recuerda "UV de tu zona", actualiza el clima al volver si pasaron
15 minutos, cuenta el tiempo real que pasó y ofrece "Mantener la pantalla encendida".
La primera versión del APK hace lo mismo que la web. Falta hacerlo de verdad:
- [ ] Actualizar la ubicación y el clima cada 15 minutos aunque la app esté en segundo plano o la pantalla apagada (servicio en primer plano con notificación fija, como hacen las apps de ejercicio).
- [x] "Mantener la pantalla encendida" con el paquete `wakelock_plus` (`lib/pantalla_nativo.dart`, 2026-11-30; falta probar).
- [x] Guardar las preferencias ("UV de tu zona", pantalla encendida) en el teléfono (2026-11-30, con el guardado de datos; falta probar).

## Ubicación y clima *(anotado 2026-10-05)*
- [x] Ubicación con el paquete `geolocator` (`lib/ubicacion_nativo.dart`, 2026-11-30; falta probar).
- [x] Permiso de ubicación aproximada (`ACCESS_COARSE_LOCATION`); si se niega, la app dice cómo activarlo (2026-11-30).
- [x] Permiso de internet (`INTERNET`) para consultar Open-Meteo (2026-11-30).
- [ ] Actualizar la ubicación y el clima también con la app en segundo plano (en la web se pausa cuando la pantalla se apaga).
- [x] Recordar si el usuario activó "Usar el índice UV de tu zona" al volver a abrir la app (2026-11-30, con el guardado de datos).

## Guardado de datos *(anotado 2026-10-05)*
- [x] Perfiles y preferencias guardados en el teléfono con `shared_preferences` (`lib/almacen_nativo.dart`, 2026-11-30; se cargan al abrir la app; falta probar).

## Avisos en segundo plano *(anotado 2026-10-04)*
- [ ] Seguir contando la exposición al sol con la pantalla apagada (servicio en primer plano). Con el dispositivo conectado no hace tanta falta: la placa cuenta y avisa sola.
- [ ] Notificaciones de "Hora de reaplicar" aunque la app esté cerrada.

## Conexión con el dispositivo *(anotado 2026-10-04)*
- [x] Bluetooth de bajo consumo con `flutter_blue_plus` (`lib/dispositivo_nativo.dart`, 2026-11-30): mismas funciones y mismo formato (`lib/protocolo.dart`) que la web. En lugar de la lista del navegador, busca y se conecta al Solaris Shield más cercano. Permisos `BLUETOOTH_SCAN` y `BLUETOOTH_CONNECT` (y ubicación en Android 11 o más viejo). Falta probar con la placa.
- [x] Reconectar sola si se pierde la conexión (cada 5 s durante 1 minuto, como la web). [ ] Mantener la conexión con la pantalla apagada (necesita el servicio en primer plano).
- [x] Botón "Ya me reapliqué" en ambos sentidos, "Silenciar", "Dormir dispositivo" y envío del perfil al cambiarlo: es el mismo código de la app (`lib/modelo.dart`) que en la web (2026-11-30; falta probar).

## Apariencia e instalación *(anotado 2026-10-05)*
- [x] Icono de la app con el logo (icono normal y adaptable de Android 8+) y pantalla de carga azul marino con el logo, como la web (2026-11-30).
- [x] Nombre visible "Solaris Shield" en el teléfono (`android:label` cambiado el 2026-10-29).
- [x] Compilar el APK en GitHub Actions y publicarlo para descargar (2026-11-30).
- [x] Identificador de la app: `io.github.rodrigohuertaram.solarisshield` (antes `com.example.sensor_uv`; no cambiarlo, Android la vería como otra app).

## Ya funciona igual en la app nativa (no requiere trabajo)
- Diseño adaptable, colores y logo dentro de la app.
- Aviso médico, pantalla de bienvenida, test de tipo de piel, ayuda del FPS y selector de lugar y cielo.
- El botón "Instalar app" no sale en el APK (ya está instalada).
