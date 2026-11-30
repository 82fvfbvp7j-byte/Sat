# NLM-10 Nachloetmaschine - Steuerungsfirmware

## Zweck

Firmware fuer den Prototyp der **NLM-10 Nachloetmaschine**. Die Maschine loetet die 10 Zellverbinder
(Ribbons) eines Solarzellen-Strings (14 Halbzellen Suniva ARTisun M10R, ca. 1312 mm) nach. Ein Portal (Gantry) faehrt auf
V-Rollen entlang des Bettes (NEMA17 + GT2-Riemen, 20 Zaehne = 40 mm/Umdrehung). Am Portal haengen drei
Werkzeugmodule mit eigener Vertikalfuehrung, jedes von einem Servo gehoben bzw. freigegeben:

1. **Flussmittel** (Filzdochte, vorlaufend)
2. **Loetbalken** (ca. 370 Grad C, Temperatur regelt ein **eigener** PID-Regler, nicht diese Firmware)
3. **Niederhalter** (Rollen, nachlaufend) - **optional**, im ersten Prototyp **nicht verbaut** (`hd_enabled = 0`)

Bearbeitungsrichtung ist +X (weg vom Referenzschalter). Der Kontaktpunkt jedes Werkzeugs liegt bei
`x + Offset` (x = Gantryposition, x = 0 am Referenzschalter).

> **Keine Sicherheitsfunktion.** Diese Firmware ist ausdruecklich **keine** Sicherheitsfunktion. Der
> NOT-AUS ist hartverdrahtet und trennt die Motorversorgung unabhaengig vom Programm. STOP-Taster,
> Endschalter und Softlimits in der Firmware sind Betriebsfunktionen, kein Personen- oder
> Maschinenschutz. Die Servos behalten ihre Versorgung bei **NOT-AUS** (Entwurfsentscheidung), damit
> die Werkzeuge noch angehoben werden koennen.
>
> **Netzausfall (Design-Review-Hinweis):** Faellt die Netzspannung aus, verlieren auch die Servos ihre
> Versorgung. Die Werkzeuge **fallen dann auf das Produkt** (der Hebel gibt sie frei); die Firmware kann
> in diesem Fall nichts mehr anheben. Nur bei NOT-AUS (Servos weiter versorgt) hebt die Firmware die
> Werkzeuge an. Die Mechanik muss einen Netzausfall ohne Beschaedigung von Zelle und Balken ertragen
> (z. B. kurze Kontaktzeit, Waermeabfuhr), oder die Servoversorgung braucht eine Pufferung (USV/Kondensator).

## Toolchain und Bibliotheken

| Komponente | Version |
|---|---|
| arduino-cli | 1.1.1 |
| Board-Paket `esp32:esp32` (Espressif, Arduino-ESP32) | 4.0.0 |
| Board (FQBN) | `esp32:esp32:esp32` (ESP32 Dev Module, passt zum DevKitC/WROOM-32E) |
| FastAccelStepper | 2.0.1 |
| ESP32Servo | 3.2.1 |
| U8g2 | 2.36.19 |
| Preferences, Wire | 4.0.0 (Teil des Board-Pakets) |

Board-Manager-URL: `https://espressif.github.io/arduino-esp32/package_esp32_index.json`

## Dateien

| Datei | Inhalt |
|---|---|
| `NLM10_Steuerung/NLM10_Steuerung.ino` | Zustandsautomat, Fahrbefehle, Sicherheitspruefungen, serielle Befehle |
| `NLM10_Steuerung/config.h` | Pins, feste Konstanten, Standardwerte der Parameter |
| `NLM10_Steuerung/params.h/.cpp` | Parameterliste, NVS-Speicherung |
| `NLM10_Steuerung/eingaenge.h/.cpp` | entprellte Eingaenge |
| `NLM10_Steuerung/encoder.h/.cpp` | Drehgeber (Interrupt-Quadraturdecoder) |
| `NLM10_Steuerung/werkzeuge.h/.cpp` | 3 Servos mit Winkeln oben/unten/Park und langsamer Absenkrampe |
| `NLM10_Steuerung/zaehler.h/.cpp` | persistente Zaehler (Laeufe, Loetkontakt-Weg) im NVS |
| `NLM10_Steuerung/anzeige.h/.cpp` | OLED (nicht blockierend) und Encoder-Menue |

