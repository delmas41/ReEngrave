"""2.395(a): cut one staff crop per note Sean judged real that the 12-02 night 'lost'.
Orange thin box = the note Sean answered; blue thin box = the mark whose ink the 12-02 run took (or the mark that held the note back).
Boxes are page pixels at 600 dpi, read from the saved extract / symbols of the 20261202-night run."""
import sys
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad760a350a027e5df')
from tools.omr.preprocessing import render_page  # the pipeline's own render + deskew; boxes are in that raster (page index = the page number)
from PIL import Image, ImageDraw

LIB = '/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
PDF = {
    'litolff': LIB + 'beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
    'brahms': LIB + 'brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf',
}
ORANGE, BLUE = (255, 140, 0), (31, 111, 235)
# name, doc, page, window(x0,y0,x1,y1), orange boxes, blue boxes
CASES = [
    ('litolff_16_p12_bar339', 'litolff', 12, (450, 690, 1000, 850),
     [[674.04, 759.36, 695.31, 780.78]], [[649.0, 749.6, 670.1, 793.85]]),
    ('litolff_19_p6_bar153', 'litolff', 6, (1650, 640, 2050, 800),
     [[1850.83, 677.69, 1875.09, 697.37]],
     [[1803.27, 728.24, 1824.37, 747.77], [1802.48, 708.87, 1824.22, 730.13]]),
    ('brahms_9_p24_bar467', 'brahms', 24, (2150, 4700, 2700, 4860),
     [[2425.35, 4761.63, 2464.68, 4795.73]], []),
    ('brahms_11_p7_bar124', 'brahms', 7, (5050, 1860, 5450, 2030),
     [[5242.83, 1914.92, 5280.97, 1949.66]], [[5204.43, 1901.07, 5238.13, 1972.39]]),
    ('brahms_18_p12_bar231', 'brahms', 12, (1000, 3880, 1450, 4260),
     [[1179.83, 3929.43, 1217.16, 3961.22], [1177.24, 3959.0, 1219.01, 3994.85]],
     [[1184.27, 4118.31, 1214.21, 4136.42], [1146.93, 4128.29, 1205.70, 4191.12]]),
]


def main(out):
    for name, doc, page, win, orange, blue in CASES:
        pi = render_page(PDF[doc], page)
        im = Image.fromarray(pi.rgb)
        x0, y0, x1, y1 = win
        im = im.crop(win)
        dr = ImageDraw.Draw(im)
        for col, boxes in ((BLUE, blue), (ORANGE, orange)):
            for b in boxes:
                dr.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=col, width=1)
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        im.save(f'{out}/{name}.png')
        print(name, im.size, 'skew', pi.skew_correction_deg)


if __name__ == '__main__':
    import sys
    main(sys.argv[1])
