# Modificaciones a la carcasa BMO (Carcasa_BIMO.STEP del usuario).
#
# Cómo correrlo (PowerShell, desde la carpeta del proyecto):
#   & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" carcasa\modificar_carcasa_bimo.py
#
# Lee el STEP original (no lo modifica) y guarda junto a él:
#   Carcasa_BIMO_v3.step / .stl      la carcasa modificada
#   Soporte_XIAO.step / .stl         soporte de la XIAO (entra a presión en el piso)
#   Tapa_Trasera.step / .stl         tapa de atrás (entra deslizándose desde arriba y cierra con clic)
#   Seguro_Pantalla.step / .stl      barra que baja por detrás de la pantalla para que no se vaya hacia atrás
# Las piezas sueltas se guardan acostadas, listas para imprimir.
#
# Ejes del modelo: X = ancho (batería en -X), Y = alto (patas en -Y, sensor en +Y),
# Z = profundidad (pantalla en +Z, tapa deslizable en -Z). Medidas en mm.

import os

import FreeCAD as App
import Import
import MeshPart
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

# Alargar BMO hacia los lados (lo mismo de cada lado). Se corta el modelo en planos que no pasan por
# ningún adorno: del lado izquierdo por dentro (el hueco de la batería crece), del derecho dentro de
# la pared (antes de las letras "BMO" y la rejilla; esa pared queda más gruesa).
ANCHO_EXTRA = 3.0        # por lado
PLANO_IZQ_X = -22.5
PLANO_DER_X = 23.5

# Pantalla OLED (tipo 26 x 26: agujeros de 2.0 a 22 x 22; vidrio de 24.74 x 16.90 x 1.42 que va
# de 6.05 a 22.95 mm desde la orilla de los pines). Los pines quedan arriba (lado del sensor).
OLED_CENTRO = (0.0, 8.52)
OLED_PCB_X, OLED_PCB_Y = 26.7, 26.6   # medida de la placa que midió el usuario
# Marco en las 4 esquinas (sin pernos): la placa entra a presión y se apoya en la pared.
MARCO_HOLGURA = 0.15
MARCO_PARED = 1.2
MARCO_ALTO = 2.0         # desde la pared (la placa mide 1.2)
MARCO_ESQUINA = 5.0      # largo de cada lado de la escuadra
OLED_PCB_GROSOR = 1.2
# Base de la pantalla: repisa abajo y dos paredes gruesas a los lados (a todo lo alto de la placa).
# Detrás de la placa, una barra-seguro (pieza aparte) baja por dos ranuras de las paredes hasta la
# mitad de la placa (lejos de los pines de arriba) y la detiene para que no se vaya hacia atrás.
LADO_GROSOR_IZQ = 2.3    # del lado de la batería no cabe más (queda a 0.2 mm de ella)
LADO_GROSOR_DER = 3.0
LADO_ARRIBA = 0.0        # las paredes de los lados suben hasta el centro de la placa (la mitad de abajo)
BASE_FONDO = 4.8         # qué tan atrás llegan la repisa y las paredes (desde la pared de enfrente)
BARRA_ALTO = 4.0         # alto de la barra-seguro (en y)
BARRA_ABAJO_Y = 2.0      # donde se apoya la barra (fondo de las ranuras)
BARRA_GROSOR = 3.0       # de adelante hacia atrás
BARRA_EN_RANURA = 1.2    # cuánto entra la barra en cada ranura
BARRA_HOLGURA = 0.1
BARRA_APOYO = 2.5        # la barra solo toca la placa en sus orillas (2.5 mm de cada lado)
BARRA_HUECO = 1.8        # hueco en medio de la barra para los componentes de atrás de la placa
TOPES_SENSOR_Y = (29.0, 32.0)    # topes bajo el techo que sostienen la base del sensor
VIDRIO_ANCHO = 24.74
VIDRIO_DESDE_PINES = (6.05, 22.95)
VIDRIO_GROSOR = 1.42
VENTANA_ARRIBA_Y = 18.0  # orilla de arriba de la ventana original (por dentro)
PARED_FRONTAL_INTERIOR_Z = 13.84   # cara interior de la pared de la pantalla (medida en el modelo)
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
PARED_IZQ_X = -22.98 - ANCHO_EXTRA
BOLSILLO_FONDO_Y = -32.98
BOLSILLO_ORIGINAL = ((-22.98 - ANCHO_EXTRA, -13.0), (-19.14, 13.86))   # x, z del hueco del piso (ya estirado)
BOLSILLO_X_DER = PARED_IZQ_X + BATERIA_GROSOR + BATERIA_JUEGO
BOLSILLO_Z = (-19.14, -19.14 + BATERIA_ANCHO + BATERIA_JUEGO)   # atrás pasa el riel de la tapa
# Pared de la batería (parte de la carcasa): rodea la parte de abajo de la batería por el lado
# y por el frente. Su altura está limitada para poder meter la batería: hay que levantarla por
# encima de la pared y bajarla; arriba, por dentro, solo hay espacio hasta y ≈ 29.
CUNA_ALTO = 8.0                   # sobre el piso (más los 3 mm del hueco del piso = 11 mm sujetos)
CUNA_GROSOR = 1.5

