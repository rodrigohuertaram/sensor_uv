// Pantalla de bienvenida (2026-10-30): la primera vez que se abre la app, despues del aviso
// medico, pregunta si quieres llenar tu informacion del tipo de piel ahora (con tu nombre
// como pregunta 0) o despues. Solo sale una vez; el test sigue en "Mi perfil".

import 'package:flutter/material.dart';

import 'almacen.dart';
import 'test_piel.dart';

const String _claveBienvenida = 'bienvenidaVista';

Future<void> mostrarBienvenidaSiHaceFalta(BuildContext context) async {
  if (leerDato(_claveBienvenida) == 'si') return;
  await Navigator.of(context).push(
    MaterialPageRoute<void>(
      fullscreenDialog: true,
      builder: (_) => const PantallaBienvenida(),
    ),
  );
}

class PantallaBienvenida extends StatelessWidget {
  const PantallaBienvenida({super.key});

  void _llenarAhora(BuildContext context) {
    guardarDato(_claveBienvenida, 'si');
    Navigator.of(context).pushReplacement(
      MaterialPageRoute<void>(
        builder: (_) => const PantallaTestPiel(pedirNombre: true),
      ),
    );
  }

  void _despues(BuildContext context) {
    guardarDato(_claveBienvenida, 'si');
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final tema = Theme.of(context);
    return PopScope(
      canPop: false, // hay que elegir una de las dos opciones
      child: Scaffold(
        body: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(28),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 480),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Image.asset('assets/logo.png', width: 96, height: 96),
                    const SizedBox(height: 20),
                    Text(
                      'Bienvenido a Solaris Shield',
                      textAlign: TextAlign.center,
                      style: tema.textTheme.headlineSmall,
                    ),
                    const SizedBox(height: 12),
                    Text(
                      'Para avisarte a tiempo cuándo reaplicar bloqueador, '
                      'necesito saber tu nombre y tu tipo de piel. Son 6 '
                      'preguntas rápidas (alrededor de 1 minuto).',
                      textAlign: TextAlign.center,
                      style: tema.textTheme.bodyLarge,
                    ),
                    const SizedBox(height: 28),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: () => _llenarAhora(context),
                        icon: const Icon(Icons.edit_note),
                        label: const Padding(
                          padding: EdgeInsets.symmetric(vertical: 12),
                          child: Text(
                            'Llenar mi información ahora',
                            style: TextStyle(fontSize: 16),
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                    SizedBox(
                      width: double.infinity,
                      child: TextButton(
                        onPressed: () => _despues(context),
                        child: const Padding(
                          padding: EdgeInsets.symmetric(vertical: 10),
                          child: Text('Lo lleno después'),
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'Puedes hacerlo cuando quieras desde "Mi perfil".',
                      textAlign: TextAlign.center,
                      style: tema.textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
