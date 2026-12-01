#!/usr/bin/env python3
"""
NLM-10 Lite - Fertigungsblaetter fuer alle Hand- und Druckteile.
Nutzt den Zeichnungsgenerator des Hauptmodells (cad/src/make_drawings.py) mit dem Lite-Modell.
  /home/user/venvs/cad/bin/python make_drawings_lite.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REVB = os.path.abspath(os.path.join(HERE, "..", "..", "..", "cad", "src"))
sys.path.insert(0, HERE)
sys.path.insert(1, REVB)

import make_drawings as MD  # noqa: E402
from nlm10l import machine as LM  # noqa: E402

MD.M = LM
MD.OUT = os.path.abspath(os.path.join(HERE, "..", "drawings"))
MD.KINDS = ("hand", "druck")
MD.PDF_NAME = "NLM-10L_Fertigungszeichnungen.pdf"
MD.INDEX_TITLE = "NLM-10 Lite – Fertigungszeichnungen (Handfertigung aus Halbzeug + 3D-Druck, kein CNC/Drehen)"
MD.PROJECT = "NLM-10 Lite Nachlötmaschine (Rev. L1)"
MD.DATE = "2026-12-01"
MD.THREADS = MD.THREADS + ((5.0, "M6"),)
MD.THREAD_NOTE = "Gewinde von Hand schneiden: Kernloch 3.3 = M4, 4.2 = M5, 5.0 = M6"

if __name__ == "__main__":
    MD.main()