# Tapa trasera: entra deslizándose desde arriba por la abertura de la pared de atrás.
ABERTURA_X = 15.0                 # la abertura va de x = -15 a +15
ABERTURA_FONDO_Y = -28.0          # donde se apoya la tapa
TECHO_Y = 35.0
PARED_ATRAS_Z = (-23.85, -19.8)   # grosor de la pared de atrás (la tapa queda al ras por fuera)
# Arriba, por dentro, la ranura del techo se ensancha. En el original iba de x = -22 a +23 con un
# escalón del lado izquierdo; se hace simétrica (±22, sin escalón) para que la "T" de la tapa sea
# igual de los dos lados.
RANURA_T_MEDIO_ANCHO = 22.0
RANURA_T_ORIGINAL_DER = 23.0
RANURA_T_ESCALON_ORIGINAL = (-22.0, -20.0, -18.99)   # x0, x1, z hasta donde había material
TECHO_INTERIOR_Y = 32.0
RANURA_T_Z_FIN = -15.85
TAPA_HOLGURA = 0.2
CEJA_T_ALTO = 11.0                # ceja en "T" de y = 24 a 35 (queda arriba de la batería)
DEDO = None                       # sin "dedo" sobre la batería (el usuario lo quitó; antes ((-19.8, -16.4), 2.0))
BORDE_ATRAS_X_DER = -20.0         # borde de 0.65 mm por dentro de la pared de atrás (detiene la batería)
BORDE_ATRAS_Z = -19.14
# Botón táctil de 6 x 6 mm (2 patas) en el círculo grande de la cara (el botón rojo de BMO)
BOTON_CENTRO = (15.0, -11.2)
FRENTE_Z = 15.85                  # cara de enfrente en esa zona (la pared mide 2 mm)
BOTON_HUECO_D = 10.0              # agujero original que se rellena
BOTON_ADORNO_FONDO = 0.4          # círculo de adorno que se deja
BOTON_ASIENTO = 6.3               # asiento cuadrado para el cuerpo del botón (6.0 + 0.3)
BOTON_ASIENTO_FONDO = 1.0
# Las 2 patas pasan por 2 agujeros (tubos) hacia adentro. Cada agujero es un poco alargado para que
# sirva si las patas están a 4.5 o a 6.5 mm entre sí.
BOTON_PATAS_X = (2.25, 3.25)      # distancia del centro a cada pata (para 4.5 y para 6.5 mm)
BOTON_PATA_ANCHO = 1.2            # ancho de cada agujero (las patas miden ~0.7 x 0.3 mm)
BOTON_REFUERZO_D = 11.0           # refuerzo redondo por dentro, detrás del botón
BOTON_REFUERZO_GROSOR = 1.5
# Pestaña de llavero arriba, al centro, entre el hueco del sensor (z > -8.0) y la ranura de la tapa (z < -15.85)
LLAVERO_Z = (-14.0, -10.0)        # 4 mm de grueso
LLAVERO_ANCHO = 12.0
LLAVERO_ALTO = 9.5                # cuánto sale arriba del techo
LLAVERO_HUECO = (6.0, 3.5)        # orificio alargado (para cincho de hasta 4.8 mm o argolla)
LLAVERO_HUECO_BAJA = 0.5          # el orificio queda un poco abajo del centro del arco
# Clic (como la tapa de pilas de un control remoto): lengüeta flexible abajo, al centro, con un
# diente que sale por una ventanita de la pared de abajo. Para abrir: empujar el diente y subir la tapa.
LENGUETA_MEDIO_ANCHO = 5.0
LENGUETA_GROSOR_CLIC = 1.2
LENGUETA_LIBRE_HASTA_Y = -16.0    # la lengüeta queda libre desde abajo hasta aquí (se dobla)
CORTE_U = 1.0                     # ancho de los cortes a los lados de la lengüeta
PUNTA_Y = -32.0                   # hasta dónde baja la lengüeta (dentro de la pared de abajo)
PIEL = 0.6                        # pared de afuera que queda frente a la lengüeta (con la ventanita)
RANURA_CLIC_FONDO_Z = -21.0       # fondo de la ranura donde se mueve la lengüeta (queda 1.2 de pared)
DIENTE = (2.7, -31.6, -30.4)      # medio ancho, y de abajo, y de arriba
RAMPA = 0.8
VENTANA = (3.0, -31.8, -30.2)     # medio ancho, y de abajo, y de arriba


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
    # STL binario (mucho más ligero que el de texto); 0.02 mm de precisión en las curvas
    malla = MeshPart.meshFromShape(Shape=forma, LinearDeflection=0.02, AngularDeflection=0.2618, Relative=False)
    malla.write(os.path.join(CARPETA, nombre + ".stl"))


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


