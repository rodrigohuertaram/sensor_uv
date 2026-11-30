// Version para Android (e iPhone): Bluetooth de bajo consumo con el paquete flutter_blue_plus.
// Hace lo mismo que la version web (funciones sensorUvBle* de web/index.html): busca el
// servicio del dispositivo, se conecta, escucha los canales Estado y Ordenes y, si se pierde la
// conexion sin que la persona la cierre, intenta reconectar cada 5 s durante 1 minuto.
// En lugar de la lista del navegador, se conecta al Solaris Shield mas cercano que encuentre.

import 'dart:async';
import 'dart:convert';

import 'package:flutter_blue_plus/flutter_blue_plus.dart';

import 'dispositivo.dart';

// Los mismos UUID que la placa (dispositivo/lib/Protocolo) y que web/index.html
final Guid _servicio = Guid('5e6c0001-7a3b-4c2d-9f10-53e05a7b1c01');
final Guid _canalConfig = Guid('5e6c0002-7a3b-4c2d-9f10-53e05a7b1c01');
final Guid _canalEstado = Guid('5e6c0003-7a3b-4c2d-9f10-53e05a7b1c01');
final Guid _canalOrdenes = Guid('5e6c0004-7a3b-4c2d-9f10-53e05a7b1c01');

BluetoothDevice? _dispositivo;
BluetoothCharacteristic? _config;
BluetoothCharacteristic? _ordenes;
bool _porLaPersona = false;
bool _conectado = false;
bool _reconectando = false;
void Function(String texto)? _alEstado;
void Function(String orden)? _alOrden;
void Function(String conexion)? _alCambio;
StreamSubscription<BluetoothConnectionState>? _vigilaConexion;
StreamSubscription<List<int>>? _escuchaEstado;
StreamSubscription<List<int>>? _escuchaOrdenes;

bool puedeUsarBluetooth() => true;

// Busca el Solaris Shield mas cercano (hasta 8 s) y se conecta.
// Devuelve el nombre del dispositivo. `alCambioConexion` recibe "reconectando",
// "conectado" o "desconectado".
Future<String> conectarDispositivo({
  required void Function(String texto) alEstado,
  required void Function(String orden) alOrden,
  required void Function(String conexion) alCambioConexion,
}) async {
  if (!await FlutterBluePlus.isSupported) {
    throw const ErrorBluetooth(
      'Este teléfono no tiene Bluetooth de bajo consumo.',
    );
  }
  await _encenderBluetooth();

  final encontrado = await _buscar();
  if (encontrado == null) {
    throw const ErrorBluetooth(
      'No se encontró ningún Solaris Shield. Revisa que esté encendido y '
      'cerca del teléfono, y que el Bluetooth esté activado.',
    );
  }

  await _cerrar(); // por si quedaba una conexion anterior
  _dispositivo = encontrado;
  _porLaPersona = false;
  _alEstado = alEstado;
  _alOrden = alOrden;
  _alCambio = alCambioConexion;
  try {
    await _abrirCanales();
  } catch (_) {
    _porLaPersona = true;
    await _cerrar();
    throw const ErrorBluetooth(
      'No se pudo conectar. Revisa que el dispositivo esté encendido y cerca, '
      'y que el Bluetooth del teléfono esté activado.',
    );
  }
  final nombre = encontrado.platformName;
  return nombre.isEmpty ? 'Solaris Shield' : nombre;
}

Future<void> enviarConfiguracion(String texto) async {
  try {
    await _config?.write(utf8.encode(texto));
  } catch (_) {
    // Si se perdio la conexion, se vuelve a enviar al reconectar
  }
}

Future<void> enviarOrden(String orden) async {
  try {
    await _ordenes?.write(utf8.encode(orden));
  } catch (_) {}
}

void desconectarDispositivo() {
  _porLaPersona = true;
  final d = _dispositivo;
  if (d != null && _conectado) {
    d.disconnect().catchError((_) {}); // el vigilante avisa "desconectado"
  } else {
    _cerrar();
    _alCambio?.call('desconectado');
  }
}

// ---------- Por dentro ----------

