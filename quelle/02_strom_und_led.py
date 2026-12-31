# %% md
# 2 · Strom und LED: Warum leuchtet das überhaupt?

Eine LED ist kein kleines Glühbirnchen. Sie ist ein **Halbleiter**: Elektronen fallen darin über eine Energiestufe, die **Bandlücke**, und geben die Energie als **Lichtteilchen (Photon)** ab. Wie hoch die Stufe ist, bestimmt die Farbe. Daraus folgt etwas Praktisches: Blaue LEDs brauchen mehr Spannung als rote.

In diesem Notebook rechnest du nach, was in deinem Bausatz passiert, und prüfst wie ein Ingenieur, ob der USB-Anschluss deines PCs das Licht überhaupt versorgen kann.

**Du lernst:** Photonenenergie, Ohmsches Gesetz, Vorwiderstand, elektrische Leistung und ein echtes Strombudget.

# %% code
from helfer import LOOKS, bausatz, kurve, pruefe

mein = bausatz()
print("Dein Bausatz:", mein)

# %% md
## Aufgabe 1: Energie eines Photons

Die Energie eines Photons hängt von seiner Wellenlänge λ ab:

$$E = \frac{h \cdot c}{\lambda}$$

mit dem Planckschen Wirkungsquantum $h = 6{,}626 \cdot 10^{-34}\,\text{Js}$ und der Lichtgeschwindigkeit $c = 2{,}998 \cdot 10^{8}\,\text{m/s}$. Teilt man die Energie durch die Elementarladung $e = 1{,}602 \cdot 10^{-19}\,\text{C}$, bekommt man sie in **Elektronvolt (eV)**. Und ein eV entspricht genau der Energie, die ein Elektron bekommt, wenn es 1 Volt durchläuft.

Schreib `photon_eV(wellenlaenge_nm)`.

TIPP: Nanometer in Meter: `wellenlaenge_nm * 1e-9`. Dann E = h·c/λ in Joule, geteilt durch e ergibt eV.

# %% code
h = 6.626e-34   # Js
c = 2.998e8     # m/s
e = 1.602e-19   # C


def photon_eV(wellenlaenge_nm):
    return h * c / (wellenlaenge_nm * 1e-9) / e  # LÖSUNG
    #12? lam = wellenlaenge_nm * 1e-9   # in Meter
    #12? energie_joule = ...             # TODO: h * c / lam
    #12? return ...                      # TODO: in eV umrechnen
    #3? ...   # TODO

# %% code
pruefe("Rot 622 nm ≈ 2,0 eV", abs(photon_eV(622) - 1.99) < 0.02, f"Du hast {photon_eV(622)}.")
pruefe("Blau 470 nm ≈ 2,6 eV", abs(photon_eV(470) - 2.64) < 0.02)
for name, lam in [("Rot", 622), ("Grün", 520), ("Blau", 470)]:
    print(f"{name:5} {lam} nm → {photon_eV(lam):.2f} eV")

# %% md
Die LEDs im Grove-Ring (WS2813) leuchten laut Datenblatt bei **Rot 620–625 nm, Grün 515–525 nm, Blau 465–475 nm**. Das Datenblatt der verwandten WS2812B nennt als Spannung an den LEDs **Rot 2,0–2,2 V, Grün und Blau 3,0–3,4 V**.

## Frage: Passt das zusammen?

Vergleich deine eV-Werte mit den Spannungen aus dem Datenblatt. Was fällt auf, und warum liegt die echte Spannung etwas höher?

ANTWORT: Die Spannung in Volt ist ungefähr so groß wie die Photonenenergie in eV (Rot ≈ 2 V ↔ 2,0 eV). Die Elektronen müssen mindestens die Energie des Photons mitbringen. Etwas mehr Spannung geht an den Bahn- und Kontaktwiderständen im Chip als Wärme verloren. Bei Grün ist der Abstand groß (2,4 eV, aber 3,0–3,4 V): Moderne grüne LEDs sind aus demselben Material wie blaue (InGaN) und verlieren mehr im Halbleiter.

> **Im Studium:** Schwingungen und Wellen, also auch Wellenlänge und Frequenz, kommen in **Physik** (2. Semester). Transistoren und Operationsverstärker kommen in **Elektrotechnik 2** (2. Semester), der Transistor als Schalter in **Elektronik** (3. Semester).

