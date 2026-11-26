# Modificaciones a la carcasa BMO (Carcasa_BIMO.STEP del usuario).
#
# Cómo correrlo (PowerShell, desde la carpeta del proyecto):
#   & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" carcasa\modificar_carcasa_bimo.py
#
# Lee el STEP original (no lo modifica) y guarda junto a él:
#   Carcasa_BIMO_v3.step / .stl      la carcasa modificada
#   Soporte_XIAO.step / .stl         soporte de la XIAO (entra a presión en el piso)
#   Retenedor_Bateria.step / .stl    retenedor de la batería (entra a presión en el piso)
#   Tapa_Trasera.step / .stl         tapa de atrás (entra deslizándose desde arriba, 1 tornillo M2)
# Las piezas sueltas se guardan acostadas, listas para imprimir.
#
# Ejes del modelo: X = ancho (batería en -X), Y = alto (patas en -Y, sensor en +Y),
# Z = profundidad (pantalla en +Z, tapa deslizable en -Z). Medidas en mm.

import os

import FreeCAD as App
import Part

ORIGINAL = (r"C:\Users\rodri\OneDrive\Documents\Rodrigo\Ibero\Semestres\Semestre_7"
            r"\Innovacion_Frugal\Proyecto_Final\Prototipo_Fisico\Carcasa\Carcasa_BIMO.STEP")
CARPETA = os.path.dirname(ORIGINAL)
V = App.Vector

# ---------------- Medidas (cambiar aquí) ----------------
HOLGURA = 0.3            # alrededor de las piezas que entran en un hueco
PRESION = 0.05           # por lado, para las lengüetas que entran a presión en el piso
PISO_EXTERIOR_Y = -35.0
PISO_INTERIOR_Y = -29.95

# Pantalla OLED (tipo 26 x 26: agujeros de 2.0 a 22 x 22; vidrio de 24.74 x 16.90 x 1.42 que va
# de 6.05 a 22.95 mm desde la orilla de los pines). Los pines quedan arriba (lado del sensor).
OLED_CENTRO = (0.0, 8.52)
OLED_SEPARACION = 22.0
OLED_PCB_LADO = 26.0
OLED_PERNO_D = 1.8
OLED_PERNO_LARGO = 2.0   # atraviesa la placa (1.2) y sobra un poco
VIDRIO_ANCHO = 24.74
VIDRIO_DESDE_PINES = (6.05, 22.95)
VIDRIO_GROSOR = 1.42
PARED_FRONTAL_INTERIOR_Z = 13.8
PERNOS_VIEJOS = [(-11.05, 19.80), (11.05, 19.80), (-11.05, -2.76), (11.05, -2.76)]  # Ø2.75
PERNO_VIEJO_ALTO = 1.6

# XIAO parada, con el USB-C hacia abajo (entre las patas). La placa queda en el plano Y-Z:
# componentes hacia +X, cara de abajo (BAT+ y BAT-) hacia la batería (-X).
XIAO_LARGO, XIAO_ANCHO, XIAO_PCB = 21.0, 17.8, 1.0
USB_ANCHO, USB_ALTO = 8.94, 3.26
USB_CENTRO_X = 0.0
USB_CENTRO_Z = -3.0
REBAJE_X, REBAJE_Z = 7.0, 12.4    # para el plástico del cable (entre las patas hay 13 mm)
PARED_QUE_QUEDA = 1.05            # del piso, junto al conector
SOPORTE_PATAS = 3.0               # espacio detrás de la placa para soldar BAT+ y BAT-
SOPORTE_PLACA = 1.5
SOPORTE_ESQUINA = 2.5             # tamaño de las patas y los canales (solo en los pines de las esquinas)
CANAL_PARED = 1.2
CEJA = 0.6                        # cuánto cubre el canal la cara de la placa (pines de esquina sin usar)
CEJA_GROSOR = 0.8
TOPE_GROSOR = 1.5
LENGUETA_ALTO = 1.5
LENGUETA_GROSOR = 1.0