def estirar(solido, x_plano, lado, delta):
    """Corta en x = x_plano, recorre la parte de ese lado (lado = -1 izquierda, +1 derecha) y
    rellena el hueco con el corte del modelo en ese plano, extruido."""
    grande = 500
    mitad = caja(x_plano, x_plano + lado * grande, -grande, grande, -grande, grande)
    parte = solido.common(mitad)
    resto = solido.cut(mitad)
    seccion = Part.makeFace(solido.slice(V(1, 0, 0), x_plano), "Part::FaceMakerBullseye")
    relleno = seccion.extrude(V(lado * delta, 0, 0))
    parte.translate(V(lado * delta, 0, 0))
    return resto.fuse([relleno, parte]).removeSplitter()


cuerpo = estirar(cuerpo, PLANO_IZQ_X, -1, ANCHO_EXTRA)
cuerpo = estirar(cuerpo, PLANO_DER_X, +1, ANCHO_EXTRA)
for p in piezas_sueltas:   # los dos botones alargados de la cara: se recorren a la mitad
    p.translate(V(-ANCHO_EXTRA / 2, 0, 0))

# ---------- 1. Pantalla: marco en las esquinas (sin pernos) y hueco para el vidrio ----------
# La placa se apoya directo en la pared dentro del marco; el vidrio entra en un hueco de la ventana.
zp = PARED_FRONTAL_INTERIOR_Z
for (x, y) in PERNOS_VIEJOS:
    cuerpo = cuerpo.cut(cilindro_z(x, y, 3.4, zp - PERNO_VIEJO_ALTO - 0.3, zp))
