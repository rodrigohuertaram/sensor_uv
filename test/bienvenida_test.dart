// Pruebas de la bienvenida y de la pregunta 0 (tu nombre) del test de tipo de piel.

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:sensor_uv/almacen.dart';
import 'package:sensor_uv/bienvenida.dart';
import 'package:sensor_uv/modelo.dart';
import 'package:sensor_uv/test_piel.dart';

void main() {
  testWidgets(
    '"Llenar mi información ahora" abre el test con tu nombre primero',
    (tester) async {
      await tester.pumpWidget(const MaterialApp(home: PantallaBienvenida()));
      expect(find.text('Bienvenido a Solaris Shield'), findsOneWidget);
      expect(find.text('Lo lleno después'), findsOneWidget);

      await tester.tap(find.text('Llenar mi información ahora'));
      await tester.pumpAndSettle();
      expect(find.text('Pregunta 0 · Tu nombre'), findsOneWidget);
      expect(find.text('¿Cómo te llamas?'), findsOneWidget);
      expect(leerDato('bienvenidaVista'), 'si'); // ya no vuelve a salir
    },
  );

  testWidgets('La pregunta 0 guarda tu nombre y luego sigue la pregunta 1', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(home: PantallaTestPiel(pedirNombre: true)),
    );

    // Sin nombre no avanza
    await tester.enterText(find.byType(TextField), '   ');
    await tester.tap(find.text('Siguiente'));
    await tester.pumpAndSettle();
    expect(find.text('Escribe un nombre'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'Ana');
    await tester.tap(find.text('Siguiente'));
    await tester.pumpAndSettle();
    expect(find.text('Pregunta 1 de 6'), findsOneWidget);
    expect(modelo.perfilActivo.nombre, 'Ana');

    // Desde la pregunta 1 se puede regresar al nombre
    await tester.tap(find.text('Anterior'));
    await tester.pumpAndSettle();
    expect(find.text('Pregunta 0 · Tu nombre'), findsOneWidget);
  });
}
