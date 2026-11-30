// Guarda datos pequenos en el dispositivo (por ejemplo, los perfiles del usuario).
// En web usa el almacenamiento del navegador; en Android, el del telefono (shared_preferences).

export 'almacen_nativo.dart' if (dart.library.js_interop) 'almacen_web.dart';