# Batería parada junto a la pared izquierda, en el hueco del piso.
# Medidas de la batería: cambiarlas por las medidas reales (calibrador) para que no tenga juego.
BATERIA_GROSOR = 10.0
BATERIA_ANCHO = 30.0
BATERIA_LARGO = 50.0              # algunas 103050 miden hasta 52–55
BATERIA_JUEGO = 0.15              # espacio libre por dirección
PARED_IZQ_X = -22.98
BOLSILLO_FONDO_Y = -32.98
BOLSILLO_ORIGINAL = ((-22.98, -13.0), (-19.14, 13.86))   # x, z del hueco del piso original (33 mm de largo)
BOLSILLO_X_DER = PARED_IZQ_X + BATERIA_GROSOR + BATERIA_JUEGO
BOLSILLO_Z = (-19.14, -19.14 + BATERIA_ANCHO + BATERIA_JUEGO)   # atrás pasa el riel de la tapa
RETEN_X = (BOLSILLO_X_DER, BOLSILLO_X_DER + 1.5)          # la placa del retenedor toca la batería
RETEN_Z = (-19.0, 7.0)            # no llega a la pantalla
RETEN_LENGUETA_X = (RETEN_X[1] - 0.8, RETEN_X[1])
PESTANAS_Z = [(-19.0, -14.0), (2.0, 7.0)]   # sobre la batería; el cable sale por en medio
PESTANA_GROSOR = 1.5
LABIO_ALTO = 3.0                  # cuánto baja la pestaña por delante de la batería
LABIO_GROSOR = 1.0
LABIO_X_MAX = -13.2               # la placa de la OLED empieza en x = -13

# Tapa trasera: entra deslizándose desde arriba por la abertura de la pared de atrás.
ABERTURA_X = 15.0                 # la abertura va de x = -15 a +15
ABERTURA_FONDO_Y = -28.0          # donde se apoya la tapa
TECHO_Y = 35.0
PARED_ATRAS_Z = (-23.85, -19.8)   # grosor de la pared de atrás (la tapa queda al ras por fuera)
# Arriba, por dentro, la ranura del techo se ensancha: de x = -22 a +23, y del lado izquierdo
# (x de -22 a -20) es menos profunda (empieza en z = -18.99).
RANURA_T_X = (-22.0, 23.0)
RANURA_T_ESCALON = (-20.0, -18.99)
RANURA_T_Z_FIN = -15.85
TAPA_HOLGURA = 0.2
CEJA_T_ALTO = 11.0                # ceja en "T" de y = 24 a 35 (queda arriba de la batería)
PESTANA_TAPA = (5.0, 5.0, 1.5)    # medio ancho, alto y grosor de la pestaña del tornillo (abajo, por fuera)
TORNILLO_Y = -30.5
TORNILLO_PASO_D = 2.4             # agujero en la tapa para un tornillo M2
TORNILLO_GUIA_D = 1.7             # agujero en la carcasa donde el M2 hace su rosca
TORNILLO_LARGO = 6.0


def caja(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), V(min(x0, x1), min(y0, y1), min(z0, z1)))


def cilindro_z(x, y, d, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0), V(0, 0, 1))


def ovalo_vertical(cx, cz, ancho_x, largo_z, y0, y1):
    """Hueco del USB-C con extremos redondos, largo en Z, a lo largo de Y."""
    r = ancho_x / 2
    centro = caja(cx - r, cx + r, y0, y1, cz - largo_z / 2 + r, cz + largo_z / 2 - r)
    puntas = [Part.makeCylinder(r, y1 - y0, V(cx, y0, cz + s * (largo_z / 2 - r)), V(0, 1, 0)) for s in (-1, 1)]
    return centro.fuse(puntas)


def guardar(forma, nombre):
    forma.exportStep(os.path.join(CARPETA, nombre + ".step"))
    forma.exportStl(os.path.join(CARPETA, nombre + ".stl"))


def acostar(forma, angulo_y):
    """Gira la pieza para imprimirla acostada y la apoya en z = 0."""
    f = forma.copy()
    f.rotate(V(0, 0, 0), V(0, 1, 0), angulo_y)
    b = f.BoundBox
    f.translate(V(-b.XMin, -b.YMin, -b.ZMin))
    return f