cx, cy = OLED_CENTRO
v_y0 = cy + OLED_PCB_Y / 2 - VIDRIO_DESDE_PINES[1] - HOLGURA   # pines arriba: el vidrio queda abajo
# hasta la orilla de arriba de la ventana, para que la abertura quede como un rectángulo limpio
v_y1 = max(cy + OLED_PCB_Y / 2 - VIDRIO_DESDE_PINES[0] + HOLGURA, VENTANA_ARRIBA_Y)
v_x = VIDRIO_ANCHO / 2 + HOLGURA
cuerpo = cuerpo.cut(caja(cx - v_x, cx + v_x, v_y0, v_y1, zp - 0.01, zp + VIDRIO_GROSOR + 0.1))
mx = OLED_PCB_X / 2 + MARCO_HOLGURA
my = OLED_PCB_Y / 2 + MARCO_HOLGURA
y_base = cy - my                                       # donde se apoya la orilla de abajo de la placa
y_arriba = cy + my                                     # orilla de arriba de la placa (sin "techo")
y_paredes = cy + LADO_ARRIBA                           # las paredes de los lados llegan hasta la mitad de la placa
z_atras = zp - BASE_FONDO
pcb_atras = zp - OLED_PCB_GROSOR
gruesos = {-1: LADO_GROSOR_IZQ, 1: LADO_GROSOR_DER}
piezas_base = [caja(cx - mx - gruesos[-1], cx + mx + gruesos[1], y_base - MARCO_PARED, y_base,
                    z_atras, zp + 0.15)]           # repisa abajo
for sx in (-1, 1):
    xa = cx + sx * mx
    piezas_base.append(caja(xa, xa + sx * gruesos[sx], y_base - MARCO_PARED, y_paredes,
                            z_atras, zp + 0.15))   # pared gruesa del lado (solo la mitad de abajo)
cuerpo = cuerpo.fuse(piezas_base)
# Muesca en los dos topes de arriba (los que sostienen la base del sensor), solo por donde pasa la
# placa, para poder meter la pantalla desde arriba por el hueco del sensor.
cuerpo = cuerpo.cut(caja(cx - mx - 0.15, cx + mx + 0.15, TOPES_SENSOR_Y[0] - 0.5, TOPES_SENSOR_Y[1] + 0.01,
                         pcb_atras - 0.3, zp + 0.02))
# Ranuras para la barra-seguro (abiertas arriba, detrás de la placa)
z_barra = (pcb_atras - BARRA_HOLGURA / 2 - BARRA_GROSOR, pcb_atras - BARRA_HOLGURA / 2)
for sx in (-1, 1):
    xa = cx + sx * mx
    cuerpo = cuerpo.cut(caja(xa - sx * 0.01, xa + sx * (BARRA_EN_RANURA + BARRA_HOLGURA), BARRA_ABAJO_Y, y_paredes + 1,
                             z_barra[0] - BARRA_HOLGURA, z_barra[1] + BARRA_HOLGURA / 2))
# Barra-seguro (pieza aparte): de ranura a ranura; solo toca la placa en sus orillas
bx = mx + BARRA_EN_RANURA
barra = caja(cx - bx, cx + bx, BARRA_ABAJO_Y, BARRA_ABAJO_Y + BARRA_ALTO, z_barra[0], z_barra[1])
barra = barra.cut(caja(cx - (OLED_PCB_X / 2 - BARRA_APOYO), cx + (OLED_PCB_X / 2 - BARRA_APOYO),
                       BARRA_ABAJO_Y - 1, BARRA_ABAJO_Y + BARRA_ALTO + 1,
                       z_barra[1] - BARRA_HUECO, z_barra[1] + 1))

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

# ---------- 4. Batería: hueco a la medida y pared (parte de la carcasa) ----------
# Rellenar el hueco original del piso y volver a cortarlo a la medida de la batería.
(bx0, bx1), (bz0, bz1) = BOLSILLO_ORIGINAL
cuerpo = cuerpo.fuse(caja(bx0 - 0.02, bx1 + 0.02, BOLSILLO_FONDO_Y - 0.02, PISO_INTERIOR_Y, bz0 - 0.02, bz1 + 0.02))
cuerpo = cuerpo.cut(caja(PARED_IZQ_X, BOLSILLO_X_DER, BOLSILLO_FONDO_Y, PISO_INTERIOR_Y + 0.05,
                         BOLSILLO_Z[0], BOLSILLO_Z[1]))
