// Version para Android (e iPhone): mantener la pantalla encendida con el paquete wakelock_plus.

import 'package:wakelock_plus/wakelock_plus.dart';

bool puedeMantenerPantalla() => true;

void mantenerPantallaEncendida(bool activar) {
  WakelockPlus.toggle(enable: activar).catchError((_) {});
}
