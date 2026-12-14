from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re

folder = Path(__file__).resolve().parent
src = (folder / "sample.tex").read_text(encoding="utf-8-sig")
body = src.split(r"\setcounter{page}{12}")[1].split(r"\end{document}")[0].strip()
blocks = re.split(r"\n\s*\n", body)
page = Image.new("RGB", (1240, 1754), "white")
draw = ImageDraw.Draw(page)
fonts = Path("C:/Windows/Fonts")
regular = ImageFont.truetype(str(fonts / "times.ttf"), 29)
bold = ImageFont.truetype(str(fonts / "timesbd.ttf"), 34)
small = ImageFont.truetype(str(fonts / "timesbd.ttf"), 26)
italic = ImageFont.truetype(str(fonts / "timesi.ttf"), 26)
left, right = 177, 1092

def wrap(text, font, width):
    words = []
    lines = []
    for word in text.split():
        candidate = " ".join(words + [word])
        if words and draw.textlength(candidate, font=font) > width:
            lines.append(" ".join(words))
            words = []
        words.append(word)
    return lines + [" ".join(words)]

def paragraph(text, font, x0, x1, baseline, leading):
    lines = wrap(text, font, x1 - x0)
    for i, line in enumerate(lines):
        if i == len(lines) - 1 or " " not in line:
            draw.text((x0, baseline), line, font=font, fill="black", anchor="ls")
        else:
            words = line.split()
            sizes = [draw.textlength(w, font=font) for w in words]
            space = (x1 - x0 - sum(sizes)) / (len(words) - 1)
            x = x0
            for word, width in zip(words, sizes):
                draw.text((round(x), baseline), word, font=font, fill="black", anchor="ls")
                x += width + space
        baseline += leading
    return baseline

y = 167
draw.text((left, y), "3.9   Evaluation Design", font=bold, fill="black", anchor="ls")
y += 54
for block in blocks[1:3]:
    y = paragraph(block, regular, left, right, y, 41) + 16

top = y + 7
box_left, box_right = left + 22, right - 22
summary = blocks[-1]
line_count = len(wrap(summary, italic, box_right - box_left))
bottom = top + 70 + (line_count - 1) * 37 + 21
draw.rounded_rectangle((left, top, right, bottom), radius=6, fill="#f5f5f5", outline="#bfbfbf", width=2)
draw.text((box_left, top + 40), "Chapter overview", font=small, fill="black", anchor="ls")
paragraph(summary, italic, box_left, box_right, top + 70, 37)
draw.text((620, 1658), "12", font=regular, fill="black", anchor="ms")
page.save(folder / "Thesis_Boxed_Chapter_Overview.png")