# Pared en "L": a lo largo del lado de la batería y por delante de ella (atrás la detiene la tapa).
cuna_y = (PISO_INTERIOR_Y - 0.5, PISO_INTERIOR_Y + CUNA_ALTO)
cuerpo = cuerpo.fuse([
    caja(BOLSILLO_X_DER, BOLSILLO_X_DER + CUNA_GROSOR, cuna_y[0], cuna_y[1], BOLSILLO_Z[0], BOLSILLO_Z[1] + CUNA_GROSOR),
    caja(PARED_IZQ_X - 0.02, BOLSILLO_X_DER + CUNA_GROSOR, cuna_y[0], cuna_y[1], BOLSILLO_Z[1], BOLSILLO_Z[1] + CUNA_GROSOR),
])
# (la pared no debe tapar el hueco del piso)
cuerpo = cuerpo.cut(caja(PARED_IZQ_X, BOLSILLO_X_DER, BOLSILLO_FONDO_Y, PISO_INTERIOR_Y + CUNA_ALTO + 1,
                         BOLSILLO_Z[0], BOLSILLO_Z[1]))

# ---------- 5. Tapa trasera con clic (pieza aparte) ----------
# Placa que llena la abertura; ceja en "T" arriba (engancha en la ranura del techo para que no se
# salga hacia afuera) y abajo una lengüeta con
# un diente que hace clic en una ventanita de la pared (para que no se suba).
zf, zi = PARED_ATRAS_Z
ax = ABERTURA_X - TAPA_HOLGURA
tapa = caja(-ax, ax, ABERTURA_FONDO_Y, TECHO_Y, zf, zi)
y_ceja = (TECHO_Y - CEJA_T_ALTO, TECHO_Y)
# En la carcasa: ranura del techo simétrica. Del lado izquierdo se quita el escalón (y el borde de
# 0.65 mm que sigue hacia abajo, solo en la zona por donde pasa la ceja); del derecho se rellena 1 mm.
e0, e1, ez = RANURA_T_ESCALON_ORIGINAL
cuerpo = cuerpo.cut(caja(-RANURA_T_MEDIO_ANCHO, e1, y_ceja[0] - TAPA_HOLGURA, TECHO_Y + 1, zi, ez + 0.01))
cuerpo = cuerpo.fuse(caja(RANURA_T_MEDIO_ANCHO, RANURA_T_ORIGINAL_DER + 0.05, TECHO_INTERIOR_Y - 0.01, TECHO_Y,
                          zi - 0.01, RANURA_T_Z_FIN + 0.01))
# El borde de 0.65 mm por dentro de la pared de atrás solo hace falta detrás de la batería: arriba
# de ella se quita completo (así no queda una tirita con escalón junto a la ranura).
y_bat_arriba = BOLSILLO_FONDO_Y + BATERIA_LARGO + BATERIA_JUEGO
cuerpo = cuerpo.cut(caja(PARED_IZQ_X - 0.05, BORDE_ATRAS_X_DER + 0.05, y_bat_arriba + 1.0, TECHO_INTERIOR_Y + 0.01,
                         zi - 0.01, BORDE_ATRAS_Z + 0.02))
# ceja simétrica, igual de gruesa de los dos lados
rt = RANURA_T_MEDIO_ANCHO - TAPA_HOLGURA
zt = RANURA_T_Z_FIN - TAPA_HOLGURA
tapa = tapa.fuse(caja(-rt, rt, y_ceja[0], y_ceja[1], zi, zt))
# dedo delgado que baja de la ceja hasta la orilla de arriba de la batería
if DEDO:
    (dx0, dx1), dg = DEDO
    tapa = tapa.fuse(caja(dx0, dx1, y_bat_arriba, y_ceja[0] + 0.01, zi, zi + dg))

