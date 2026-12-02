"""2.384: the two notes the flag's replay lost beyond Sean's rests (Litolff p10 0/7/9/9, Brahms p12 0/10/2/3): staff + header + the detector box."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_tiles as M  # noqa: E402
from PIL import Image  # noqa: E402

a = M.tile("litolff", "glyph/10/0/7/9/9", [1937.3075, 1411.48, 1958.4125, 1424.5525])
b = M.tile("brahms", "glyph/12/0/10/2/3", [1592.71, 2801.28, 1630.7275, 2823.48])
s = Image.new("RGB", (max(a.width, b.width), a.height + b.height + 10), (255, 255, 255))
s.paste(a, (0, 0))
s.paste(b, (0, a.height + 10))
s.save(HERE / "look_lost2.png")