forma = Part.Shape()
forma.read(ORIGINAL)
solidos = sorted(forma.Solids, key=lambda s: s.Volume, reverse=True)
cuerpo, piezas_sueltas = solidos[0], solidos[1:]   # el cuerpo y las 2 piezas pequeñas de la cara

# ---------- 1. Pantalla: pernos directo en la pared y hueco para el vidrio ----------
# La placa se apoya directo en la pared; el vidrio entra en un hueco por dentro de la ventana.
zp = PARED_FRONTAL_INTERIOR_Z
for (x, y) in PERNOS_VIEJOS:
    cuerpo = cuerpo.cut(cilindro_z(x, y, 3.4, zp - PERNO_VIEJO_ALTO - 0.3, zp))
cx, cy = OLED_CENTRO
h = OLED_SEPARACION / 2
v_y0 = cy + OLED_PCB_LADO / 2 - VIDRIO_DESDE_PINES[1] - HOLGURA   # pines arriba: el vidrio queda abajo
v_y1 = cy + OLED_PCB_LADO / 2 - VIDRIO_DESDE_PINES[0] + HOLGURA
v_x = VIDRIO_ANCHO / 2 + HOLGURA
cuerpo = cuerpo.cut(caja(cx - v_x, cx + v_x, v_y0, v_y1, zp - 0.01, zp + VIDRIO_GROSOR + 0.1))
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = cx + sx * h, cy + sy * h
        cuerpo = cuerpo.fuse(cilindro_z(x, y, OLED_PERNO_D, zp - OLED_PERNO_LARGO, zp + 0.3))

# ---------- 2. USB-C vertical en el piso, entre las patas ----------
y_pared = PISO_INTERIOR_Y - PARED_QUE_QUEDA
cuerpo = cuerpo.cut(caja(USB_CENTRO_X - REBAJE_X / 2, USB_CENTRO_X + REBAJE_X / 2, PISO_EXTERIOR_Y - 1, y_pared,
                         USB_CENTRO_Z - REBAJE_Z / 2, USB_CENTRO_Z + REBAJE_Z / 2))
cuerpo = cuerpo.cut(ovalo_vertical(USB_CENTRO_X, USB_CENTRO_Z, USB_ALTO + 2 * HOLGURA, USB_ANCHO + 2 * HOLGURA,
                                   y_pared - 0.5, PISO_INTERIOR_Y + 0.5))

# ---------- 3. Soporte de la XIAO (pieza aparte) ----------
cara_arriba_x = USB_CENTRO_X - USB_ALTO / 2          # el conector va sobre la cara de componentes
cara_abajo_x = cara_arriba_x - XIAO_PCB
patas_x = cara_abajo_x - SOPORTE_PATAS
placa_x = patas_x - SOPORTE_PLACA
y0 = PISO_INTERIOR_Y                                  # la orilla del USB-C se apoya en el piso
y1 = y0 + XIAO_LARGO
z_bordes = (USB_CENTRO_Z - XIAO_ANCHO / 2, USB_CENTRO_Z + XIAO_ANCHO / 2)
hz = 0.1                                              # holgura de la placa en los canales
z_ext = (z_bordes[0] - hz - CANAL_PARED, z_bordes[1] + hz + CANAL_PARED)

soporte = caja(placa_x, patas_x, y0, y1 + hz + TOPE_GROSOR, z_ext[0], z_ext[1])
# ventana para sacar los cables de BAT+ y BAT- hacia la batería
soporte = soporte.cut(caja(placa_x - 1, patas_x + 1, y0 + SOPORTE_ESQUINA, y1 - SOPORTE_ESQUINA,
                           z_bordes[0] + SOPORTE_ESQUINA, z_bordes[1] - SOPORTE_ESQUINA))
