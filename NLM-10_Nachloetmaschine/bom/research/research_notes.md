# Einkaufsrecherche NLM-10 - Notizen (Stand 2026-11-30)

Ergebnisdatei: `bom_research.json` (72 Zeilen). Preise: RS = netto (laut Suchtreffer-Text, siehe Einschraenkung), Dold / alu-verkauf / Amazon = brutto (19 % MwSt.). Summen unten sind auf netto umgerechnet (brutto / 1,19).

## Methodik und Einschraenkungen
- RS Components (de.rs-online.com) blockiert Direktabruf (Akamai "Access Denied" bei curl und WebFetch). RS-Daten stammen daher ausschliesslich aus WebSearch-Treffern (Titel/URL/Preisangabe im Suchtext). URLs sind echte Suchtreffer; Preise koennen veraltet sein und weichen teils zwischen Seiten ab. Vor Bestellung im Warenkorb pruefen.
- Dold (dold-mechatronik.de) wurde direkt abgerufen (Seitenpreise brutto, Staffelpreise gelesen).
- alu-verkauf.de: nur per WebFetch lesbar; Plattenpreise gibt es nur im Konfigurator. M01/M02 sind aus einer Referenzvariante (500x500 mm = 113,70 EUR brutto) hochgerechnet (Schaetzung).
- Amazon.de liefert per Abruf Captcha; Amazon-URLs sind Suchtreffer mit passendem Titel, Preise nur wo im Suchtext genannt, sonst `null`.

## Lieferanten
1. Dold Mechatronik: F08, F09, F11, F16, F18, F19, F23, (F25 Variante)
2. RS Components DE: Elektrik/Elektronik, Heizung, Federn, Befestigung (F07, F10, F20-F22, F24, F27, F28, H*, E*, M07, O02, O03)
3. Rohmaterial: alu-verkauf.de (nur Aluminium: M01-M04, M06). Stahl/Kupfer/Alucobond/Edelstahl gibt es dort NICHT -> Gemmel Metalle (M05, O04) als zweiter Rohmaterial-Lieferant (Preise nur im Warenkorb/auf Anfrage). Alternative: alles bei Gemmel bestellen (hat Gussplatten GEMPLAN 5083, Flach/Rund, Stahl, Kupfer, Alucobond), dann nur ein Rohmateriallieferant, aber Preise nur auf Anfrage.

## Wichtigste Erkenntnis
- Dold fuehrt KEIN V-Slot-System (Suche V-Slot/Vslot/OpenBuilds/Solid V/Eccentric: nichts), sondern Item-Typ (I-Typ Nut 5, B-Typ Nut 6/10). RS fuehrt ebenfalls kein V-Slot. Damit sind F01-F07 (Profile, V-Wheels, Exzenter, Spacer, Shims) Amazon.de-Fallback bzw. ein V-Slot-Spezialist (OpenBuilds Part Store, nicht auf Versand nach DE geprueft). Alternativ Konstruktion auf Dold I-Typ Nut 5 / Linearfuehrung umstellen (dann V-Wheels entfallen).
- Dold hat GT2 nur 6 mm breit (nicht 10 mm) -> F12-F14 Amazon-Fallback.

## Fallback-Positionen (Amazon.de oder andere)
F01, F02, F03, F04, F05, F06, F12, F13, F14, F26 (DS3218), H10 (PTFE), E03 (ESP32), E06 (KY-040, nicht gefunden), E19 (Kabel, teils), M08 (Filament/Prusa), O01 (Heissluftstation, nicht gefunden).

## Nicht gefunden / nicht verifiziert
- F15 NEMA17-Motorwinkel (selbst fertigen), F17 Sinterbronze-Flanschbuchse 8x12x12 (nicht bei Dold/RS; igus JSM/JFM als Ersatz), E06 KY-040, O01 Heissluftstation
- H04 Omron E5CC-QX2ASM-800 nicht bei RS (nur CX2ASM-800 mit Relaisausgang -> unpassend); QX2ASM-001 ~202 EUR netto laut Suchtext, URL nicht verifiziert
- H09 Tinner (URL-Zuordnung unsicher), E07 Hauptschalter 2-polig (nur 3-polig gesehen), E19 LiYY/LiYCY Meterware, M03/M04 Flachstab 30x25 / 40x8 (nicht in Variantenliste), M05 Ø32 Rundstahl (Gemmel, Preis auf Anfrage), O04 Alu-Dibond (Gemmel-Kategorie)
- Preislos (price = null) bleiben u.a.: F01-F04, F06, F07, F12, F14, F25, H09, H10, H12, E03, E07, E16, E19, M03, M05, M07, M08, O01, O04.

