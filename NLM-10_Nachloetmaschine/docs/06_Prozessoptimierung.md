# NLM-10 – Vorschläge zur experimentellen Optimierung des Lötprozesses

Ziel: in wenigen, gut geplanten Versuchen ein **robustes Prozessfenster** finden, das die mangelhaften Lötstellen sicher repariert, ohne neue Schäden (Mikrorisse, abgelöste Ribbons, Lotbrücken auf Fingern) zu erzeugen. Der manuelle Prozess (Flussmittelstift + Lötkolben 370 °C) ist die **Referenz**. Jede Versuchsreihe wird gegen ihn verglichen.

---

## 1 Qualitätsmerkmale (Zielgrößen) und Messmethoden

| Nr. | Zielgröße | Messmethode | Akzeptanz (Vorschlag) |
|---|---|---|---|
| Q1 | Haftung Ribbon–Pad | 180°- oder 90°-Abzugstest (Federwaage/Zugprüfer, 50–100 mm/min) an Teststreifen bzw. Ausschusszellen. Je Ribbon 3 Messstrecken | ≥ Referenz Handprozess. Üblich: ≥ 1 N/mm Ribbonbreite, kein Abriss ohne Lotbruch |
| Q2 | Mikrorisse / Zellbruch | Elektrolumineszenz (EL) vor und nach dem Nachlöten, gleiche Kameraeinstellung | keine neuen Risse, keine neuen dunklen Bereiche |
| Q3 | Lötbild | Sichtprüfung mit Lupe/Mikroskop: Meniskus an den Pads, Lotkugeln, Brücken auf Fingern, Flussmittelreste, Verfärbung | Bewertungsschema 1–5 mit Grenzmusterfotos |
| Q4 | Elektrisch | Serienwiderstand Rs aus IV-Kennlinie (Mini-Modul oder String auf Prüfstand), alternativ Vierleiter-Widerstand Ribbon–Pad | Rs ≤ Rs vor Nacharbeit; Streuung kleiner |
| Q5 | Thermische Belastung | Temperatur-Zeit-Verlauf am Pad (Feindraht-Thermoelement Typ K, 0,1 mm, unter dem Ribbon mit Kapton fixiert) | Peak ≥ Liquidus + 20 K für ≥ 0,3 s; Zellrückseite ≤ 250 °C |
| Q6 | Zuverlässigkeit (Validierung) | Mini-Module (4–6 Zellen), Temperaturwechsel TC50/TC200 und Damp-Heat nach IEC 61215, EL + Pmax vor/nach | ΔPmax ≤ Referenz |

## 2 Einflussgrößen (Faktoren) und sinnvolle Bereiche

| Faktor | Stellgröße an der Maschine | Bereich | Erwartete Wirkung |
|---|---|---|---|
| A Walzentemperatur | PID-Sollwert | 330–420 °C (Kupfer), +40–60 K bei Stahl/Fe | höher → bessere Benetzung, schneller; zu hoch → Flussmittel verbrennt, Cu-Erosion, Zellstress |
| B Vorschub | Firmware `v_process` | 3–25 mm/s | langsamer → längere Verweilzeit am Pad (≈ 3 mm Kontaktlänge / v) |
| C Anpresskraft je Ribbon | Federvorspannung Rändelmutter (Gesamtkraft ÷ 10) | 0,3–1,5 N | höher → besserer Wärmeübergang. Zu hoch → Bruchrisiko an Zellkanten |
| D Flussmittelmenge | Dochtüberstand (2–6 mm), Dochtmaterial, Flussmitteltyp | gering / mittel / hoch | zu wenig → Entnetzung. Zu viel → Reste, Spritzer |
| E Vorwärmung | Option Heizbett 60–120 °C oder Heißluft | aus / 80 / 110 °C | kleinerer Temperaturgradient → weniger Risse, höhere v möglich |
| F Steggeometrie | Walzenvariante (Drehteil) | Stegbreite 5 / 8 / 10 mm, Ø 32 / 40 | breiter und größer → längere Kontaktzone, weniger lageempfindlich |
| G Walzenwerkstoff/-oberfläche | Walzenvariante | Cu blank verzinnt / Cu chem. Ni / Cu galv. Fe / Reineisen | Wärmeübergang vs. Standzeit |
| H Bettauflage | PTFE direkt auf Alu / 1 mm Vollsilikon unter PTFE (R2-11) | hart / nachgiebig | nachgiebig → gleichmäßigere Kontaktkraft auf 10 Ribbons, weniger Wärmeabfluss ins Bett |
| I Zeit Flussmittel → Lot | Abstand 115 mm ÷ v | 5–30 s | Lösemittel muss abgedampft sein, sonst Spritzer |
| J Durchgänge | 1 oder 2 Überfahrten | 1 / 2 | 2. Durchgang verbessert ggf. Benetzung, verdoppelt Wärmeeintrag |

## 3 Messtechnik und Vorbereitung (vor den Versuchen)