for (ya, yb) in [(y0, y0 + SOPORTE_ESQUINA), (y1 - SOPORTE_ESQUINA, y1)]:
    for lado in (0, 1):
        zb = z_bordes[lado]
        s = -1 if lado == 0 else 1
        # pata detrás de la esquina
        soporte = soporte.fuse(caja(patas_x - 0.01, cara_abajo_x, ya, yb, zb - s * SOPORTE_ESQUINA, zb + s * hz))
        # canal: pared al lado de la orilla + ceja sobre la cara (solo pines de esquina, sin usar)
        pared = caja(patas_x - 0.01, cara_arriba_x + 0.1 + CEJA_GROSOR, ya, yb, zb + s * hz, zb + s * (hz + CANAL_PARED))
        ceja = caja(cara_arriba_x + 0.1, cara_arriba_x + 0.1 + CEJA_GROSOR, ya, yb, zb - s * CEJA, zb + s * hz)
        soporte = soporte.fuse([pared, ceja])
# tope arriba: la placa entra desde abajo hasta chocar aquí (no tapa la cara de componentes)
soporte = soporte.fuse(caja(placa_x, cara_arriba_x, y1 + hz, y1 + hz + TOPE_GROSOR, z_ext[0], z_ext[1]))
# lengüeta que entra a presión en el piso
lx = (placa_x + 0.25, placa_x + 0.25 + LENGUETA_GROSOR)
lz = (z_ext[0] + 0.5, z_ext[1] - 0.5)
soporte = soporte.fuse(caja(lx[0], lx[1], y0 - LENGUETA_ALTO, y0 + 0.01, lz[0], lz[1])).removeSplitter()
cuerpo = cuerpo.cut(caja(lx[0] - PRESION, lx[1] + PRESION, y0 - LENGUETA_ALTO - 0.05, y0 + 0.05,
                         lz[0] - PRESION, lz[1] + PRESION))

# ---------- 4. Batería: hueco a la medida (sin juego) y retenedor (pieza aparte) ----------
# Rellenar el hueco original del piso y volver a cortarlo a la medida de la batería.
(bx0, bx1), (bz0, bz1) = BOLSILLO_ORIGINAL
cuerpo = cuerpo.fuse(caja(bx0 - 0.02, bx1 + 0.02, BOLSILLO_FONDO_Y - 0.02, PISO_INTERIOR_Y, bz0 - 0.02, bz1 + 0.02))
cuerpo = cuerpo.cut(caja(PARED_IZQ_X, BOLSILLO_X_DER, BOLSILLO_FONDO_Y, PISO_INTERIOR_Y + 0.05,
                         BOLSILLO_Z[0], BOLSILLO_Z[1]))
y_tapa = BOLSILLO_FONDO_Y + BATERIA_LARGO + 0.3
reten = caja(RETEN_X[0], RETEN_X[1], PISO_INTERIOR_Y, y_tapa + PESTANA_GROSOR, RETEN_Z[0], RETEN_Z[1])
for (za, zb) in PESTANAS_Z:
    reten = reten.fuse(caja(PARED_IZQ_X + 0.3, RETEN_X[1], y_tapa, y_tapa + PESTANA_GROSOR, za, zb))
# Pestaña que baja por delante de la orilla de arriba de la batería, para que no se incline hacia
# la pantalla. Solo del lado de la pared (x < -13.2), lejos de la placa de la OLED.
z_frente = BOLSILLO_Z[1]
reten = reten.fuse([caja(PARED_IZQ_X + 0.3, LABIO_X_MAX, y_tapa - LABIO_ALTO, y_tapa + PESTANA_GROSOR,
                         z_frente, z_frente + LABIO_GROSOR),
                    caja(PARED_IZQ_X + 0.3, LABIO_X_MAX, y_tapa, y_tapa + PESTANA_GROSOR,
                         PESTANAS_Z[1][1] - 0.01, z_frente + 0.01)])
reten = reten.fuse(caja(RETEN_LENGUETA_X[0], RETEN_LENGUETA_X[1], PISO_INTERIOR_Y - LENGUETA_ALTO,
                        PISO_INTERIOR_Y + 0.01, RETEN_Z[0] + 0.5, RETEN_Z[1] - 0.5)).removeSplitter()
cuerpo = cuerpo.cut(caja(RETEN_LENGUETA_X[0] - PRESION, RETEN_LENGUETA_X[1] + PRESION,
                         PISO_INTERIOR_Y - LENGUETA_ALTO - 0.05, PISO_INTERIOR_Y + 0.05,
                         RETEN_Z[0] + 0.5 - PRESION, RETEN_Z[1] - 0.5 + PRESION))

