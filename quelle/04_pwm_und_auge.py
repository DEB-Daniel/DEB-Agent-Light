# %% md
# 4 · PWM und das Auge: Wie dimmt man eine LED?

Ein Pin eines Mikrocontrollers kennt nur **an** (3,3 V) oder **aus** (0 V). Halb hell geht nicht. Der Trick heißt **Pulsweitenmodulation (PWM)**: Der Pin schaltet tausendmal pro Sekunde an und aus. Ist er die Hälfte der Zeit an, gibt die LED im Mittel halb so viel Licht ab. Das Auge ist zu träge, um das schnelle Flackern zu sehen, und sieht nur den Mittelwert. Wie hell der dann *wirkt*, ist eine eigene Frage, dazu weiter unten mehr.

Bei der einzelnen RGB-LED macht das der ESP selbst, beim Ring der Chip in jeder LED. Das Prinzip ist dasselbe.

Danach geht es um eine Überraschung: Halbe Leistung sieht **nicht** halb so hell aus.

**Du lernst:** Tastgrad, Mittelwert eines Signals, Frequenz und Flimmern, Auflösung in Bit und wie das Auge Helligkeit empfindet.

# %% code
from helfer import LOOKS, kurve, pruefe, signal

# %% md
## Aufgabe 1: Ein PWM-Signal

Ein PWM-Signal hat eine **Frequenz** f (wie oft pro Sekunde es sich wiederholt) und einen **Tastgrad** d (welcher Anteil einer Periode „an“ ist, 0 bis 1). Die Periode ist T = 1/f.

Schreib `pwm(t, d, f)`: 1, wenn der Pin zum Zeitpunkt t (in Sekunden) an ist, sonst 0.

TIPP: Die Position innerhalb der Periode ist `(t * f) % 1`, eine Zahl von 0 bis unter 1. Ist sie kleiner als d, ist der Pin an. In einer Zeile geht das mit `1 if phase < d else 0`.

# %% code
def pwm(t, d, f):
    return 1 if (t * f) % 1 < d else 0  # LÖSUNG
    #12? phase = (t * f) % 1     # 0 … 1 innerhalb einer Periode
    #12? return ...              # TODO: 1 wenn phase < d, sonst 0
    #3? ...   # TODO

# %% code
pruefe("Anfang der Periode an", pwm(0.0001, 0.25, 1000) == 1)
pruefe("Nach 30 % aus", pwm(0.0003, 0.25, 1000) == 0)
proben = [pwm(i / 100000, 0.25, 1000) for i in range(1000)]   # 10 ms, fein abgetastet
mittel = sum(proben) / len(proben)
pruefe("Mittelwert = Tastgrad", abs(mittel - 0.25) < 0.01, f"Mittelwert {mittel:.3f}")
signal([(1, 0.25), (0, 0.75)] * 4, "PWM 1 kHz, Tastgrad 25 %", "ms")

# %% md
Der **Mittelwert** des Signals ist genau der Tastgrad. Weil das Auge über einige Millisekunden mittelt, sieht es diesen Mittelwert als Helligkeit.

## Frage: Wie schnell muss es sein?

Die ESP-Firmware nutzt für die einzelne RGB-LED **1 kHz**. Warum nicht 50 Hz? Und warum kann eine LED mit 1 kHz auf einem Handyvideo trotzdem flackern oder Streifen zeigen?

ANTWORT: Unter etwa 60–90 Hz sieht man das Flimmern direkt. Bei 1 kHz sieht man es nicht mehr. Bei schnellen Augenbewegungen sieht man manche Lichter aber noch bis etwa 2 kHz als Punktspur (Perlenschnur-Effekt), die Empfehlung IEEE 1789 stuft volle PWM deshalb erst über 1,25 kHz als risikoarm ein und erst über 3 kHz als ganz unbedenklich. Eine Kamera belichtet zeilenweise in sehr kurzen Zeiten, dann erwischt sie mal An-, mal Aus-Phasen, und es entstehen Streifen. Die LEDs im Ring (WS2813) haben laut Datenblatt eine eigene PWM mit 2 kHz, bei LED-Bändern mit WS2812B sind es nur gut 400 Hz.

## Aufgabe 2: Wie viele Stufen hat die Helligkeit?

Der Tastgrad wird als ganze Zahl gespeichert. Mit **8 Bit** gibt es 2⁸ = 256 Stufen (0 bis 255). Schreib `stufen(bit)` und `kleinste_stufe(bit)` (Anteil der kleinsten Stufe über 0, also 1 / (Stufen − 1)).

TIPP: Hoch rechnet Python mit `**`: `2 ** 8` ist 256. Vorsicht, `2 ^ 8` ist in Python etwas ganz anderes (bitweises Exklusiv-Oder, XOR) und ergibt 10.

# %% code
def stufen(bit):
    return 2 ** bit  # LÖSUNG
    #? return ...   # TODO


def kleinste_stufe(bit):
    return 1 / (stufen(bit) - 1)  # LÖSUNG
    #? return ...   # TODO

# %% code
pruefe("8 Bit = 256 Stufen", stufen(8) == 256)
pruefe("10 Bit = 1024 Stufen", stufen(10) == 1024)
pruefe("Kleinste 8-Bit-Stufe ≈ 0,39 %", abs(kleinste_stufe(8) - 1 / 255) < 1e-12,
       "Eins geteilt durch (Stufen - 1), als Anteil (0.0039), nicht in Prozent.")