## Pinbelegung

| Funktion | GPIO | Hinweis |
|---|---|---|
| Schrittmotor STEP | 25 | TMC2209 Standalone, MS1/MS2 fest auf 1/8 |
| Schrittmotor DIR | 26 | |
| Schrittmotor EN | 27 | aktiv LOW |
| Servo Flussmittel | 18 | 50 Hz, 500..2500 us |
| Servo Loetbalken | 19 | |
| Servo Niederhalter | 23 | |
| Endschalter HOME | 32 | Oeffner (NC) nach GND, INPUT_PULLUP, HIGH = ausgeloest/Kabelbruch |
| Endschalter END | 33 | wie HOME |
| Taster START | 13 | Schliesser (NO) nach GND, Pull-up, LOW = gedrueckt |
| Taster STOP | 14 | Oeffner (NC) nach GND, Pull-up, HIGH = gedrueckt/Kabelbruch |
| Taster JOG- | 16 | NO nach GND, Pull-up |
| Taster JOG+ | 17 | NO nach GND, Pull-up |
| Encoder A | 4 | interner Pull-up |
| Encoder B | 34 | nur Eingang, **externer** Pull-up 10k |
| Encoder-Taster | 35 | nur Eingang, **externer** Pull-up, LOW = gedrueckt |
| OLED SDA / SCL | 21 / 22 | SSD1306 128x64, I2C 0x3C, 3,3 V |
| ESTOP_OK | 36 | nur Eingang, externer Pull-up; LOW = OK, HIGH = NOT-AUS |
| TEMP_OK | 39 | nur Eingang, externer Pull-up; LOW = Temperatur im Band (Alarmkontakt des PID-Reglers) |

## Hinweise zur Verdrahtung der Eingaenge

- **GPIO 34, 35, 36, 39 sind reine Eingaenge ohne internen Pull-up.** Die externen Pull-ups (z. B. 10 kOhm
  nach 3,3 V) muessen bestueckt sein, sonst schwimmen die Eingaenge (Encoder B, Encoder-Taster, ESTOP_OK, TEMP_OK).
- **Oeffner (NC) fuer STOP und Endschalter:** Ein Kabelbruch oder ein gezogener Stecker liest als HIGH
  und wird wie "ausgeloest" behandelt (Fail-Safe-Verhalten). Ein STOP-Taster mit Kabelbruch blockiert daher
  jede Fahrt (Anzeige "STOP-Taster aktiv!").
- **Schliesser (NO) fuer START, JOG+/-:** gegen GND schalten, interner Pull-up, LOW = gedrueckt.
- **ESTOP_OK** wird von der hartverdrahteten NOT-AUS-Schaltung geliefert. HIGH heisst: NOT-AUS gedrueckt,
  Motorspannung ist bereits getrennt.
- **TEMP_OK** ist der potentialfreie Alarmkontakt des separaten PID-Reglers, LOW = Balken im Temperaturband.
- Empfehlung: EN (GPIO 27) mit einem Pull-up (10k nach 3,3 V) versehen, damit der Treiber waehrend des
  Resets gesperrt bleibt. Die Firmware setzt EN als allererstes auf HIGH (gesperrt).
- Alle Eingaenge werden softwareseitig entprellt (Taster 20 ms, STOP 10 ms, Endschalter/NOT-AUS 5 ms).
- Der Endschalter HOME wird bei x = 0 ausgeloest. Die untere Softgrenze liegt deshalb bei 0,5 mm.

## Parameter

Alle Parameter liegen im NVS (Namespace `nlm10`), sind per Encoder-Menue und seriell aenderbar und werden
erst mit **Speichern** (Menue) bzw. `save` (seriell) dauerhaft abgelegt. Ein `*` hinter dem Zustand in
Zeile 1 der Anzeige zeigt ungespeicherte Aenderungen. Aenderungen sind nur im Stillstand moeglich.
Aendert man `steps_per_mm` oder `dir_invert`, wird die Position ungueltig und es ist eine neue
Referenzfahrt noetig.

