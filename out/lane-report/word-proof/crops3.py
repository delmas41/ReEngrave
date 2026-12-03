from PIL import Image, ImageDraw
im = Image.open('out/print/word-proof/L_wide_raw.png')
d = ImageDraw.Draw(im); d.rectangle([1215-600-4, 1075-1000, 1265-600+4, 1125-1000], outline=(31,111,235), width=1)
im.save('out/print/word-proof/L_litolff_p1_metronome_note_not_a_note.png')