## Technische Abweichungen (bitte pruefen)
- F11: Dold-Motor 51 Ncm bei nur 1 A (Spec 1,5-2 A).
- F16: Spec "500 mm" passt nicht zu 6x80+230 = 710 mm; fuer 710 mm gerechnet.
- F21: Federrate 0,13 N/mm (Spec 0,25-0,4). F22: Laenge 54 mm (Spec 15-20 mm).
- F24: RS Passschraube aus Stahl, Schaft 9,5 mm (Spec A2, 8 mm); Dold hat ISO 7379 als Variantenartikel.
- H01: 800 W statt 400-500 W, Leitung nur 250 mm (RS PRO 600 W/220 V als Alternative).
- H07: 3G1,0 Silikon nicht gefunden -> 3 Einzeladern.
- E17: DIN-Schienen-Sicherungshalter bei RS abgekuendigt; E14 Endplatten nicht gefunden.

## Kostenschaetzung (netto, nur Zeilen mit Preis; Rest offen)
- Grundmaschine: ca. 1.744 EUR netto (47 von 72 Zeilen bepreist; enthaelt Schaetzwert M01/M02 ~ 280 EUR netto)
- Optionale Positionen (O02, O03, H11): ca. 685 EUR netto
- Zusaetzlich offen: V-Slot-Material F01-F04, Filament, Kabel, Stahl/Cu u.a.

---

# Pass 2 (Stand 2026-11-30): 3-Lieferanten-Loesung

`bom_research.json` wurde komplett ueberschrieben (84 Zeilen, neues Feld `supplier_group` = A / B / C / Fallback; F15 entfernt, F29, M09, M10, F30-F38 neu). Preise in EUR; Ooznest-Zeilen = GBP inkl. UK-MwSt / 1,2 x 1,15 EUR/GBP (Kursannahme, bitte pruefen) = netto ohne Einfuhr-USt und ohne Versand. Preisbasis `... (Schaetzung)` = nicht auf einer Seite gelesen.

## Wahl Lieferant A: Ooznest (UK)
- **Motedis (motedis.com/de): nicht geeignet.** Shop fuehrt nur I-Typ/B-Typ-Nutprofile (z. B. 20x40 I-Typ Nut 5, B-Typ Nut 6), keine V-Slot-Profile, keine V-Wheels (Rollen-Shop = Transport-/Moebelrollen). Zahnriemen-, Motor-, Energieketten- und Wellen-Shop existieren, aber ohne V-Slot-Basis nutzlos.
- **RatRig (ratrig.com, Portugal, EU, Preise inkl. MwSt): nur Teilabdeckung.** Shopify-Katalog (210 Produkte) gelesen: V-Slot 2040 nur als 250 mm / 1000 mm Festlaenge (kein Zuschnitt, kein 2000 mm, 1000 mm schwarz derzeit nicht lieferbar, kein M5-Tapping); Solid V Wheel Kit 1,00 EUR (Aktion), Spacer, T-Nuts, Winkel, Nivellierfuesse, NEMA17, GT2-Scheibe 9 mm vorhanden; ABER kein GT2 10 mm Riemen (nur Gates 9 mm, nicht lieferbar), keine 10-mm-Scheibe/Idler, keine Energiekette, keine Wellen, Exzenter-Spacer nicht im aktuellen Katalog. Kein Ersatz fuer 2000-mm-Profile.
- **Ooznest (ooznest.co.uk): gewaehlt.** Deckt F01-F09, F11-F14, F16, F18, F19, F29 ab (Seiten gelesen bzw. Suchtreffer). Zuschnitt 40-3000 mm (+/-0,2 mm) mit M5-Tapping an 0/1/2 Enden, V-Wheel + Motion Set, Exzenter, Spacer, Shim, T-Nuts, Winkel, NEMA17 0,54 Nm 1,68 A, GT2-Scheibe/Idler fuer 10 mm, Energiekette, Wellen Ø8 Zuschnitt.
- **Zoll/Import (UK -> DE):** Ooznest zeigt GBP-Preise inkl. UK-MwSt (20 %); bei Export wird UK-MwSt abgezogen. In DE faellt 19 % Einfuhr-USt an (+ Zollabwicklungsgebuehr des Kurriers, i. d. R. 10-25 EUR); Zoll auf Ursprung UK i. d. R. 0 % bei Praeferenznachweis (nicht geprueft), Aluminiumprofil mit Drittland-Ursprung (China) kann Zoll/Antidumping ausloesen -> Ursprungserklaerung bei Ooznest anfragen. Versandkosten (2-m-Profile, Sperrgut) nicht ermittelbar, grob 40-90 EUR ansetzen. Lieferzeit/Brexit-Versand 3-7 Werktage.