| Name | Default | Bereich | Bedeutung |
|---|---|---|---|
| `steps_per_mm` | 40 | 5 .. 400 | Schritte pro mm Gantryweg |
| `dir_invert` | 0 | 0 .. 1 | Drehrichtung invertieren (0/1) |
| `v_process` | 10 | 0.5 .. 40 | Prozessgeschwindigkeit mm/s |
| `v_rapid` | 60 | 1 .. 100 | Eilgang mm/s |
| `v_jog` | 20 | 1 .. 60 | Tippbetrieb mm/s |
| `v_home` | 15 | 1 .. 40 | Referenzfahrt mm/s |
| `accel_process` | 200 | 10 .. 2000 | Beschleunigung Prozess mm/s^2 |
| `accel_rapid` | 400 | 10 .. 2000 | Beschleunigung Eilgang mm/s^2 |
| `x_max` | 1720 | 100 .. 3000 | Softlimit oben (x max) mm |
| `x_park` | 10 | 0 .. 3000 | Parkposition mm |
| `x_string_start` | 160 | 0 .. 3000 | Maschinen-x des Stringanfangs mm |
| `string_length` | 1312 | 10 .. 3000 | Stringlaenge mm |
| `off_flux` | 115 | -500 .. 500 | Offset Kontaktpunkt Flussmittel mm |
| `off_solder` | -10 | -500 .. 500 | Offset Kontaktpunkt Loetbalken mm |
| `off_hd` | -60 | -500 .. 500 | Offset Kontaktpunkt Niederhalter mm (nur mit `hd_enabled = 1`) |
| `margin_in` | 3 | -20 .. 50 | Absenken so weit im String mm |
| `margin_out` | 3 | -20 .. 50 | Anheben so weit vor Stringende mm |
| `t_servo_ms` | 400 | 0 .. 3000 | Servo-Absenkzeit ms (Vorhalt v*t) |
| `ang_flux_up` | 30 | 0 .. 180 | Servo Fluss oben Grad |
| `ang_flux_down` | 150 | 0 .. 180 | Servo Fluss unten Grad |
| `ang_flux_park` | 150 | 0 .. 180 | Servo Fluss Park Grad (Dochte in der Kappe) |
| `ang_solder_up` | 30 | 0 .. 180 | Servo Loeten oben Grad |
| `ang_solder_down` | 150 | 0 .. 180 | Servo Loeten unten Grad |
| `ang_solder_park` | 120 | 0 .. 180 | Servo Loeten Park Grad (Balken schwebt knapp ueber der Messingwolle) |
| `ang_hd_up` | 30 | 0 .. 180 | Servo Niederhalter oben Grad |
| `ang_hd_down` | 150 | 0 .. 180 | Servo Niederhalter unten Grad |
| `ang_hd_park` | 30 | 0 .. 180 | Servo Niederhalter Park Grad (oben) |
| `lower_ramp_ms` | 500 | 0 .. 5000 | Absenkrampe ms (0 = sofort) |
| `temp_ok_required` | 1 | 0 .. 1 | Start nur mit TEMP_OK (0/1) |
| `clean_enabled` | 1 | 0 .. 1 | Reinigungszyklus im Park (0/1) |
| `clean_cycles` | 3 | 0 .. 20 | Anzahl Reinigungshuebe |
| `clean_stroke` | 8 | 1 .. 50 | Reinigungshub +/- mm |
| `park_tools_down` | 1 | 0 .. 1 | Werkzeuge im Park auf ihrem **Parkwinkel** (0/1); 0 = im Park alle oben |
| `hd_enabled` | 0 | 0 .. 1 | Niederhaltermodul vorhanden (0/1), siehe unten |
| `temp_lost_abort_ms` | 3000 | 0 .. 60000 | TEMP_OK im Prozess so lange weg (ms) -> Abbruch; 0 = nur Warnung |

