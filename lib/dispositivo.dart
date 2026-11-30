// Conexión por Bluetooth con el dispositivo Solaris Shield.
// En web usa Web Bluetooth (Chrome en Android y computadora; Bluefy en iPhone).
// En la app de Android usa el paquete flutter_blue_plus (dispositivo_nativo.dart).

export 'dispositivo_nativo.dart'
    if (dart.library.js_interop) 'dispositivo_web.dart';

class ErrorBluetooth implements Exception {
  const ErrorBluetooth(this.mensaje, {this.cancelado = false});

  final String mensaje;
  final bool cancelado; // la persona cerró la lista sin elegir un dispositivo
}