1. **Temperatur der Walze** an jedem der 10 Stege mit einem Lötspitzen-Thermometer (z. B. Hakko FG-100 oder FG-101) im Leerlauf und direkt nach einer Überfahrt messen → Offset Sollwert/Stegtemperatur und Gleichmäßigkeit (Ziel ± 5 K) bestimmen. PID-Autotuning vorher durchführen.
2. **Kraft:** Präzisions-Küchenwaage (0,1 g) auf das Bett legen. Kalte Walze absenken und die Gesamtkraft ablesen. Federvorspannung so einstellen, dass die Gesamtkraft = Anzahl Ribbons × Sollkraft ist. Prüfen, ob beide Hälften gleich tragen: Waage einmal unter der linken, einmal unter der rechten Hälfte, Pendel wirkt.
3. **Temperatur am Pad:** 2–3 Feindraht-Thermoelemente auf einer Ausschusszelle unter dem Ribbon (Pad- und Zwischenpadbereich), Datenlogger ≥ 10 Hz. Liefert die Zeit über Liquidus je Parametersatz und ersetzt viele Abzugsversuche bei der Vorauswahl.
4. **Protokoll:** Die Firmware gibt je Durchlauf eine CSV-Zeile aus (Laufnummer, v, Stringlänge, Dauer, Abbruchgrund). Diese Zeile plus Sollwert, Kraft, Dochtüberstand und Flussmittelcharge in das Versuchsblatt (Kap. 7) übernehmen.
5. **Teststrings:** Für die Screening-Phase genügen kurze Strings (2–4 Zellen) aus Ausschuss. Am Bett lässt sich jede Stringlänge einstellen (Parameter `string_length`). Defekte Lötstellen gezielt erzeugen (z. B. Ribbon partiell abgehoben), um die Reparaturfähigkeit zu bewerten.

## 4 Versuchsplan

### Phase 1 – Thermische Charakterisierung (1 Tag)
- Walzentemperatur bei 330 / 370 / 410 °C. Je Stufe Pad-Temperaturverlauf bei v = 5 / 10 / 20 mm/s (9 Läufe auf einer instrumentierten Zelle).
- Ergebnis: Kennfeld „Peak-Temperatur und Zeit über Liquidus“ über (T, v). Damit lässt sich das Fenster für Phase 2 eingrenzen (Ziel: Liquidus + 20–60 K, 0,3–1,5 s).

### Phase 1b – Bettauflage (½ Tag)
Vergleich PTFE direkt auf Alu gegen 1 mm Vollsilikon unter dem PTFE (R2-11): Druckmessfolie (z. B. Fujifilm Prescale LLW) unter einem String, Walze kalt mit 8 N absenken. Wie gleichmäßig tragen die 10 Ribbons? Danach je 1 Lötversuch. Die bessere Variante für Phase 2 festlegen.

### Phase 2 – Screening (2–3 Tage)
Teilfaktorieller Plan 2^(5−1) (Auflösung V, 16 Läufe) + 3 Zentralpunkte, randomisierte Reihenfolge:

| Faktor | − | + |
|---|---|---|
| A Temperatur | 350 °C | 400 °C |
| B Vorschub | 6 mm/s | 15 mm/s |
| C Kraft je Ribbon | 0,5 N | 1,2 N |
| D Flussmittel | Docht 2 mm | Docht 5 mm |
| E Vorwärmung | aus | 100 °C (Heizbett oder Heißluft) |

Generator E = ABCD. Zielgrößen Q1, Q2, Q3 (Q5 stichprobenweise). Auswertung: Haupteffekte und 2-Faktor-Wechselwirkungen (Pareto-Diagramm). Erwartet werden die stärksten Effekte von A, B und der Wechselwirkung A×B, weil beide die Wärmemenge pro Pad bestimmen.
Ohne Heizbett kann E als „Heißluft“ oder in einer ersten Runde als 2^(4) mit 16 Läufen ohne E gefahren werden.

### Phase 3 – Prozessfenster (2 Tage)
Für die 2–3 signifikanten Faktoren ein zentral zusammengesetzter Plan (CCD, 13–20 Läufe), Antwortflächen für Q1 und Q2. Das **Prozessfenster** ist der Bereich, in dem Q1 ≥ Ziel und Q2 = „keine neuen Risse“ gelten. Als Arbeitspunkt die **Mitte** des Fensters wählen, nicht das Optimum am Rand.

### Phase 4 – Robustheit und Standzeit (laufend)
- Wiederholbarkeit: 10 volle Strings am Arbeitspunkt, EL vor/nach, Abzug an Stichproben.
- Störgrößen: Strings mit starkem Bow, verschiedene Ribbon-/Zellchargen, angehobene Ribbonenden.
- Standzeit der Walze: alle 50 Strings Stegdurchmesser messen (Bügelmessschraube) und Lötbild prüfen. Verschleißrate von Cu blank, Cu-Ni und Fe-beschichtet vergleichen (Faktor G).
- Dochte: Überstand und Flussmittelverbrauch je String protokollieren, Wechselintervall festlegen.

### Phase 5 – Validierung
Mini-Module (4–6 Zellen) aus Referenzprozess (Handlöten) und Maschinenprozess. TC50 → EL/IV → TC200 → EL/IV (oder internes Zuverlässigkeitsprogramm). Die Freigabe des Prozesses erfolgt intern bei Soltrac.