**Drei Servowinkel pro Werkzeug:** *oben* (angehoben, Fahrstellung), *unten* (Kontakt am Produkt, Modul
schwimmt frei) und *Park* (Stellung in der Parkposition). Im Zustand PARKED mit `park_tools_down = 1` fahren
die Werkzeuge auf ihren **Parkwinkel** (nicht auf "unten"): Fluss 150 = Dochte in der Kappe, Loeten 120 =
Balken schwebt knapp ueber der Messingwolle, Niederhalter 30 = oben. Der Reinigungszyklus senkt **nur den
Loetbalken** auf seinen Winkel *unten* fuer die Wischhuebe und faehrt ihn danach wieder auf seinen Parkwinkel
(Fluss und Niederhalter sind waehrend der Reinigung oben, danach auf Park). Die Parkwinkel muessen bei der
Inbetriebnahme eingelernt werden. Anzeige: `ab` = unten, `pk` = Park, `auf` = oben.

**Niederhalter optional (`hd_enabled`):** Das Modul entfaellt im ersten Prototyp. Bei `hd_enabled = 0`
(Standard) wird der Niederhalter-Servo nie auf "unten" oder Park gefahren (bleibt oben; Menue und `servo hd
down|park` lehnen es ab, nur die Winkel-Vorschau bleibt moeglich), der Prozess ignoriert ihn und das
**Prozessende** richtet sich nach dem **Loetbalken**: Ende, wenn der Loeter-Kontaktpunkt 10 mm hinter dem
Stringende liegt (`x_ende = x_string_start + string_length + 10 - off_solder`). Bei `hd_enabled = 1` gilt
das bisherige Verhalten (Niederhalter wird abgesenkt/angehoben, Prozessende nach seinem Kontaktpunkt,
`off_hd`).

**Pruefung `x_bereit`:** `x_bereit = x_string_start - off_flux - 10` muss >= 0,5 sein. Mit den Standardwerten
(160 - 115 - 10) ergibt sich 35 mm, in Ordnung. Prozessende mit den Standardwerten (hd_enabled = 0):
160 + 1312 + 10 + 10 = 1492 mm <= `x_max` 1720; mit `hd_enabled = 1`: 160 + 1312 + 10 + 60 = 1542 mm.

Zur Vorhaltezeit: Das Absenken eines Werkzeugs wird um `v_process * t_servo_ms` vorgezogen. `t_servo_ms`
sollte die gemessene Zeit vom Absenkbefehl bis zum Aufsetzen sein (inklusive `lower_ramp_ms`).

Feste Konstanten (nur in `config.h`): Bremsrampe bei STOP 1000 mm/s^2, Freifahren 5 mm, langsame
Zweitanfahrt 2 mm/s, Reinigungsgeschwindigkeit 20 mm/s, Vorlauf zur Startposition 10 mm,
Prozess-Ueberlauf hinter dem Stringende 10 mm, Encoder 4 Flanken pro Rastung.

## Ablauf (Zustaende)

| Zustand | Bedeutung |
|---|---|
| BOOT | Start, wartet auf ESTOP_OK |
| NEED_HOME | Position unbekannt - Anzeige "START = Referenzfahrt" |
| HOMING | Referenzfahrt: mit `v_home` zum Schalter, 5 mm zurueck, mit 2 mm/s erneut, dort x = 0 |
| ZUM_PARK | Fahrt nach `x_park` (vorher alle Werkzeuge hoch) |
| REINIGUNG | nur Loetbalken auf "unten", `clean_cycles` mal `+/-clean_stroke` mit 20 mm/s, danach Balken zurueck auf Parkwinkel |
| PARKED | geparkt, Werkzeuge ggf. auf Parkwinkel (`park_tools_down`), bereit fuer START |
| START_VORB | alle Werkzeuge hoch, Eilgang nach `x_bereit = x_string_start - off_flux - 10` |
| PROZESS | Fahrt mit `v_process`, jedes Werkzeug einzeln absenken/anheben (Niederhalter nur mit `hd_enabled = 1`) |
| RUECKFAHRT | Prozessende: alle hoch, Eilgang zum Park, ggf. Reinigung |
| STOPPED | nach STOP-Taster, START faehrt zum Park (bzw. referenziert, falls Position unbekannt) |
| NOTAUS | ESTOP_OK verloren, danach neue Referenzfahrt noetig |
| FEHLER | Endschalter unerwartet / Referenzfehler, START quittiert (-> NEED_HOME) |