# Lengüeta: se corta una "U" en la placa y se adelgaza por dentro para que se doble.
lw = LENGUETA_MEDIO_ANCHO
tapa = tapa.cut([caja(s * lw, s * (lw + CORTE_U), ABERTURA_FONDO_Y - 1, LENGUETA_LIBRE_HASTA_Y, zf - 1, zi + 1)
                 for s in (-1, 1)])
tapa = tapa.cut(caja(-lw, lw, ABERTURA_FONDO_Y - 1, LENGUETA_LIBRE_HASTA_Y, zf + LENGUETA_GROSOR_CLIC, zi + 1))
# parte de la lengüeta que baja por detrás de la piel de la pared (corrida hacia adentro)
z_piel = zf + PIEL
lz = (z_piel + 0.15, z_piel + 0.15 + LENGUETA_GROSOR_CLIC)
tapa = tapa.fuse([caja(-lw, lw, PUNTA_Y, ABERTURA_FONDO_Y + 1.0, lz[0], lz[1]),
                  caja(-lw, lw, ABERTURA_FONDO_Y, ABERTURA_FONDO_Y + 1.0, zf, lz[1])])   # escalón
# diente: rampa abajo (para entrar) y cara recta arriba (para que no se suba); sale al ras de la tapa
dw, dy0, dy1 = DIENTE
perfil = Part.makePolygon([V(-dw, dy0, lz[0] + 0.01), V(-dw, dy0 + RAMPA, zf), V(-dw, dy1, zf),
                           V(-dw, dy1, lz[0] + 0.01), V(-dw, dy0, lz[0] + 0.01)])
tapa = tapa.fuse(Part.Face(perfil).extrude(V(2 * dw, 0, 0))).removeSplitter()
# en la carcasa: ranura detrás de la piel (abierta arriba) y la ventanita en la piel
cuerpo = cuerpo.cut(caja(-lw - TAPA_HOLGURA, lw + TAPA_HOLGURA, PUNTA_Y - 0.3, ABERTURA_FONDO_Y + 0.01,
                         z_piel, RANURA_CLIC_FONDO_Z))
vw, vy0, vy1 = VENTANA
cuerpo = cuerpo.cut(caja(-vw, vw, vy0, vy1, zf - 0.1, z_piel + 0.01))

# ---------- 6. Pestaña de llavero arriba (entre el hueco del sensor y la ranura de la tapa) ----------
lz0, lz1 = LLAVERO_Z
lr = LLAVERO_ANCHO / 2
y_centro_arco = TECHO_Y + LLAVERO_ALTO - lr
pestana = caja(-lr, lr, TECHO_Y - 0.5, y_centro_arco, lz0, lz1)
pestana = pestana.fuse(Part.makeCylinder(lr, lz1 - lz0, V(0, y_centro_arco, lz0), V(0, 0, 1)))
ha, hb = LLAVERO_HUECO
hr = hb / 2
hy = y_centro_arco - LLAVERO_HUECO_BAJA
hueco_ll = caja(-ha / 2 + hr, ha / 2 - hr, hy - hr, hy + hr, lz0 - 1, lz1 + 1)
hueco_ll = hueco_ll.fuse([Part.makeCylinder(hr, lz1 - lz0 + 2, V(sx * (ha / 2 - hr), hy, lz0 - 1), V(0, 0, 1))
                          for sx in (-1, 1)])
cuerpo = cuerpo.fuse(pestana.cut(hueco_ll))

# ---------- 7. Botón "Ya me reapliqué" (táctil de 6 x 6 mm, 2 patas) ----------
# Se rellena el agujero redondo de la cara; queda un círculo de adorno poco profundo, un asiento
# cuadrado para el cuerpo del botón y 2 agujeros (tubos) por donde pasan sus patas hacia adentro.
# Por dentro, un refuerzo redondo detrás del botón.
bx_, by_ = BOTON_CENTRO
cuerpo = cuerpo.fuse([cilindro_z(bx_, by_, BOTON_HUECO_D + 0.1, zp - 0.05, FRENTE_Z),
                      cilindro_z(bx_, by_, BOTON_REFUERZO_D, zp - BOTON_REFUERZO_GROSOR, zp + 0.05)])
