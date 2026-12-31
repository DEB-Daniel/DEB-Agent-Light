# %% md
# 3 · Die Datenleitung: Wie sagt der ESP 20 LEDs, was sie tun sollen?

Der Ring braucht nur **drei Leitungen**: Plus, Minus und **eine** Datenleitung (die vierte, weiße Ader im Grove-Kabel bleibt frei). Trotzdem kann jede der 20 LEDs eine eigene Farbe haben. Der Trick: Der Mikrocontroller schickt einen langen Strom aus Bits. Die erste LED nimmt sich die ersten 24 Bits und reicht den Rest weiter, die zweite nimmt sich die nächsten 24 und so weiter. Das ist ein **serielles Bussystem**.

Es gibt keinen Takt auf einer zweiten Leitung. Ob ein Bit 0 oder 1 ist, steckt allein in der **Länge des Impulses**. Darum kommt es hier auf Bruchteile von Mikrosekunden an.

**Du lernst:** Bits und Bytes, Bitreihenfolge, Zeitverhalten eines Signals und warum 3,3 V manchmal knapp sind.

# %% code
from helfer import bausatz, pruefe, signal

mein = bausatz()

# %% md
## Aufgabe 1: Die Reihenfolge der Farben

Jede LED erwartet **24 Bit**: 8 für Grün, 8 für Rot, 8 für Blau. Ja, **G-R-B**, nicht R-G-B. So steht es im Datenblatt, und wer es vergisst, sieht Grün statt Rot.

Schreib `grb_bytes("#8B2BE2")`, das die drei Byte-Werte in der Reihenfolge Grün, Rot, Blau zurückgibt: `[43, 139, 226]`.

TIPP: `int(text[1:3], 16)` ist Rot, `[3:5]` Grün, `[5:7]` Blau.

# %% code
def grb_bytes(hexfarbe):
    r, g, b = (int(hexfarbe[i:i + 2], 16) for i in (1, 3, 5))  # LÖSUNG
    return [g, r, b]                                          # LÖSUNG
    #12? r = int(hexfarbe[1:3], 16)
    #12? g = ...   # TODO
    #12? b = ...   # TODO
    #12? return [..., ..., ...]   # TODO: Reihenfolge G, R, B
    #3? ...   # TODO

# %% code
pruefe("Lila in GRB", grb_bytes("#8B2BE2") == [43, 139, 226],
       f"Du hast {grb_bytes('#8B2BE2')!r}. Gesucht ist eine Liste mit [ ], Reihenfolge Grün, Rot, Blau.")
pruefe("Reines Rot", grb_bytes("#FF0000") == [0, 255, 0])

# %% md
## Aufgabe 2: Vom Byte zu Bits

Jedes Byte geht mit dem **höchsten Bit zuerst** raus (MSB first). 139 ist binär `10001011`, also wird zuerst eine 1 gesendet, dann drei Nullen und so weiter.

Schreib `bits(byte)`, das eine Liste aus 8 Einsen und Nullen liefert, höchstes Bit zuerst.

TIPP: `(byte >> 7) & 1` ist das höchste Bit, `(byte >> 0) & 1` das niedrigste. Rückwärts zählen geht mit `range(7, -1, -1)`: 7, 6, 5 … 0 (die -1 in der Mitte ist das Ende, das nicht mehr mitzählt). Oder: `format(byte, "08b")` gibt den Text `"10001011"`, und `[int(z) for z in ...]` macht daraus Zahlen.

# %% code
def bits(byte):
    return [(byte >> k) & 1 for k in range(7, -1, -1)]  # LÖSUNG
    #12? return [(byte >> k) & 1 for k in ...]   # TODO: k von 7 runter bis 0
    #3? ...   # TODO

# %% code
pruefe("139 = 10001011", bits(139) == [1, 0, 0, 0, 1, 0, 1, 1], f"Du hast {bits(139)}. Verkehrt herum? Dann zählst du von 0 hoch statt von 7 runter. Stehen Anführungszeichen drumherum? Dann fehlt int(...).")
pruefe("0 = acht Nullen", bits(0) == [0] * 8)
pruefe("255 = acht Einsen", bits(255) == [1] * 8)
alle = [b for byte in grb_bytes("#8B2BE2") for b in bits(byte)]
print("Lila auf der Leitung:", "".join(map(str, alle)), f"({len(alle)} Bit)")

# %% md
## Aufgabe 3: Bits als Impulse

Laut Datenblatt (WS2812B) dauert jedes Bit **1,25 µs**:

| Bit | Hoch (Pegel 1) | Tief (Pegel 0) |
|---|---|---|
| 0 | 0,40 µs | 0,85 µs |
| 1 | 0,80 µs | 0,45 µs |