# ---------- 5. Tapa trasera (pieza aparte) ----------
# Placa que llena la abertura, ceja en "T" arriba (engancha en la ranura del techo y no deja
# que la tapa se salga hacia afuera) y pestaña abajo con un tornillo M2 (no deja que se suba).
zf, zi = PARED_ATRAS_Z
ax = ABERTURA_X - TAPA_HOLGURA
tapa = caja(-ax, ax, ABERTURA_FONDO_Y, TECHO_Y, zf, zi)
# ceja con la misma forma que la ranura del techo (para que la tape completa)
(rx0, rx1), (ex, ez) = RANURA_T_X, RANURA_T_ESCALON
zt = RANURA_T_Z_FIN - TAPA_HOLGURA
y_ceja = (TECHO_Y - CEJA_T_ALTO, TECHO_Y)
tapa = tapa.fuse([caja(ex + TAPA_HOLGURA, rx1 - TAPA_HOLGURA, y_ceja[0], y_ceja[1], zi, zt),
                  caja(rx0 + TAPA_HOLGURA, ex + TAPA_HOLGURA + 0.01, y_ceja[0], y_ceja[1], ez + TAPA_HOLGURA, zt)])
pw, ph, pg = PESTANA_TAPA
tapa = tapa.fuse(caja(-pw, pw, ABERTURA_FONDO_Y - ph, ABERTURA_FONDO_Y + 0.01, zf, zf + pg))
tornillo_eje = V(0, TORNILLO_Y, zf - 1)
tapa = tapa.cut(Part.makeCylinder(TORNILLO_PASO_D / 2, pg + 2, tornillo_eje, V(0, 0, 1))).removeSplitter()
# en la carcasa: hueco para la pestaña y agujero guía del tornillo
cuerpo = cuerpo.cut(caja(-pw - TAPA_HOLGURA, pw + TAPA_HOLGURA, ABERTURA_FONDO_Y - ph - TAPA_HOLGURA,
                         ABERTURA_FONDO_Y + 0.01, zf - 0.05, zf + pg))
cuerpo = cuerpo.cut(Part.makeCylinder(TORNILLO_GUIA_D / 2, TORNILLO_LARGO + 0.5,
                                      V(0, TORNILLO_Y, zf + pg - 0.01), V(0, 0, 1)))

# ---------- Revisar y guardar ----------
cuerpo = cuerpo.removeSplitter()
for nombre, pieza in [("carcasa", cuerpo), ("soporte", soporte), ("retenedor", reten), ("tapa", tapa)]:
    if not pieza.isValid() or len(pieza.Solids) != 1:
        raise RuntimeError(f"La pieza '{nombre}' no quedó como una sola pieza válida.")
for nombre, pieza in [("soporte", soporte), ("retenedor", reten), ("tapa", tapa)]:
    comun = pieza.common(cuerpo)
    if comun.Volume > 0.05:
        b = comun.BoundBox
        raise RuntimeError(f"La pieza '{nombre}' choca con la carcasa ({comun.Volume:.2f} mm³) en "
                           f"x {b.XMin:.2f}..{b.XMax:.2f}, y {b.YMin:.2f}..{b.YMax:.2f}, z {b.ZMin:.2f}..{b.ZMax:.2f}.")

guardar(Part.makeCompound([cuerpo] + piezas_sueltas), "Carcasa_BIMO_v3")
guardar(soporte, "Soporte_XIAO_colocado")           # en su lugar dentro de la carcasa (para revisar)
guardar(reten, "Retenedor_Bateria_colocado")
guardar(acostar(soporte, -90), "Soporte_XIAO")        # placa hacia abajo, para imprimir
guardar(acostar(reten, 90), "Retenedor_Bateria")
guardar(tapa, "Tapa_Trasera_colocada")
guardar(acostar(tapa, 0), "Tapa_Trasera")            # cara de afuera hacia abajo, ceja hacia arriba
print("Listo en", CARPETA, flush=True)
