# NLM-10 – Umsetzung Design-Review 2 (Revision B)

Bezug: [03_Designreview_DR2_Bericht.md](03_Designreview_DR2_Bericht.md) (unabhängiger Reviewer, 48 Befunde: 6 kritisch, 15 hoch, 20 mittel, 7 gering).
Stand nach Überarbeitung: **Revision B**, 2026-11-30. Nachweis der Geometrie: [cad/kollisionspruefung.md](../cad/kollisionspruefung.md) (9 Stellungen, keine Durchdringungen, Abstandsprüfung < 2 mm).

Status: ✅ umgesetzt · 🟡 teilweise / im Versuch zu bestätigen · ➖ bewusst nicht umgesetzt (mit Begründung)

## Die wichtigsten Änderungen

1. **Hubeinheit neu:**
   - eine Profilschiene MGN12 + Wagen MGN12H je Modul statt zwei Wellen und vier Gleitlagern,
   - die Hubnase liegt **mittig** über der Schiene, der Servohebel drückt dort,
   - Wälzführung: keine Klemmgefahr, Reibhysterese < 0,2 N statt ± 3,5–5 N.
   Entfallen sind Führungsblock NLM-302, Kopfleiste NLM-304, vier Wellen und zwölf Gleitlager.
2. **Lötwalze neu gelagert:**
   - zwei Edelstahl-Bandschellen statt Stiften mit Gewinde im Kupfer,
   - vorn klemmend (Festlager, verdrehsicher, zum Weiterdrehen der Walze lösbar), hinten mit Spiel (Loslager),
   - thermisch entkoppelt, keine tragenden Gewinde im Kupfer.
   Walzenwerkstoff:
   - CuTeP (zerspanbar), Stege Ø32 × 8 mm, Freistiche 3 mm tief,
   - Stegteilung kalt 17,199 mm, damit die Stege bei 370 °C genau auf der Busbarteilung 17,30 mm (Suniva M10R) liegen,
   - Ausdrückbohrung für die Patrone, kurzes radiales Thermoelement.
3. **Niederhaltermodul entfällt** im ersten Prototyp (ein Drittel weniger Fertigungsteile). Die Schnittstelle (−X-Seite des Löt-Quertraegers, dritter Servokanal in Firmware und Elektrik) bleibt frei.
4. **Elektrische Sicherheit:**
   - Heizung allpolig über zwei Schützpole,
   - FI/LS Typ A C16, Netzleitung 3G1,5,
   - AL1 395 °C (unter der Zündtemperatur von Isopropanol),
   - Bimetall-Zweitschutz am Walzenträger,
   - Hochtemperatur-PE an der Walze, Träger separat geerdet.
5. **Rahmen und Portal:**
   - Schienen 7 mm weiter außen (Platz für die Rollenmuttern),
   - Bohrbilder Stirnplatte, Motor- und Umlenkhalter vereinheitlicht,
   - neuer Riemenspanner (Rollengabel beidseitig gefasst, Spannlippe), zweiteilige Riemenklemme mit Zahnprofil,
   - Haube mit Absaugstutzen.
6. **Flussmittel:** gefräster Aluminiumtank, max. 40 ml Füllung. Dochte in Röhrchen, damit der Tank über die Klemmleiste passt.

## Befund für Befund