Prozess pro Werkzeug (Kontaktpunkt `k = x + off`):
- **Absenken**, wenn `k >= x_string_start + margin_in - v_process * t_servo_ms / 1000`
- **Anheben**, wenn `k >= x_string_start + string_length - margin_out`
- **Prozessende**, wenn der Kontaktpunkt 10 mm hinter dem Stringende liegt: bei `hd_enabled = 0` der des
  **Loetbalkens** (`x_ende = x_string_start + string_length + 10 - off_solder`), bei `hd_enabled = 1` der des
  Niederhalters (`... - off_hd`). Vor dem Start wird geprueft, dass
  `x_bereit >= 0.5` und `x_ende <= x_max` gilt, sonst Meldung "Bereich ungueltig".

Sicherheitsverhalten:
- **STOP** (Taster oder `stop`): **zuerst** alle Werkzeuge heben, **dann** den Motor schnell bremsen -> STOPPED.
- **TEMP_OK-Verlust im Prozess:** Ist `temp_ok_required = 1` und TEMP_OK laenger als `temp_lost_abort_ms`
  (Standard 3000 ms) durchgehend weg, wird der Prozess **wie STOP** abgebrochen (erst alle Werkzeuge heben,
  dann bremsen -> STOPPED, Abbruchgrund `TEMP_VERLOREN` in der CSV-Zeile). Kehrt TEMP_OK vorher zurueck,
  beginnt die Zeit neu. `temp_lost_abort_ms = 0`: nur Warnung (Meldung), kein Abbruch.
- **ESTOP_OK weg (NOT-AUS):** Werkzeuge heben, Motor hart stoppen (`forceStop`), Treiber freigeben -> NOTAUS;
  nach Wiederkehr von ESTOP_OK ist eine Referenzfahrt noetig. Das Heben funktioniert nur, weil die Servos
  bei NOT-AUS weiter versorgt sind.
- **Netzausfall:** Servos stromlos, Werkzeuge **fallen auf das Produkt**; die Firmware kann nicht eingreifen
  (siehe Hinweis am Anfang).
- **Endschalter** END bzw. HOME ausgeloest, waehrend sich der Schlitten auf ihn zubewegt (HOME nicht bei der
  Referenzfahrt): Werkzeuge hoch, Motor hart stoppen -> FEHLER (Position ungueltig).
- **Softlimits** 0,5 .. `x_max` gelten fuer alle Fahrten, sobald referenziert.
- Beim Tippen oder bei `jog`/`goto` werden vorher automatisch alle Werkzeuge gehoben.

Lauf-Protokoll: Pro Durchgang wird eine CSV-Zeile auf Serial ausgegeben (Kopfzeile beim Start):
`CSV;lauf;v_process_mm_s;string_laenge_mm;start_s;ende_s;dauer_s;abbruch`
Zeiten in Sekunden seit Einschalten (Prozessfahrt). Abbruchgrund: `keiner`, `STOP`, `NOTAUS`,
`TEMP_VERLOREN`, `Endschalter`, `Home-Schalter`, ...

**Zaehler (NVS, Namespace `nlm10cnt`, bleiben bei "Werkseinstellung" erhalten):**
`runs_total` = abgeschlossene Laeufe (Prozess bis zum regulaeren Ende; Abbrueche zaehlen nicht),
`solder_contact_m` = Weg in Metern, den der Loetbalken waehrend des Prozesses abgesenkt (Sollzustand
"unten") zurueckgelegt hat; Reinigungshuebe zaehlen nicht. Gespeichert wird am Ende jedes Laufs und bei
STOP/Abbruch, jeweils erst im Motorstillstand (kein Flash-Schreiben waehrend der Fahrt). Heizstunden
werden **nicht** erfasst (kein Eingang dafuer). Seriell: `counters` zeigt sie, `counters reset JA` setzt
beide auf 0; im Menue zeigt der Eintrag "Zaehler" die Laeufe (nur Anzeige).

## Bedienung

- **START** (Taster 13): je nach Zustand Referenzfahrt, Prozess, Fahrt zum Park oder Fehler quittieren.
  Der Prozess startet nur mit TEMP_OK, wenn `temp_ok_required = 1` (sonst Meldung "Temp nicht OK").
