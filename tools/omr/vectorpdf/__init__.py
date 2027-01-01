"""Reads a COMPUTER-MADE score PDF (Finale etc.) from the file itself: no raster, no detector.

The notes are in the PDF as music-font characters and the stems, beams, staff lines and ledger
lines as drawn shapes, so their kind and place are exact. The staged
command sends such a PDF here by itself (`route.py`); a scan never comes here.

    python3 -m tools.omr.vectorpdf score.pdf --out-dir DIR

`glyphs` names a character by its OUTLINE (two characters can share a code, and a PDF may give
a whole rest and a 16th rest the same one); `page` finds staves, barlines, stems, beams;
`music` makes events, pitches and times; `musicxml` writes them. Whatever could not be read is
written red and counted; nothing is invented.
"""