| ID | Schwere | Status | Umsetzung |
|---|---|---|---|
| R2-01 | kritisch | ✅ | Wangen NLM-403/404 entfallen. Lagerung in Bandschellen NLM-408 (Festlager) / NLM-409 (Loslager, Innen-Ø 26,3). |
| R2-02 | kritisch | ✅ | MGN12H-Wälzführung, Hubnase mittig über der Schiene (NLM-303). Servo greift auf der Schienenachse an. |
| R2-03 | hoch | ✅ / 🟡 | Reibung der Führung vernachlässigbar. Kabelkräfte über freie Schlaufen ab Walzenträger (R2-15). Anpresskraft in Heb- und Senkrichtung messen (Anleitung 4.4). |
| R2-04 | kritisch | ✅ | Einheitliches Bohrbild Y 198/226 × Z −5/45 in NLM-101/106/107. Kettenauflage mit Senkschrauben bündig (unter Motorhalter). Stirnplatte = 2 × Gleichteil NLM-101. |
| R2-05 | kritisch | ✅ | Kabeldurchführung auf Z 70…108 verkleinert. Kettenhalter-Gewinde bei Z 137, Klemmenkasten bei Z 175/205, beide außerhalb des Fensters. |
| R2-06 | kritisch | ✅ | RAIL_Y 138 → 145. Rollenschrauben M5 × 35 + Sicherungsmutter jetzt im CAD und in der Prüfung. Abstand Schraubenende–Bettkante ≈ 5 mm. Muttern vor der Bettmontage anziehen (Anleitung 3.4). |
| R2-07 | hoch | ✅ | entfällt mit R2-21. |
| R2-08 | kritisch | ✅ | -K1 Pole 1/2 (L) und 3/4 (N). Heizbett-Option über eigenes Schütz -K3. Elektrokonzept 2.1 korrigiert. |
| R2-09 | hoch | ✅ | Helicoil M4 (Edelstahl) in der vorderen Stirnseite, Ni-Kabelschuh, Ni/Glasseide-Leitung bis Keramikklemme am Träger, Träger separat geerdet. PE-Prüfung monatlich. |
| R2-10 | hoch | ✅ | AL1 395 °C, SP-Grenze 390 °C. Tank aus Aluminium (gefräst), Füllung ≤ 40 ml, dicht verschraubt mit Silikonschnur. Brandschutzhinweise (CO₂-Löscher, Löschdecke, kalt befüllen). |
| R2-11 | hoch | 🟡 | Vollsilikon 1 mm (60 Shore A) unter dem PTFE als erste Versuchsvariante in Stückliste und Versuchsplan. Plan B (Einzelspitzen) bleibt beschrieben. |
| R2-12 | hoch | ✅ | Stege 8 mm, Freistiche 10 mm, Kaltteilung 17,199 mm (warm 17,30) mit Festpunkt vordere Schelle (Tabelle in der Kollisionsprüfung). Seitenanschlag NLM-112 (FR4 1,2 mm). Längsanschlag = Klemmleiste. |
| R2-13 | hoch | ✅ / 🟡 | Freistiche 3 mm tief, nicht verzinnen. Walze in den Schellen weiterdrehbar (frische Stegzone). Standzeitversuch und Beschichtungsvarianten in `06`. |
| R2-14 | hoch | ✅ | Siehe R2-01: formschlüssige Klemmschelle statt Stift mit Kupfergewinde. Klemmschraube von der Seite zugänglich. |
| R2-15 | hoch | ✅ | Heizleiter auf Keramikklemme am Walzenträger (Zugentlastung), TC Ø3 × 50 mit flexibler Leitung auf TC-Kupplung am Träger. Von dort freie Schlaufe hochflexibel zum Klemmenkasten. |
| R2-16 | hoch | ✅ | CuTeP CW118C. Ausdrückbohrung Ø5 von vorn. TC radial im massiven Vorderende (Bohrtiefe 9 mm statt 70 mm). Reiben auf Istmaß der Patrone, Bornitrid-Trennmittel. |
| R2-17 | hoch | ✅ | E5CC-QX2ASM-800 / QX2ABM-000 festgelegt, Warnung „nicht CX/RX“ in Stückliste und Elektrokonzept. |
| R2-18 | hoch | ✅ | RCBO Typ A C16, Netzleitung 3G1,5, Leistungsbilanz neu. |
| R2-19 | hoch | ✅ | Massen aus CAD (`docs/02` Kap. 7). Feder nur am Lötmodul (≈ 10 N bei 33 mm Federweg, R ≈ 0,3 N/mm), Flussmittelmodul ohne Feder. Konkrete Feder in der Stückliste. |
| R2-20 | hoch | ✅ | Firmware v1.1: dritter Servowinkel „Park“ je Modul. Walze schwebt im Park 2 mm über der Messingwolle und taucht nur für die Reinigungshübe ein. Wanne auf FR4-Klötzen. |
| R2-21 | hoch | ✅ | Niederhalter entfällt (Firmware `hd_enabled = 0`). Bei Bedarf später Federstahlfinger am Walzenträger. |
| R2-22 | mittel | ✅ | entfällt (neuer Servohalter an der Grundplatte). |
| R2-23 | mittel | ✅ | Tiefenanschlag: M5 in eigener Lasche des Schlittens auf separatem Anschlagklotz NLM-309. |
| R2-24 | mittel | ✅ | Riemenklemme zweiteilig mit GT2-Zahnprofil (NLM-202/208), ≥ 8 Zähne je Ende. |
| R2-25 | mittel | ✅ | Rollengabel NLM-111 fasst die Rolle beidseitig. Spannen über M5 durch eine 8 mm dicke Lippe, Gabel in Langlöchern geführt. |
| R2-26 | mittel | ✅ | Omron SS-5GL2, Befestigung M2 + Mutter, Bohrbild Ø2,4 / 9,5 mm in NLM-101. |
| R2-27 | mittel | ✅ | V-Slot-System komplett bei einem Fachhändler (Ooznest): Profile mit Stirngewinde, Rollen, Exzenter, Nutensteine, Winkel. |
| R2-28 | mittel | ✅ | entfällt mit MGN12. |
| R2-29 | mittel | ✅ | Magnete 0,5 mm zurückgesetzt, Vollsilikon 1 mm. Auszugskraft ≥ 10 N in der Inbetriebnahme prüfen. |
| R2-30 | mittel | 🟡 | Vortest Tank/Dochte vor Fertigung in Anleitung 2.3. Faserspeicher verdichtet, Dochtspitze 2–3 mm. Rückfallebene 10 Flussmittelstifte. |
| R2-31 | mittel | ✅ / 🟡 | Zweites Strahlungsblech NLM-410 (3,5 mm Luftspalt). Temperaturmessplan mit Grenzwerten in Anleitung 4.5. |
| R2-32 | mittel | ✅ | Haube NLM-204 mit Absaugstutzen Ø50 (NLM-205), deckt Servohebel ab. Warnschilder in der Anleitung. |
| R2-33 | mittel | ✅ | DR1 korrigiert: Bei Stromausfall fallen die Werkzeuge ab (Restrisiko eine Zelle). TEMP_OK-Verlust > 3 s bricht den Lauf ab (Firmware). |
| R2-34 | mittel | ✅ | Langlöcher nur ± 20 mm um die Nennlage, Lage anreißen. |
| R2-35 | mittel | ✅ | Bett an 3 Quertraegern verschraubt (110/940/1770), an 525/1355 Stellschrauben M5 als einstellbare Stützen. |
| R2-36 | mittel | 🟡 | Kette 1,2 m. Riemen 9 mm Stahlcord. Ruckgleiten im Versuch beobachten (`06`). |
| R2-37 | mittel | ✅ | Druckorientierung je Teil in der Anleitung. Servo mit M4-Durchgangsschrauben + Muttern. |
| R2-38 | mittel | ✅ | Stückliste neu (Rev B) mit 3 Hauptlieferanten + Kleinteile, Abweichungen bereinigt. |
| R2-39 | gering | ✅ | Dokumente angeglichen (Kupferwalze 800 W). Nicht verbaute Teile aus Zeichnungen und Stückliste entfernt. |
| R2-40 | gering | ✅ | Pendelbock 20 mm hoch, M5 10 tief. Passscheiben-Thema entfällt mit dem Niederhalter. |
| R2-41 | gering | ➖ | Walze hängt an zwei Punkten (Schellen). Eine Wölbung des Trägers verschiebt beide Enden gleich und kippt die Walze nicht. Zusätzlich zweites Schildblech. |
| R2-42 | gering | ✅ | Zähler Läufe / Kontaktmeter im NVS (Firmware v1.1). |
| R2-43 | gering | ✅ | DS3218 **180°**-Version, Servoverlängerungen 300 mm. |
| R2-44 | gering | ✅ | Stellgrößenbegrenzung 60 % im Regler. Unbeheizte Zone ≤ 8 mm bei Bestellung angeben. |
| R2-45 | gering | ✅ | Prüfung erweitert: 9 Stellungen inkl. gemischter Hubzustände, Pendel ± 1° angehoben, Abstände < 2 mm, Rollenschrauben modelliert. |
| R2-46 | gering | ✅ | Pendelanschläge ± 1° (Anleitung). Rechnerisch über der Klemmleiste ≥ 5 mm Luft bei Pendel + 1°. |
| R2-47 | mittel | ✅ | Bimetall NC 160 °C am Walzenträger in der K1-Kette (Ansprechwert nach Temperaturmessung festlegen). |
| R2-48 | gering | ✅ | Haube deckt Hebel ab. Entscheidung „Servos bleiben bei NOT-HALT versorgt“ in Risikobeurteilung (Elektrokonzept). |

## Was bewusst offen bleibt (Versuch / Soltrac-intern)

- Kraftverteilung über 10 Ribbons mit starrer Walze (R2-11): Silikonunterlage als erste Variante testen. Bei Bedarf Plan B (Einzelspitzen).
- Standzeit der Stege und Beschichtung (R2-13): Standzeitversuch nach `06`.
- Temperaturen von Servo, Träger und Tank im Dauerbetrieb (R2-31): Messplan in der Inbetriebnahme. Danach den Ansprechwert des Bimetalls festlegen.
- Prozessqualifikation, Freigabe der Heizpatrone für den Einsatz sowie die Risikobeurteilung nach Maschinenverordnung erfolgen bei Soltrac.