- **STOP** (Taster 14): siehe oben.
- **JOG-/JOG+** (Taster 16/17): Tippbetrieb solange gedrueckt, `v_jog`; mit gleichzeitig gehaltenem
  Encoder-Taster dreifache Geschwindigkeit. Moeglich in NEED_HOME, PARKED, STOPPED und FEHLER (im Fehlerfall
  zum Freifahren vom Schalter). Softlimits nur nach Referenzfahrt.
- **Encoder:** Drehen oeffnet das Menue, Druecken waehlt/aendert. Schnelles Drehen = groessere Schritte.
  Das Menue schliesst nach 20 s Inaktivitaet. Waehrend einer Fahrt ist es gesperrt.

Anzeige (128x64, nur ASCII): Zeile 1 Zustand, Zeile 2 x-Position und Geschwindigkeit, Zeile 3 Werkzeuge
(F/L/N = Fluss/Loeten/Niederhalter, auf/ab/pk) und Temperaturflag (T:OK / T:--), Zeile 4 Hinweis, Menue oder Meldung.
Ohne angeschlossenes Display laeuft die Steuerung weiter (Warnung auf Serial).

### Menuebaum

```
<< Menue Ende
Fluss auf/ab            (Taste = umschalten)
Loeten auf/ab
Niederh. auf/ab
Alle auf
Geschw. [mm/s]          (v_process)
Stringlaenge            (string_length)
Teach Stringanfang      (x_string_start = x + off_solder)
Teach Park              (x_park = x)
Offsets >               Off. Fluss / Off. Loeten / Off. Niederh.
Servo-Winkel >          Wi. Fluss auf/ab/park, Wi. Loeten auf/ab/park, Wi. Niederh. auf/ab/park  (Live-Vorschau)
Reinigung >             Reinigung an/aus, Zyklen, Hub [mm], Jetzt reinigen
Zaehler                 (nur Anzeige: abgeschlossene Laeufe)
Niederh. aktiv          (hd_enabled)
Temp-Freigabe           (temp_ok_required)
Motor frei              (2x druecken; Treiber aus, danach NEED_HOME)
Werkseinstellung        (2x druecken; Defaults laden und speichern)
Speichern
```

Parameter werden mit Tastendruck zum Editieren ausgewaehlt (Rahmen), Drehen aendert den Wert,
erneuter Druck uebernimmt ihn. In "Servo-Winkel" faehrt der Servo waehrend des Drehens live auf den Winkel
(Absenken mit Rampe).

## Serielle Befehle (115200 Baud, zeilenweise, Gross-/Kleinschreibung egal)

| Befehl | Wirkung |
|---|---|
| `help` | Befehlsliste |
| `status` | Zustand, Position, Werkzeuge, Eingaenge |
| `get` | alle Parameter mit Beschreibung |
| `set <name> <wert>` | Parameter setzen (Bereichspruefung, nur im Stillstand) |
| `save` | Parameter im NVS speichern |
| `home` | Referenzfahrt |
| `start` | wie START-Taste |
| `stop` | wie STOP-Taste |
| `park` | zur Parkposition fahren (referenziert, PARKED/STOPPED) |
| `jog <mm>` | relative Fahrt mit `v_jog` (Werkzeuge werden vorher gehoben) |
| `goto <x>` | absolute Fahrt mit `v_rapid` (nur referenziert) |
| `servo <flux\|solder\|hd> <up\|down\|park\|winkel>` | Servo heben, senken, parken oder auf Winkel 0..180 fahren (Niederhalter bei `hd_enabled = 0` nur `up`/Winkel) |
| `counters` | Zaehler anzeigen (Laeufe, Loetkontakt-Weg in m) |
| `counters reset JA` | Zaehler auf 0 setzen (ohne `JA` nur Hinweis) |
| `motor off` | Treiber abschalten, Position ungueltig |

Zustandswechsel erscheinen als `[ZUSTAND] A -> B`, Meldungen als `[MELDUNG] ...`, Fehler als `[FEHLER] ...`.

## Inbetriebnahme (Firmware)

