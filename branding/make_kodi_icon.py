#!/usr/bin/env python3
"""The Apple TV app icon (22.31): Kodi's own tvOS icon, its blue mark on white,
with a small "Dex" in the same blue under the mark.

Reads the official layers from the Kodi checkout's git history (the build
replaces them in the working tree) and writes branding/icon/<name>-<layer>.png
for install_branding.py: icon (800x480, the Home screen at 2x) and
icon_appstore (1280x768). Back is Kodi's white, Middle the word, Front the
mark, so the word sits behind the mark when the icon tilts.

Usage: /usr/bin/python3 make_kodi_icon.py KODI_SOURCE   (Pillow)"""
import io
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BLUE = (23, 178, 231, 255)            # the Kodi mark's own blue
STACKS = {'icon': ('Layer5', 'Layer1'), 'icon_appstore': ('Back', 'Front')}
FONTS = ('/System/Library/Fonts/SFNS.ttf', '/System/Library/Fonts/Helvetica.ttc')


def official(source, stack, layer):
    path = ('xbmc/platform/darwin/tvos/Assets.xcassets/Assets.brandassets/%s.imagestack/'
            '%s.imagestacklayer/Content.imageset/image@2x.png' % (stack, layer))
    data = subprocess.check_output(['git', '-C', str(source), 'show', 'HEAD:' + path])
    return Image.open(io.BytesIO(data)).convert('RGBA')


def font(size):
    for name in FONTS:
        try:
            face = ImageFont.truetype(name, size)
            try:
                face.set_variation_by_name('Bold')
            except Exception:
                pass
            return face
        except OSError:
            continue
    raise SystemExit('no font found')


def make(source, name, out):
    back_name, front_name = STACKS[name]
    back = official(source, name, back_name)
    logo = official(source, name, front_name)
    width, height = back.size
    mark = logo.crop(logo.getbbox())
    scale = 0.86 * (height / 480) * (226 / mark.height)      # the same proportions at every size
    mark = mark.resize((round(mark.width * scale), round(mark.height * scale)), Image.LANCZOS)
    front = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    top = round(height * 0.40 - mark.height / 2)
    front.alpha_composite(mark, ((width - mark.width) // 2, top))
    # the word, drawn at 4x and scaled down
    ss = 4
    word = Image.new('RGBA', (width * ss, height * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(word)
    face = font(round(44 * height / 480) * ss)
    box = draw.textbbox((0, 0), 'Dex', font=face)
    y = (top + mark.height + round(30 * height / 480)) * ss
    draw.text(((width * ss - (box[2] - box[0])) // 2 - box[0], y - box[1]), 'Dex', font=face, fill=BLUE)
    middle = word.resize((width, height), Image.LANCZOS)
    out.mkdir(parents=True, exist_ok=True)
    back.convert('RGB').save(out / ('%s-back.png' % name))
    middle.save(out / ('%s-middle.png' % name))
    front.save(out / ('%s-front.png' % name))
    print(name, width, height)


if __name__ == '__main__':
    target = Path(__file__).resolve().parent / 'icon'
    for stack_name in STACKS:
        make(Path(sys.argv[1]), stack_name, target)