Erlaubt sind jeweils ±0,15 µs. Der WS2813 im Grove-Ring ist verwandt, nennt in seinem Datenblatt aber andere Bereiche, zum Beispiel 0,22–0,38 µs für das kurze Hoch. Die 0,40 µs des WS2812B liegen knapp darüber. In der Praxis klappt es trotzdem, weil die Chips nur zwischen „deutlich kurz“ und „deutlich lang“ unterscheiden. Die Bibliothek in der Firmware nutzt die WS2812B-Zeiten. Schreib `impuls(bit)`, das `[(1, hoch_µs), (0, tief_µs)]` zurückgibt.

# %% code
def impuls(bit):
    return [(1, 0.80), (0, 0.45)] if bit else [(1, 0.40), (0, 0.85)]  # LÖSUNG
    #12? if bit == 1:
    #12?     return [(1, ...), (0, ...)]   # TODO
    #12? return [(1, ...), (0, ...)]       # TODO
    #3? ...   # TODO

# %% code
def gleich(a, b):
    return len(a) == len(b) and all(p == q and abs(x - y) < 1e-9 for (p, x), (q, y) in zip(a, b))


pruefe("0-Bit", gleich(impuls(0), [(1, 0.40), (0, 0.85)]), f"Du hast {impuls(0)}.")
pruefe("1-Bit", gleich(impuls(1), [(1, 0.80), (0, 0.45)]), f"Du hast {impuls(1)}.")
pruefe("Jedes Bit 1,25 µs", all(abs(sum(d for _, d in impuls(b)) - 1.25) < 1e-9 for b in (0, 1)))
erstes_byte = bits(grb_bytes("#8B2BE2")[0])
signal([s for b in erstes_byte for s in impuls(b)], f"Grün-Byte von Lila: {''.join(map(str, erstes_byte))}")

# %% md
## Aufgabe 4: Wie schnell ist der ganze Ring?

Nach dem letzten Bit muss die Leitung eine Weile tief bleiben (**Reset**). Erst dann übernehmen alle LEDs ihre neue Farbe gleichzeitig. Beim WS2813 im Grove-Ring sind das laut Datenblatt **mehr als 280 µs**.

Schreib `bild_us(anzahl_leds)`: Wie viele Mikrosekunden dauert ein komplettes Bild (alle Bits plus 280 µs Reset)? Gib nur diese eine Zahl zurück. Wie viele Bilder pro Sekunde damit höchstens möglich sind, rechnet die Prüfzelle aus.

TIPP: Anzahl · 24 Bit · 1,25 µs + 280.

# %% code
RESET_US = 280


def bild_us(anzahl_leds):
    return anzahl_leds * 24 * 1.25 + RESET_US  # LÖSUNG
    #12? return anzahl_leds * ... * ... + RESET_US   # TODO
    #3? ...   # TODO

# %% code
pruefe("20 LEDs = 880 µs", abs(bild_us(20) - 880) < 1e-6)
n = mein["leds"]
print(f"Dein Licht ({n} LEDs): {bild_us(n):.0f} µs pro Bild → höchstens {1e6 / bild_us(n):.0f} Bilder/s")
print("Die Firmware schickt etwa 50 Bilder pro Sekunde. Es bleibt also viel Luft für WLAN und Rechnen.")

# %% md
## Frage: Warum nicht einfach mit `delay()` die Bits wackeln?

`delay()` ist in der Mikrocontroller-Sprache der Befehl für „warte kurz“. Pin an, kurz warten, Pin aus: Das klingt einfach. Was passiert, wenn genau während eines Bits das WLAN dazwischenfunkt (eine Unterbrechung, Interrupt)?

ANTWORT: Dann wird ein Impuls länger als 0,15 µs Toleranz, die LED liest ein falsches Bit, und eine oder alle folgenden LEDs zeigen falsche Farben (Flackern). Deshalb erzeugt die Bibliothek das Signal beim ESP32 mit eigener Hardware (der RMT-Einheit), die unabhängig vom Rest exakt taktet. Beim ESP8266 sperrt sie Unterbrechungen, solange die Bits laufen, bei 20 LEDs etwa 0,6 ms pro Bild.

## Zum Schluss: 3,3 V gegen 5 V

Der Ring bekommt 5 V vom USB-Anschluss. Eine **1** auf der Datenleitung muss laut Datenblatt mindestens **0,7 · 5 V = 3,5 V** haben. Der ESP liefert aber nur **3,3 V**. In der Praxis klappt das mit kurzen Kabeln fast immer, weil die Eingänge toleranter sind als das Datenblatt verspricht. Flackert der Ring, hilft ein Pegelwandler, der 3,3 V auf 5 V hebt.

> **Im Studium:** Boolesche Algebra, Signale auf Kabeln und serielle Bussysteme sind Teil von **Elektronik** (3. Semester). Wie Geräte untereinander Daten austauschen, vertieft **Technische Informatik** (3. Semester).

**Weiter:** [4 · PWM und das Auge](04_pwm_und_auge.ipynb)
