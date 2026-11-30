// Mantener la pantalla encendida mientras la app esta abierta, para que siga
// actualizando el clima. En web usa el "Wake Lock" del navegador.

// En Android usa el paquete wakelock_plus.

export 'pantalla_nativo.dart' if (dart.library.js_interop) 'pantalla_web.dart';
