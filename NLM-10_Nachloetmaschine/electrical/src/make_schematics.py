#!/usr/bin/env python3
"""NLM-10 Nachlötmaschine - erzeugt die Schaltpläne (SVG, PNG, PDF) mit schemdraw."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from matplotlib.backends.backend_pdf import PdfPages
from sdlib import *
from sheet1 import sheet1
OUT = os.path.dirname(HERE)
SVG = os.path.join(OUT, "svg"); PNG = os.path.join(OUT, "png")
os.makedirs(SVG, exist_ok=True); os.makedirs(PNG, exist_ok=True)

def main(only=None):
    makers = [sheet1]
    try:
        from sheet2 import sheet2; makers.append(sheet2)
        from sheet3 import sheet3; makers.append(sheet3)
        from sheet4 import sheet4; makers.append(sheet4)
    except ImportError:
        pass
    pdf = PdfPages(os.path.join(OUT, "NLM10_Schaltplan.pdf")) if not only else None
    for i, mk in enumerate(makers, 1):
        if only and i not in only: continue
        sh = mk(len(makers) if not only else 4)
        sh.render(svg=os.path.join(SVG, "blatt%d.svg" % i), png=os.path.join(PNG, "blatt%d.png" % i), pdf=pdf)
        print("Blatt", i, "ok")
    if pdf: pdf.close()

if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or None)
