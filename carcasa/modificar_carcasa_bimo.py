# Modificaciones a la carcasa BMO (Carcasa_BIMO.STEP del usuario) para la versión 2.
#
# Cómo correrlo (PowerShell, desde la carpeta del proyecto):
#   & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" carcasa\modificar_carcasa_bimo.py
#
# Lee el STEP original (no lo modifica) y guarda Carcasa_BIMO_v2.step / .stl junto a él.
# Ejes del modelo: X = ancho, Y = alto (patas en -Y, sensor en +Y), Z = profundidad
# (cara con la pantalla en +Z, tapa deslizable en -Z). Medidas en mm.

import os

import FreeCAD as App
import Part

ORIGINAL = (r"C:\Users\rodri\OneDrive\Documents\Rodrigo\Ibero\Semestres\Semestre_7"
            r"\Innovacion_Frugal\Proyecto_Final\Prototipo_Fisico\Carcasa\Carcasa_BIMO.STEP")
CARPETA = os.path.dirname(ORIGINAL)
V = App.Vector

# --- Medidas (cambiar aquí) ---
# Pantalla OLED (tipo 26 x 26 mm: agujeros de 2.0 a 22 x 22, vidrio de 24.74 x 16.90 x 1.42)
OLED_CENTRO = (0.0, 8.52)         # centro de los 4 agujeros (el mismo de los pernos originales)
OLED_SEPARACION = 22.0            # entre centros, en X y en Y
OLED_PERNO_D = 1.8                # agujero de 2.0 - 0.2
OLED_POSTE_D = 4.0
OLED_POSTE_ALTO = 1.8             # separa la placa de la pared para que el vidrio no choque
OLED_PCB = 1.2                    # grosor de la placa de la pantalla
PARED_FRONTAL_INTERIOR_Z = 13.8   # cara interior de la pared de la pantalla
PERNOS_VIEJOS = [(-11.05, 19.80), (11.05, 19.80), (-11.05, -2.76), (11.05, -2.76)]  # Ø2.75 a 22.10 × 22.56
PERNO_VIEJO_ALTO = 1.6

# USB-C de la XIAO en el piso, entre las patas
PISO_EXTERIOR_Y = -35.0
PISO_INTERIOR_Y = -29.95
USB_CENTRO_X = 0.0
USB_CENTRO_Z = -8.0
USB_ANCHO, USB_ALTO = 8.94, 3.26
HOLGURA = 0.3
REBAJE_ANCHO, REBAJE_ALTO = 12.4, 7.0   # para el plástico del cable (entre patas hay 13 mm)
PARED_QUE_QUEDA = 1.05                  # pared del piso que queda junto al conector

# Guías de la XIAO (sujetan las orillas junto al USB-C, en los pines de las esquinas que no se usan)
XIAO_ANCHO = 17.8
XIAO_PCB = 1.0
GUIA_ALTO = 3.5        # sobre el piso
GUIA_GROSOR_X = 3.0
GUIA_GROSOR_Z = 7.0
RANURA_HOLGURA = 0.2   # total en el grosor de la placa
RANURA_PROFUNDIDAD = 1.0

forma = Part.Shape()
forma.read(ORIGINAL)
solidos = sorted(forma.Solids, key=lambda s: s.Volume, reverse=True)
cuerpo, piezas_sueltas = solidos[0], solidos[1:]   # el cuerpo y las 2 piezas pequeñas de la cara


def cilindro_z(x, y, d, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0), V(0, 0, 1))