## Abdeckung A / B / C
| Gruppe | Lieferant | Ids |
|---|---|---|
| A | Ooznest | F01-F09, F11-F14, F16, F18, F19, F29, F36 (nur Scheiben) |
| B | RS Components DE | F10, F17, F20-F22, F24, F25, F27, F28, F30-F32, F34, F37, F38, H01-H09, H11, H12, E01, E02, E04-E21 (ohne E03), M07, O01, O03 |
| C | Gemmel Metalle | M01-M06, M09, M10, O04 (Ersatz) |
| Fallback | Amazon / Prusa / Dold / RCT / Keenovo | E03, F23 (Dold), F26, F33, M08, H10 (RCT), O02 (Keenovo/West3D) |

Was Ooznest NICHT abdeckt: F14 in 10 mm Breite mit Stahlcord (nur 9 mm PU-Stahlcord; Auswahl 6/9/12/15 mm) - 9 mm laeuft auf den 10-mm-Scheiben; F16 6x80 mm (Mindestlaenge Zuschnitt 100 mm); F17 Flanschlager; Nylstoffe/Nyloc-Muttern. Dold ist nur noch fuer F23 (Augenschraube M5) Fallback, kein V-Slot-Teil mehr noetig.

## Gemmel (C)
- Shop zeigt Preise erst im Konfigurator/Warenkorb -> alle C-Preise = Schaetzung (Preis auf Anfrage/Warenkorb); Produktseiten fuer jede Position verlinkt.
- Abweichungen: Flachstangen 30x25 / 40x8 / 12x10 nur in **6060** (nicht 6082); Cu und Stahl rund nur Ø30/Ø35 (kein Ø32) -> Ø35 und abdrehen; "Alucobond" bei Gemmel = nur Verbinderprofile, keine Verbundplatten -> O04 durch 3-mm-Alublech 5754 ersetzt (oder ACM beim Plattenhaendler, 4. Lieferant).
- alu-verkauf.de ist eine andere Firma (Alu-Verkauf GmbH, Hildesheim), nicht Gemmel; wird nicht mehr verwendet (hat kein Cu/Stahl).

## RS (B) - Hinweis zur Methodik
RS blockiert Direktabruf (Akamai). Alle RS-Daten stammen aus WebSearch-Treffern (Titel/URL/Preisangabe im Suchtext). Preise ohne Treffer-Angabe sind als Schaetzung markiert; vor Bestellung im Warenkorb pruefen.