## Aufgabe 2: Der Vorwiderstand (nur für die einzelne RGB-LED)

Beim Ring regelt ein Chip in jeder LED den Strom. Die einzelne RGB-LED hängt dagegen direkt an einem Pin des Mikrocontrollers, der **3,3 V** liefert. Ohne Widerstand würde viel zu viel Strom fließen. Darum kommt vor jede Farbe ein **Vorwiderstand** (bei uns 220 Ω).

Am Widerstand liegt die Spannung an, die die LED „übrig lässt“: $U_R = U_{Pin} - U_{LED}$. Mit dem **Ohmschen Gesetz** $I = U / R$ folgt der Strom.

Schreib `strom_mA(u_pin, u_led, r_ohm)`. Ist die LED-Spannung größer als die Pin-Spannung, fließt (in diesem einfachen Modell) kein Strom.

TIPP: `max(0, ...)` verhindert negative Ströme. Ampere mal 1000 sind Milliampere.

# %% code
def strom_mA(u_pin, u_led, r_ohm):
    return max(0.0, u_pin - u_led) / r_ohm * 1000  # LÖSUNG
    #12? u_widerstand = ...          # TODO: was bleibt für den Widerstand übrig?
    #12? i_ampere = ...              # TODO: Ohmsches Gesetz
    #12? return max(0.0, i_ampere * 1000)
    #3? ...   # TODO

# %% code
pruefe("Rot an 3,3 V mit 220 Ω ≈ 5,9 mA", abs(strom_mA(3.3, 2.0, 220) - 5.91) < 0.05,
       f"Du hast {strom_mA(3.3, 2.0, 220)}. Kommt etwa 0,006 raus? Dann fehlt noch mal 1000.")
pruefe("Keine negativen Ströme", strom_mA(3.3, 3.4, 220) == 0)
for name, u_led in [("Rot", 2.0), ("Grün", 3.0), ("Blau", 3.1)]:
    print(f"{name:5} U_LED {u_led} V → {strom_mA(3.3, u_led, 220):.1f} mA")

# %% md
## Frage: Was bedeutet das für deine RGB-LED?

ANTWORT: Rot bekommt rund 6 mA, Grün und Blau nur etwa 1 mA, weil an 3,3 V kaum Spannung für den Widerstand übrig bleibt. Blau und Grün wirken deshalb viel dunkler, Mischfarben wie Lila kippen ins Rote. Abhilfe: kleinere Widerstände für Grün und Blau (z. B. 47–100 Ω, dabei die Pin-Grenze beachten) oder gleich den Ring, der den Strom selbst regelt.

Ganz so einfach ist es in echt nicht: Die LED-Spannung ist kein fester Wert, der Strom steigt **exponentiell** mit der Spannung (Shockley-Gleichung). Die Kurve unten zeigt das für eine blaue LED. Bei kleinen Strömen reichen schon etwas weniger als 3 V.

# %% code
import math

def diode_mA(u, i_s=2.6e-29, n=2.0, u_t=0.02585):   # grobes Modell einer blauen LED
    return i_s * (math.exp(u / (n * u_t)) - 1) * 1000

kurve(lambda u: diode_mA(u), "Strom (0–20 mA) über Spannung 2,4–3,4 V, blaue LED, Modell", "#2F6FD6",
      von=2.4, bis=3.4, ymax=20)

# %% md
## Aufgabe 3: Reicht USB für den Ring?

Jetzt wird es ernst. Ein USB-2.0-Anschluss liefert **500 mA**. Der Mikrocontroller braucht davon selbst einen Teil, gerade wenn das WLAN sendet. Wir planen vorsichtig mit **150 mA** für das Board. Bleiben **350 mA** fürs Licht.

Jede WS2813-LED hat drei Farbkanäle mit je **16 mA** bei voller Helligkeit (Datenblatt WS2813, Versionen A und B). Dazu kommen pro LED etwa 0,7 mA für den Chip selbst, die lassen wir hier weg. Bei Farbwert 128 von 255 fließt ungefähr die Hälfte.

Schreib `licht_mA(farbe_rgb, helligkeit, anzahl)`: Strom für `anzahl` LEDs, die alle die Farbe `farbe_rgb` (Tupel 0–255) mit der Helligkeit `helligkeit` (0–1) zeigen.