cuerpo = cuerpo.cut(cilindro_z(bx_, by_, BOTON_HUECO_D, FRENTE_Z - BOTON_ADORNO_FONDO, FRENTE_Z + 1))
bs = BOTON_ASIENTO / 2
cuerpo = cuerpo.cut(caja(bx_ - bs, bx_ + bs, by_ - bs, by_ + bs, FRENTE_Z - BOTON_ASIENTO_FONDO, FRENTE_Z + 1))
pa, pb = BOTON_PATAS_X
w = BOTON_PATA_ANCHO / 2
for sx in (-1, 1):   # un agujero (tubo) para cada pata
    cuerpo = cuerpo.cut(caja(bx_ + sx * (pa - w), bx_ + sx * (pb + w), by_ - w, by_ + w,
                             zp - BOTON_REFUERZO_GROSOR - 1, FRENTE_Z + 1))

# ---------- Revisar y guardar ----------
cuerpo = cuerpo.removeSplitter()
for nombre, pieza in [("carcasa", cuerpo), ("soporte", soporte), ("tapa", tapa), ("barra", barra)]:
    if not pieza.isValid() or len(pieza.Solids) != 1:
        raise RuntimeError(f"La pieza '{nombre}' no quedó como una sola pieza válida.")
for nombre, pieza in [("soporte", soporte), ("tapa", tapa), ("barra", barra)]:
    comun = pieza.common(cuerpo)
    if comun.Volume > 0.05:
        b = comun.BoundBox
        raise RuntimeError(f"La pieza '{nombre}' choca con la carcasa ({comun.Volume:.2f} mm³) en "
                           f"x {b.XMin:.2f}..{b.XMax:.2f}, y {b.YMin:.2f}..{b.YMax:.2f}, z {b.ZMin:.2f}..{b.ZMax:.2f}.")

carcasa_final = cuerpo.fuse(piezas_sueltas).removeSplitter()   # los 2 botones de la cara, unidos al cuerpo
if len(carcasa_final.Solids) != 1:
    carcasa_final = Part.makeCompound([cuerpo] + piezas_sueltas)
guardar(carcasa_final, "Carcasa_BIMO_v3")
guardar(soporte, "Soporte_XIAO_colocado")           # en su lugar dentro de la carcasa (para revisar)
guardar(acostar(soporte, -90), "Soporte_XIAO")        # placa hacia abajo, para imprimir
guardar(tapa, "Tapa_Trasera_colocada")
guardar(acostar(tapa, 0), "Tapa_Trasera")            # cara de afuera hacia abajo, ceja hacia arriba
guardar(barra, "Seguro_Pantalla_colocado")
guardar(acostar(barra, 0), "Seguro_Pantalla")          # acostada, para imprimir
# Ensamble (STEP con cada pieza por separado, ya en su lugar; SolidWorks lo abre como ensamble)
doc = App.newDocument("Ensamble_BMO_v3")
ensamble = doc.addObject("App::Part", "Ensamble_BMO_v3")
for nombre, forma_pieza in [("Carcasa_BIMO_v3", carcasa_final), ("Soporte_XIAO", soporte),
                            ("Tapa_Trasera", tapa), ("Seguro_Pantalla", barra)]:
    parte = doc.addObject("App::Part", nombre)
    solido = doc.addObject("Part::Feature", nombre + "_solido")
    solido.Shape = forma_pieza
    parte.addObject(solido)
    ensamble.addObject(parte)
doc.recompute()
Import.export([ensamble], os.path.join(CARPETA, "Ensamble_BMO_v3.step"))
print("Listo en", CARPETA, flush=True)
