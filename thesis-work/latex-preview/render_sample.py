from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re

folder = Path(__file__).resolve().parent
src = (folder/"sample.tex").read_text(encoding="utf-8-sig")
body = src.split(r"\setcounter{page}{12}")[1].split(r"\end{document}")[0].strip()
blocks = re.split(r"\n\s*\n", body)
page = Image.new("RGB", (1240, 1754), "white")
draw = ImageDraw.Draw(page)
font = ImageFont.truetype("C:/Users/USER/AppData/Local/Programs/Python/Python313/Lib/site-packages/matplotlib/mpl-data/fonts/ttf/cmr10.ttf", 27)
heading = ImageFont.truetype("C:/Users/USER/AppData/Local/Programs/Python/Python313/Lib/site-packages/matplotlib/mpl-data/fonts/ttf/cmb10.ttf", 33)
left, right, y = 177, 1092, 176
number = 8
for block in blocks:
    if block.startswith(r"\subsection{"):
        number += 1
        if number > 9:
            y += 24
        title = block[len(r"\subsection{"):-1]
        draw.text((left, y), f"3.{number}   {title}", font=heading, fill="black", anchor="ls")
        y += 54
        continue
    line = []
    lines = []
    for word in block.split():
        if line and draw.textlength(" ".join(line+[word]),font=font) > right-left:
            lines.append(line)
            line = []
        line.append(word)
    lines.append(line)
    for i, words in enumerate(lines):
        if i == len(lines)-1 or len(words)<=1:
            draw.text((left,y)," ".join(words),font=font,fill="black",anchor="ls")
        else:
            total = sum(draw.textlength(w,font=font) for w in words)
            spacing = (right-left-total)/(len(words)-1)
            x = left
            for word in words:
                draw.text((round(x),y),word,font=font,fill="black",anchor="ls")
                x += draw.textlength(word,font=font)+spacing
        y += 41
    y += 19
draw.text((620,1653),"12",font=font,fill="black",anchor="mt")
page.save(folder/"Thesis_Chapter_Summary_Preview.png")