# %% md
## Aufgabe 3: Das Auge ist nicht linear

Unser Auge empfindet Helligkeit **nicht linear**: Im Dunkeln sieht es kleinste Unterschiede, im Hellen kaum noch. Grob beschreibt das das Weber-Fechner-Gesetz (logarithmisch), genauer passt eine dritte Wurzel (Stevens). Die Lichttechnik beschreibt das mit der **Helligkeit L\*** (CIE 1976, 0 bis 100) in Abhängigkeit von der relativen Leuchtdichte Y (Anteil der vollen Helligkeit, 0 bis 1):

$$L^* = \begin{cases} 903{,}3 \cdot Y & Y \le 0{,}008856 \\ 116 \cdot Y^{1/3} - 16 & \text{sonst} \end{cases}$$

Schreib `empfunden(y)`, das L\* von 0 bis 100 zurückgibt.

TIPP: `y ** (1/3)` ist die dritte Wurzel.

# %% code
def empfunden(y):
    if y <= 0.008856:              # LÖSUNG
        return 903.3 * y           # LÖSUNG
    return 116 * y ** (1 / 3) - 16  # LÖSUNG
    #12? if y <= 0.008856:
    #12?     return ...    # TODO
    #12? return ...        # TODO
    #3? ...   # TODO

# %% code
pruefe("Aus = 0", empfunden(0) == 0)
pruefe("Ganz dunkel", abs(empfunden(0.005) - 4.52) < 0.01, "Bis y = 0.008856 gilt die erste Zeile der Formel: 903.3 * y.")
pruefe("Voll = 100", abs(empfunden(1) - 100) < 1e-9)
pruefe("Halbe Leistung ≈ 76 % Helligkeit", abs(empfunden(0.5) - 76.07) < 0.1)
kurve(lambda y: empfunden(y) / 100, "empfundene Helligkeit über Leistung (Tastgrad)")
for name in ("idle", "agent_working", "ci_running"):
    y = LOOKS[name].brightness
    print(f"{name:14} {y:4.0%} Leistung → wirkt wie {empfunden(y):3.0f} % hell")

# %% md
## Frage: Was heißt das für unser Licht?

Schau dir die drei Zeilen oben an. Und: Warum wirkt Atmen mit 8 Bit am dunklen Ende manchmal stufig?

TIPP: Setz die kleinste 8-Bit-Stufe in `empfunden` ein: `empfunden(1 / 255)`.

ANTWORT: 5 % Leistung (idle) wirken schon wie gut ein Viertel der Helligkeit, darum reicht so wenig für „an, aber ruhig“. 25 % wirken wie mehr als die Hälfte. Am dunklen Ende ist die kleinste 8-Bit-Stufe (0,4 % Leistung) schon ein sichtbarer Sprung von etwa 3,5 L\*-Punkten, deshalb ruckelt ein langsames Dimmen dort. Beim Ring sind 8 Bit fest eingebaut, da hilft nur, die Animation nicht ganz so dunkel werden zu lassen. Bei der einzelnen RGB-LED macht der ESP die PWM selbst und kann mehr Bit (ESP32 bis 16, ESP32-C3 bis 14).

## Aufgabe 4: Gamma-Korrektur

Soll ein Licht **für das Auge** gleichmäßig heller werden, muss man rückwärts rechnen: gewünschte Helligkeit L\* rein, nötige Leistung Y raus. Schreib `leistung_fuer(l_stern)`, die Umkehrung von `empfunden`.

TIPP: Aus L = 116·Y^(1/3) − 16 folgt Y = ((L + 16) / 116)³. Unten (L ≤ 8) gilt Y = L / 903,3.

# %% code
def leistung_fuer(l_stern):
    if l_stern <= 8:                       # LÖSUNG
        return l_stern / 903.3             # LÖSUNG
    return ((l_stern + 16) / 116) ** 3     # LÖSUNG
    #12? if l_stern <= 8:
    #12?     return ...   # TODO
    #12? return ...       # TODO
    #3? ...   # TODO

# %% code
pruefe("Hin und zurück", all(abs(empfunden(leistung_fuer(l)) - l) < 1e-3 for l in range(0, 101, 5)),
       "empfunden(leistung_fuer(x)) muss wieder x ergeben.")
pruefe("Halb hell braucht nur ~18 % Leistung", abs(leistung_fuer(50) - 0.184) < 0.002)
kurve(lambda x: leistung_fuer(100 * x), "Leistung, die für gleichmäßiges Heller-Werden nötig ist", "#FFB000")

# %% md
In der Praxis nimmt man oft eine einfachere Näherung, die **Gamma-Kurve** Y = x^2,2. Die gelbe Kurve oben und `x ** 2.2` liegen nah beieinander, probier es aus: `kurve(lambda x: x ** 2.2)`. Such in `firmware/src/` nach `gamma`: Die Firmware korrigiert damit nur Farben, die sie nicht kennt. Die Animationen laufen bewusst linear, ihre Kurven sind schon so gewählt, dass sie gut aussehen.

> **Im Studium:** Transistoren als schnelle Schalter (genau das ist PWM) und Analog-Digital- bzw. Digital-Analog-Wandler sind Teil von **Elektronik** (3. Semester).

**Weiter:** [5 · Licht in Bewegung](05_animation.ipynb)