## 5 Konkrete Optimierungsideen (nach Aufwand sortiert)

| Idee | Aufwand | Erwarteter Nutzen |
|---|---|---|
| **Verfahrrichtung** konsequent „vom verlöteten zum freien Ribbonende“ (Wenden Ende über Ende) | keiner | weniger aufgeschobene Ribbonenden |
| **Reinigungszyklus** in der Parkstation nach jedem String (Firmware `clean_enabled`) | keiner | konstante Benetzung, weniger Lotkugeln |
| **Stege verzinnt halten**: in Pausen Walze auf 250–300 °C absenken (PID-Sollwert 2) und Stege mit Lot benetzt lassen | gering | weniger Oxidation, längere Standzeit |
| **Positionsabhängige Geschwindigkeit**: an Zellkanten bzw. Padpositionen langsamer (Firmware-Erweiterung, Padraster aus Zelllayout) | gering | mehr Wärme genau dort, wo Pads sitzen |
| **Zweiter Sollwert für Anfang/Ende** (Walze kühlt beim ersten Kontakt) | gering | gleichmäßiges Ergebnis an Zelle 1 |
| **Stegbreite/-profil**: 3 mm mit R2-Kontur für Runddraht, 7 mm für Flachribbon. Ggf. Längsrille als Führung | gering (Drehteil) | bessere Lot-Aufnahme und -Abgabe |
| **Stickstoffschleier**: Kupferrohr Ø6 mit Bohrungen vor der Walze, 5–10 l/min N₂ | gering | weniger Oxidation, bessere Benetzung, weniger Flussmittel nötig |
| **Heizbett 80–110 °C** (vorbereitet) | mittel | weniger Zellstress, höhere Geschwindigkeit, gleichmäßiger |
| **Fe-/Ni-beschichtete Stege** (Galvanik-Dienstleister) | mittel | deutlich längere Standzeit, wie Lötspitzen |
| **Dosierte Flussmittelzufuhr** (Mikropumpe/Ventil + Nadeln) statt Kapillar-Docht | mittel | definierte Menge, besser automatisierbar |
| **Einzelspitzen-Modul (Plan B)**, falls der Höhenausgleich der Stegwalze nicht reicht | mittel | individuelle Anpassung je Ribbon |
| **Niederhalter** (zurückgestellt, R2-21): Federstahl- oder Keramikfinger 2–4 mm hinter der Kontaktlinie am Walzenträger, nur wenn Versuche abhebende Ribbons zeigen | gering | Ribbon bis zum Erstarren auf dem Pad |
| **Walze weiterdrehen** (vordere Schelle lösen, 30–60°) statt nachdrehen | keiner | frische Stegzone, längere Standzeit |

## 6 Typische Fehlerbilder und erste Gegenmaßnahmen

| Fehlerbild | Wahrscheinliche Ursache | Maßnahme |
|---|---|---|
| Lot benetzt Pad nicht, Ribbon hebt ab | zu wenig Wärme (T zu niedrig, v zu hoch), Flussmittel verbraucht oder verbrannt | T +20 K oder v −30 %, Docht weiter heraus, Abstand Fluss→Lot prüfen |
| Lotkugeln, Spritzer | Lösemittel nicht abgedampft, zu viel Flussmittel | weniger Flussmittel, Vorwärmung, v senken (mehr Abdampfzeit) |
| Lotbrücken/Lot auf Fingern | Steg zu breit oder Freistich verzinnt, Walze zu tief | Freistiche säubern (nicht verzinnen), Tiefenanschlag prüfen, schmalere Stege |
| Mikrorisse an Zellkanten | Kraft zu hoch, Kantenstoß beim Absenken, Temperaturschock | Kraft senken, `lower_ramp_ms` erhöhen, Absenken nicht über einer Kante, Vorwärmung |
| Ungleich: eine Seite gut, andere schlecht | Pendel klemmt, Walze nicht parallel, Temperaturgefälle (Patronenende) | Pendel prüfen (Freigängigkeit), Temperatur je Steg messen, Patrone mittig |
| Ribbonenden werden aufgeschoben | falsche Laufrichtung, Ende nicht verlötet | Wendeschema einhalten, Niederhalter aktiv |
| String wandert mit | Klemmleiste nicht gesetzt, Bett zu glatt | Klemmleiste verwenden, Kraft prüfen, ggf. Glasgewebe ohne PTFE testen |

## 7 Versuchsblatt (Vorlage)

| Lauf | Datum | String-ID | T-Soll [°C] | T-Steg gemessen [°C] | v [mm/s] | F gesamt [N] | Docht [mm] | Flussmittel/Charge | Vorwärmung | Walze (Var./Strings) | Niederhalter | Q1 [N/mm] | Q2 EL | Q3 (1–5) | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | | | | | | | |

Hinweise: Reihenfolge randomisieren. Vor jeder Versuchsreihe die Walze reinigen und die Stegtemperatur messen. Absaugung der Lötdämpfe (Flussmittelrauch) verwenden.
