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