## Offene Punkte / Fallbacks
- F17 Sinterbronze-Flansch 8x12x12 nicht bei RS: igus GFM-0812-16 (iglidur G, Flansch, L16) als naechster Treffer; GFM-0812-12 nicht bei RS DE; Temperatur iglidur G ca. 130 C (Datenblatt pruefen), J-Serie nur ca. 90 C.
- F21: kein exakter Treffer; naechste RS PRO 751-865 (L50, AD10, 24 N, aber 0,23 N/mm) und 751-821 (L32,6, 0,3 N/mm); Sortimente 684-406 / 523-008. F22: kein 16-20 mm Typ, Sortiment 280-149.
- F25 Passschraube Ø6x20 nicht gefunden (naechste 399-167/-161/-177). F32 nur ab L10. F36 DIN 7984 nicht bei RS -> F10-Sortiment (ISO 7380 M5x10). F31 Eclipse E1020/NEO: Innen- oder Aussengewinde pruefen. F33 Silikonstopfen: nichts bei RS.
- H01 bestaetigt (374-2460, 800 W, Ø12,5 x 200, Leitung 250 mm; Ø-Toleranz nicht ermittelt -> Datenblatt); 600 W Alternative RS PRO 860-6956. H02 jetzt 2x 847-1157 (29,38 EUR, offene Litzen). H04 E5CC-QX2ASM-800 nicht bei RS -> E5CC-QX2ABM-000 (Alarmanzahl pruefen); H10 PTFE-Gewebe nicht bei RS -> RCT (Preis unklar, Angebot) ; E03 ESP32-DevKitC-32E nicht bei RS; E07 nur 3-polig (3LD2022-1TL13) bzw. P1E; E19 nur 100-m-Ringe; E21 20-m-Rolle (94,20); F26 Servo nicht bei RS; O01 Quick/Atten nicht bei RS; O02 Keenovo Sondermass nur auf Angebot.
- Dritter Lieferant "Fallback"-Zeilen (Amazon, RCT, Prusa, Keenovo, Dold) verletzen streng gesehen die 3-Lieferanten-Vorgabe: Entscheidung noetig (vor allem H10, M08, F26, E03).

## Kostenschaetzung Pass 2 (netto, EUR; Brutto-Zeilen /1,19)
- Grundmaschine: ca. 1.590 EUR mit gelesenen Preisen + ca. 1.150 EUR Schaetzwerte = ca. 2.740 EUR (E16 ohne Preis). Davon A ca. 292, B ca. 1835, C ca. 349 (nur Schaetzung), Fallback ca. 262 (Basis).
- Optional (O01-O04, H11, O03): ca. 285 EUR gelesen + ca. 595 EUR Schaetzung = ca. 880 EUR.
- Nicht enthalten: Ooznest-Einfuhr-USt (19 %), Versand/Zollabwicklung, RS-Versand (frei ab 100 EUR netto), Gemmel-Versand/Zuschnittkosten.

---

# Pass 3 (Rev B): neue Teile, Ergebnisdatei `bom_research_revB.json` (21 Zeilen, nur neue/aktualisierte Ids, `bom_research.json` unveraendert)

- Methodik wie zuvor: RS nur ueber WebSearch-Treffer (Preise = Suchtext, `verified=false` wo Seite/Variante nicht gelesen), Gemmel ohne Produktseiten -> Preise Schaetzung.
- **F42/F43 MGN12:** Ooznest fuehrt kein MGN12 -> RS PRO MGN (Schiene 176-6674, 120 mm, ~47 EUR netto lt. BeNL/IE-Seite; Wagen 360-812, 79,53 EUR netto). Rail-Laenge 100 mm nicht gelistet (120 mm kuerzen). RatRig MGN12-Set als 3. Option.
- **F41:** nur Honeywell 228-2541 (160/200 C) als RS-Treffer; NC/NO-Angabe widerspruechlich, Oeffnungstemperatur 200 C -> Datenblatt pruefen. KSD301-NC-160 nur bei eBay.
- **F20:** SS-5GL2 (682-2660) nur als IE-Seite in Treffern; DE-Varianten -FT/-T/-D verlinkt.
- **F21:** kein exakter RS-Treffer (751-837: Rate 0,19). Gutekunst: keine Artikelnummer gefunden -> nicht bestellbar ohne Katalogabfrage.
- **H16:** RS 0205532 (60 Shore) nur 80 C -> ungeeignet; 0205525 300 C aber Haerte unbestaetigt. **M11:** RS-Epoxidglas nur 420x297, nicht 1,5 mm. **F39:** RS-Preis gilt fuer 1000er Box (408 EUR). **F32:** Edelstahl nicht gefunden, Messing-Alternative. **F40:** M5x45 nicht gefunden (L50 Stahl).
- Fallback-Lieferanten (3-Lieferanten-Regel verletzt, Entscheidung noetig): F44 (Stier/Hoffmann), F45 (Buerklin/Letronic), F26/E22 (eBay/HobbyKing; Amazon nicht abrufbar). Nicht gefunden: Gemmel-Seiten fuer M12/M13/H17 (Preise Schaetzung).