1. **Erststart ohne Mechanik-Risiko:** Motorversorgung aus, Firmware flashen, `status` pruefen. Alle Eingaenge
   einzeln betaetigen (STOP, Endschalter, NOT-AUS, TEMP_OK) und in `status` kontrollieren.
2. **Servowinkel einlernen** (ohne Zellen im Bett): Menue "Servo-Winkel" oder seriell
   `servo flux 40`, `servo flux 130` usw. Winkel "oben" so waehlen, dass das Modul sicher angehoben ist;
   Winkel "unten" so, dass der Servoarm vom Modul wegfaehrt und das Modul frei schwimmt; Winkel "Park" so,
   dass die Dochte in der Kappe stehen (Fluss), der Balken knapp ueber der Messingwolle schwebt (Loeten) bzw.
   der Niederhalter oben bleibt. Fuer jedes Modul wiederholen (Niederhalter nur mit `hd_enabled = 1`), dann `save`.
3. **Drehrichtung pruefen:** `home` mit niedrigem `v_home` und Hand am NOT-AUS. Faehrt der Wagen vom
   Referenzschalter weg, `dir_invert` umstellen (`set dir_invert 1`) und neu referenzieren.
4. **steps_per_mm pruefen:** nach der Referenzfahrt `goto 1000` (oder 1000 mm per `jog 1000` ab x = 0),
   den tatsaechlichen Weg mit Massband messen. Neuer Wert = `steps_per_mm * 1000 / gemessen`
   (Rechenwert theoretisch 200 * 8 / 40 = 40). Mit `set steps_per_mm <wert>` setzen, `save`, neu referenzieren.
   Ggf. `x_max` unterhalb des Endschalters einstellen.
5. **Stringanfang einlernen:** Referenzfahrt, dann mit JOG die Kontaktlinie des **Loetbalkens** auf die erste
   Zellkante des Strings fahren, Menue "Teach Stringanfang" (setzt `x_string_start = x + off_solder`).
   `string_length` pruefen (Menue "Stringlaenge").
6. **Offsets pruefen:** Kontaktpunkte `off_flux`, `off_solder`, `off_hd` im Menue "Offsets" mit der
   Konstruktion abgleichen.
7. **Park einlernen:** Wagen so fahren, dass Flussdochte in der Kappe und Loetbalken im Messingwolle-Tray
   stehen (Servos auf Parkwinkel), Menue "Teach Park", dann "Speichern". Die Reinigung senkt den Balken dafuer
   kurz auf "unten" und faehrt ihn wieder auf den Parkwinkel zurueck.
8. **Trockenlauf:** ohne String, Balken kalt (`temp_ok_required` = 0), `v_process` niedrig; Absenk- und
   Anhebepunkte beobachten, `t_servo_ms`, `margin_in`, `margin_out` und `lower_ramp_ms` anpassen.
9. Erst danach mit Balken auf Temperatur (`temp_ok_required` = 1) und Probestring fahren.

Hinweis: Das schnelle Abbremsen bei STOP (1000 mm/s^2) und das Referenzverhalten sind nur kompiliert, nicht am
Prototyp getestet; sie muessen bei der Inbetriebnahme geprueft werden.

## Kompilieren

```
export PATH=/home/user/tools/arduino-cli:$PATH
export ARDUINO_DIRECTORIES_DATA=/home/user/tools/ard-data ARDUINO_DIRECTORIES_USER=/home/user/tools/ard-user
arduino-cli compile --fqbn esp32:esp32:esp32 --warnings all --build-path /home/user/tools/build/NLM10 \
  /home/user/Sat/NLM-10_Nachloetmaschine/firmware/NLM10_Steuerung
```

(arduino-cli 1.1.1, Board-URL ueber `arduino-cli config add board_manager.additional_urls ...` gesetzt,
Bibliotheken per `arduino-cli lib install FastAccelStepper ESP32Servo U8g2`.)

Ergebnis (Warnungen aus dem Sketch: keine; die Bibliothek ESP32Servo 3.2.1 meldet eigene
"unused variable"-Warnungen):

```
Sketch uses 435088 bytes (33%) of program storage space. Maximum is 1310720 bytes.
Global variables use 29704 bytes (9%) of dynamic memory, leaving 297976 bytes for local variables. Maximum is 327680 bytes.
```
