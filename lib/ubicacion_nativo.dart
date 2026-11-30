// Version para Android (e iPhone): ubicacion aproximada con el paquete geolocator.
// Pide permiso de ubicacion aproximada; la ubicacion se redondea en el modelo y no se guarda.

import 'package:geolocator/geolocator.dart';

import 'ubicacion.dart';

Future<({double latitud, double longitud})> obtenerUbicacion() async {
  try {
    if (!await Geolocator.isLocationServiceEnabled()) {
      throw const ErrorUbicacion(
        'La ubicación del teléfono está apagada. Actívala e inténtalo de nuevo.',
      );
    }
    var permiso = await Geolocator.checkPermission();
    if (permiso == LocationPermission.denied) {
      permiso = await Geolocator.requestPermission();
    }
    if (permiso == LocationPermission.denied ||
        permiso == LocationPermission.deniedForever) {
      throw const ErrorUbicacion(
        'No diste permiso para usar tu ubicación. Puedes activarlo en la '
        'configuración del teléfono (Aplicaciones → Solaris Shield → Permisos).',
      );
    }
    final posicion = await Geolocator.getCurrentPosition(
      locationSettings: const LocationSettings(
        accuracy: LocationAccuracy.low,
        timeLimit: Duration(seconds: 20),
      ),
    );
    return (latitud: posicion.latitude, longitud: posicion.longitude);
  } on ErrorUbicacion {
    rethrow;
  } catch (_) {
    throw const ErrorUbicacion(
      'No se pudo obtener tu ubicación. Revisa que esté activada e '
      'inténtalo de nuevo.',
    );
  }
}