def caja(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def ovalo_y(cx, cz, ancho, alto, y0, y1):
    """Forma de USB-C (extremos redondos) a lo largo de Y."""
    r = alto / 2
    centro = caja(cx - ancho / 2 + r, cx + ancho / 2 - r, y0, y1, cz - r, cz + r)
    lados = [Part.makeCylinder(r, y1 - y0, V(cx + s * (ancho / 2 - r), y0, cz), V(0, 1, 0)) for s in (-1, 1)]
    return centro.fuse(lados)


zp = PARED_FRONTAL_INTERIOR_Z

# 1. Pantalla: quitar pernos viejos, poner postes + pernos nuevos.
for (x, y) in PERNOS_VIEJOS:
    cuerpo = cuerpo.cut(cilindro_z(x, y, 3.4, zp - PERNO_VIEJO_ALTO - 0.3, zp))
cx, cy = OLED_CENTRO
h = OLED_SEPARACION / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = cx + sx * h, cy + sy * h
        poste = cilindro_z(x, y, OLED_POSTE_D, zp - OLED_POSTE_ALTO, zp + 0.01)
        perno = cilindro_z(x, y, OLED_PERNO_D, zp - OLED_POSTE_ALTO - OLED_PCB - 0.2, zp - OLED_POSTE_ALTO + 0.01)
        cuerpo = cuerpo.fuse([poste, perno])

# 2. USB-C en el piso.
y_pared = PISO_EXTERIOR_Y + (PISO_INTERIOR_Y - PISO_EXTERIOR_Y - PARED_QUE_QUEDA)
rebaje = caja(USB_CENTRO_X - REBAJE_ANCHO / 2, USB_CENTRO_X + REBAJE_ANCHO / 2,
              PISO_EXTERIOR_Y - 1, y_pared, USB_CENTRO_Z - REBAJE_ALTO / 2, USB_CENTRO_Z + REBAJE_ALTO / 2)
hueco = ovalo_y(USB_CENTRO_X, USB_CENTRO_Z, USB_ANCHO + 2 * HOLGURA, USB_ALTO + 2 * HOLGURA,
                y_pared - 0.5, PISO_INTERIOR_Y + 0.5)
cuerpo = cuerpo.cut(rebaje).cut(hueco)

# 3. Guías de la XIAO. El conector va en la cara de arriba de la placa (hacia la pantalla).
placa_arriba_z = USB_CENTRO_Z - USB_ALTO / 2
placa_abajo_z = placa_arriba_z - XIAO_PCB
borde = XIAO_ANCHO / 2 + RANURA_HOLGURA / 2
for s in (-1, 1):
    x_in = s * (borde - RANURA_PROFUNDIDAD)
    x_out = s * (borde - RANURA_PROFUNDIDAD + GUIA_GROSOR_X)
    zc = (placa_arriba_z + placa_abajo_z) / 2
    guia = caja(min(x_in, x_out), max(x_in, x_out), PISO_INTERIOR_Y - 0.5, PISO_INTERIOR_Y + GUIA_ALTO,
                zc - GUIA_GROSOR_Z / 2, zc + GUIA_GROSOR_Z / 2)
    # Ranura: desde la cara interior de la guía hasta la orilla de la placa (1 mm de profundidad).
    x_a, x_b = x_in - s * 0.1, s * borde
    ranura = caja(min(x_a, x_b), max(x_a, x_b), PISO_INTERIOR_Y, PISO_INTERIOR_Y + GUIA_ALTO + 1,
                  placa_abajo_z - RANURA_HOLGURA / 2, placa_arriba_z + RANURA_HOLGURA / 2)
    cuerpo = cuerpo.fuse(guia.cut(ranura))

cuerpo = cuerpo.removeSplitter()
if not cuerpo.isValid() or len(cuerpo.Solids) != 1:
    raise RuntimeError("La carcasa modificada no quedó como una sola pieza válida.")

final = Part.makeCompound([cuerpo] + piezas_sueltas)
final.exportStep(os.path.join(CARPETA, "Carcasa_BIMO_v2.step"))
final.exportStl(os.path.join(CARPETA, "Carcasa_BIMO_v2.stl"))
print("Listo:", os.path.join(CARPETA, "Carcasa_BIMO_v2.step"), "volumen", round(cuerpo.Volume, 1))