TIPP: Pro Kanal: `wert / 255 * helligkeit * 16`. Die drei Kanäle zusammenzählen, dann mal Anzahl.

# %% code
MA_PRO_KANAL = 16
BUDGET_MA = 500 - 150


def licht_mA(farbe_rgb, helligkeit, anzahl):
    return sum(k / 255 * helligkeit * MA_PRO_KANAL for k in farbe_rgb) * anzahl  # LÖSUNG
    #12? pro_led = 0
    #12? for kanal in farbe_rgb:
    #12?     pro_led += ...     # TODO: Strom dieses Kanals
    #12? return ...              # TODO: alle LEDs
    #3? ...   # TODO

# %% code
pruefe("Volles Weiß, 20 LEDs = 960 mA", abs(licht_mA((255, 255, 255), 1.0, 20) - 960) < 0.5)
pruefe("Halbe Helligkeit = halber Strom", abs(licht_mA((255, 255, 255), 0.5, 20) - 480) < 0.5,
       "Hast du die Helligkeit mit eingerechnet?")
pruefe("Nur Rot, 20 LEDs = 320 mA", abs(licht_mA((255, 0, 0), 1.0, 20) - 320) < 0.5,
       "Rechne jeden Kanal einzeln und zähl dann zusammen.")
pruefe("Aus = 0 mA", licht_mA((0, 0, 0), 1.0, 20) == 0)


def rgb(hexwert):
    return tuple(int(hexwert[i:i + 2], 16) for i in (1, 3, 5))


n = mein["leds"]
print(f"{n} LEDs, Budget {BUDGET_MA} mA\n")
for name, lk in LOOKS.items():
    i = licht_mA(rgb(lk.color), lk.brightness, n)
    balken = "█" * int(i / 20)
    print(f"{name:14} {i:6.0f} mA  {'ok ' if i <= BUDGET_MA else 'ZU VIEL'} {balken}")

# %% md
## Frage: Was folgt daraus?

Volles Weiß auf allen 20 LEDs bräuchte fast 1 A, das schafft USB nicht. Welche Zustände liegen bei dir über dem Budget, und was würdest du in der Firmware einbauen, damit niemand aus Versehen den USB-Anschluss überlastet?

ANTWORT: Kritisch sind alle Zustände mit voller Helligkeit, besonders die mit zwei oder drei Kanälen (Lila = Rot + Blau, Weiß). Gerechnet ist das mit den Bildschirmfarben. Die echte Lampe nimmt reinere LED-Farben (`firmware/src/led_colors.h`), dort bleibt „Build kaputt“ mit 320 mA knapp unter dem Budget. idle bleibt mit gut 20 mA weit drunter, offline (Weiß bei 30 %) liegt mit knapp 290 mA nur knapp darunter. Die Firmware braucht deshalb eine **Strombremse**: Sie rechnet wie oben den Strom des nächsten Bildes aus und dimmt alle LEDs gemeinsam, wenn das Budget überschritten würde. Die Agent-Light-Firmware macht genau das, die Grenze heißt dort `LED_MAX_MA`. Du stellst sie in `firmware/lampe.ini` als `strom_ma` ein. Der Standard ist beim ESP32 DevKit 700 mA, beim ESP32-C3 und D1 mini 350 mA. 700 passt zu USB 3 (900 mA) und zu USB-C-Anschlüssen, die 1,5 A oder mehr anbieten, aber nicht zu USB 2.0 oder einem Hub: Dort sind 350 der richtige Wert, so wie in deiner Rechnung. Trag dann auch beim ESP32 `strom_ma = 350` ein.

Zum Schluss die **Leistung**: $P = U \cdot I$. Bei 5 V und 350 mA sind das 1,75 W, etwa so viel wie eine kleine Nachtlampe. Fast alles davon wird am Ende Wärme, deshalb hat das Gehäuse Luft um den Ring.

> **Im Studium:** Spannung, Strom, Widerstand, Leistung und die Kirchhoffschen Gesetze sind der Anfang von **Elektrotechnik 1** (1. Semester). Messen und Nachrechnen wie hier übt man im **Experimentierlabor** (2. Semester).

**Weiter:** [3 · Die Datenleitung](03_datenleitung.ipynb)
