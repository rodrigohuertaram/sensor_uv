// Version para Android (e iPhone): guarda los datos en el telefono con shared_preferences.
// Los datos se cargan una vez al abrir la app (prepararAlmacen, en main.dart) y despues se
// leen al instante, igual que en la version web. Si no se prepararon (por ejemplo en las
// pruebas automaticas), solo se recuerdan mientras la app esta abierta.

import 'package:shared_preferences/shared_preferences.dart';

final Map<String, String> _datos = {};
SharedPreferences? _guardados;

// Mismo prefijo que en el navegador (sensorUv.), por si algun dia se comparan los datos
const String _prefijo = 'sensorUv.';

Future<void> prepararAlmacen() async {
  try {
    _guardados = await SharedPreferences.getInstance();
    for (final clave in _guardados!.getKeys()) {
      if (!clave.startsWith(_prefijo)) continue;
      final valor = _guardados!.getString(clave);
      if (valor != null) _datos[clave.substring(_prefijo.length)] = valor;
    }
  } catch (_) {
    _guardados = null; // sin almacenamiento: se queda en memoria
  }
}

String? leerDato(String clave) => _datos[clave];

void guardarDato(String clave, String valor) {
  _datos[clave] = valor;
  _guardados?.setString('$_prefijo$clave', valor);
}
