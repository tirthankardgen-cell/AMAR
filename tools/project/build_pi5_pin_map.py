"""Render the Module 1 pin card as a print-resolution, component-side GPIO diagram."""
from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont
import reportlab


HARDWARE = Path(__file__).resolve().parents[2] / "docs/hardware"
FONTS = Path(reportlab.__file__).parent / "fonts"
INK = "#173845"
TEAL = "#14635D"
MUTED = "#455E66"


def header_pins():
    source = (HARDWARE / "MODULE1_MAIN_WIRING.md").read_text(encoding="utf-8")
    card = source.split("## Pi 5 header — bench wiring card\n", 1)[1].split("\n## ", 1)[0]
    pins = {}
    for odd, even, left, right in re.findall(r"^\| (\d+) / (\d+) \| ([^|]+) \| ([^|]+) \|$", card, re.M):
        for number, cell in ((int(odd), left), (int(even), right)):
            label, role = cell.split(", ", 1)
            pins[number] = (label, role)
    if list(pins) != list(range(1, 41)):
        raise ValueError("The Module 1 header card must contain physical pins 1 through 40 in order")
    return pins


def draw_board_locator(draw):
    """The ports face the reader, with the inner J8 column on the left."""
    draw.rounded_rectangle((42, 14, 143, 172), radius=10, fill="#D9EADF", outline=TEAL, width=3)
    draw.rounded_rectangle((112, 27, 135, 126), radius=3, fill=INK)
    for row in range(20):
        y = 30 + row * 4.8
        for x in (115, 126):
            draw.rectangle((x, y, x+5, y+2), fill="#F9CB59" if (x == 115 and row == 0) else "white")
    draw.rectangle((65, 74, 91, 102), fill="#94B4A6")
    for x in (49, 79, 109):
        draw.rectangle((x, 149, x+24, 175), fill="#98A6AA", outline=MUTED, width=2)
    draw.line((118, 29, 153, 13, 195, 13), fill=TEAL, width=3)
    draw.text((202, 13), "1", font=ImageFont.truetype(str(FONTS / "VeraBd.ttf"), 24),
              fill=TEAL, anchor="lm")


def build():
    pins = header_pins()
    image = Image.new("RGB", (1680, 1700), "white")
    draw = ImageDraw.Draw(image)
    heading = ImageFont.truetype(str(FONTS / "VeraBd.ttf"), 39)
    label_font = ImageFont.truetype(str(FONTS / "VeraBd.ttf"), 30)
    role_font = ImageFont.truetype(str(FONTS / "Vera.ttf"), 27)
    number_font = ImageFont.truetype(str(FONTS / "VeraBd.ttf"), 28)

    draw_board_locator(draw)
    draw.text((250, 32), "Locate pin 1", font=heading, fill=INK)
    draw.text((250, 90), "Component side up. USB and Ethernet at the bottom.", font=role_font, fill=INK)
    draw.text((250, 127), "The square contact marks physical pin 1 on the inner column.", font=role_font, fill=INK)
    draw.line((12, 192, 1668, 192), fill="#9DB5B8", width=3)
    draw.text((722, 226), "Odd pins  /  board interior", font=label_font, fill=TEAL, anchor="rm")
    draw.text((958, 226), "Even pins  /  board edge", font=label_font, fill=TEAL, anchor="lm")

    top, pitch = 268, 70
    for row in range(20):
        y = top + row * pitch
        if row % 2 == 0:
            draw.rectangle((12, y, 1668, y+pitch-1), fill="#EEF4F4")
    draw.rounded_rectangle((753, top, 927, top+20*pitch-1), radius=17, fill="#243D43")
    for pin, (label, role) in pins.items():
        odd = pin % 2 == 1
        x = 798 if odd else 882
        y = top + ((pin-1)//2)*pitch + pitch//2
        side = 720 if odd else 960
        anchor = "rm" if odd else "lm"
        color = {"3.3 V":"#84440D", "5 V":"#98363B", "GND":"#3E5059"}.get(label, TEAL)
        if role in ("open", "reserved and open"):
            color = "#5D6870"
        draw.text((side, y-14), label, font=label_font, fill=color, anchor=anchor)
        draw.text((side, y+16), role, font=role_font, fill=INK, anchor=anchor)
        contact = (x-27, y-26, x+27, y+26)
        if pin == 1:
            draw.rectangle(contact, fill="#FFD477", outline="white", width=2)
        else:
            draw.ellipse(contact, fill="#EEF4F4", outline="#B6C9C8", width=2)
        draw.text((x, y), str(pin), font=number_font, fill=INK, anchor="mm")

    output = HARDWARE / "figures/pi5-module1-header.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, dpi=(240, 240), optimize=True)
    return output


if __name__ == "__main__":
    print(build())