Future<void> _encenderBluetooth() async {
  if (FlutterBluePlus.adapterStateNow == BluetoothAdapterState.on) return;
  try {
    await FlutterBluePlus.turnOn(timeout: 15); // Android pregunta si se activa
  } catch (_) {}
  try {
    await FlutterBluePlus.adapterState
        .where((s) => s == BluetoothAdapterState.on)
        .first
        .timeout(const Duration(seconds: 5));
  } catch (_) {
    throw const ErrorBluetooth(
      'Activa el Bluetooth del teléfono e inténtalo de nuevo.',
    );
  }
}

// Busca dispositivos con el servicio de Solaris Shield. En cuanto aparece uno espera un
// momento por si hay otro mas cerca, y se queda con el de mejor señal.
Future<BluetoothDevice?> _buscar() async {
  ScanResult? mejor;
  final listo = Completer<void>();
  Timer? espera;
  final escucha = FlutterBluePlus.onScanResults.listen((resultados) {
    for (final r in resultados) {
      if (mejor == null || r.rssi > mejor!.rssi) mejor = r;
    }
    if (mejor != null) {
      espera ??= Timer(const Duration(milliseconds: 1500), () {
        if (!listo.isCompleted) listo.complete();
      });
    }
  });
  try {
    await FlutterBluePlus.startScan(
      withServices: [_servicio],
      timeout: const Duration(seconds: 8),
    );
    await Future.any([
      listo.future,
      FlutterBluePlus.isScanning.where((buscando) => !buscando).first,
    ]);
  } catch (_) {
    // sin permiso de Bluetooth o el telefono no pudo buscar
    throw const ErrorBluetooth(
      'No se pudo buscar el dispositivo. Revisa que la app tenga permiso de '
      '"Dispositivos cercanos" y que el Bluetooth esté activado.',
    );
  } finally {
    espera?.cancel();
    await escucha.cancel();
    await FlutterBluePlus.stopScan().catchError((_) {});
  }
  return mejor?.device;
}

Future<void> _abrirCanales() async {
  final d = _dispositivo!;
  await d.connect(timeout: const Duration(seconds: 15)); // pide MTU 512: el Estado mide ~45 bytes
  final servicios = await d.discoverServices();
  final servicio = servicios.firstWhere((s) => s.uuid == _servicio);
  BluetoothCharacteristic canal(Guid id) =>
      servicio.characteristics.firstWhere((c) => c.uuid == id);
  _config = canal(_canalConfig);
  _ordenes = canal(_canalOrdenes);
  final estado = canal(_canalEstado);

  await _escuchaEstado?.cancel();
  _escuchaEstado = estado.onValueReceived.listen(
    (v) => _alEstado?.call(utf8.decode(v, allowMalformed: true)),
  );
  d.cancelWhenDisconnected(_escuchaEstado!);
  await estado.setNotifyValue(true);

  await _escuchaOrdenes?.cancel();
  _escuchaOrdenes = _ordenes!.onValueReceived.listen(
    (v) => _alOrden?.call(utf8.decode(v, allowMalformed: true)),
  );
  d.cancelWhenDisconnected(_escuchaOrdenes!);
  await _ordenes!.setNotifyValue(true);

  _conectado = true;
  await _vigilaConexion?.cancel();
  _vigilaConexion = d.connectionState.listen((s) {
    if (s == BluetoothConnectionState.disconnected && _conectado) {
      _conectado = false;
      _alPerderConexion();
    }
  });
}

Future<void> _alPerderConexion() async {
  _config = null;
  _ordenes = null;
  if (_porLaPersona || _dispositivo == null) {
    await _cerrar();
    _alCambio?.call('desconectado');
    return;
  }
  if (_reconectando) return;
  _reconectando = true;
  _alCambio?.call('reconectando');
  for (var intento = 0; intento < 12; intento++) {
    await Future<void>.delayed(const Duration(seconds: 5));
    if (_porLaPersona) break;
    try {
      await _abrirCanales();
      _reconectando = false;
      _alCambio?.call('conectado');
      return;
    } catch (_) {}
  }
  _reconectando = false;
  await _cerrar();
  _alCambio?.call('desconectado');
}

Future<void> _cerrar() async {
  _conectado = false;
  _config = null;
  _ordenes = null;
  await _vigilaConexion?.cancel();
  _vigilaConexion = null;
  await _escuchaEstado?.cancel();
  await _escuchaOrdenes?.cancel();
  _escuchaEstado = null;
  _escuchaOrdenes = null;
}
