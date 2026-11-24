"""Render the four recorded v3 policy gains as a vector figure."""
import argparse
import json
from pathlib import Path

from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Circle, Drawing, Line, Rect, String
from reportlab.lib.colors import HexColor, white

INK = HexColor("#182838")
QUIET = HexColor("#506170")
GRID = HexColor("#dce4eb")
DEV = HexColor("#a35430")
HELD_OUT = HexColor("#146268")


def figure(results):
    width, height = 600, 315
    drawing = Drawing(width, height)
    drawing.add(Rect(0, 0, width, height, fillColor=white, strokeColor=None))
    drawing.add(String(26, 286, "Development and held-out gains", fontName="Helvetica-Bold",
                       fontSize=19, fillColor=INK))
    drawing.add(String(26, 265, "Final policies compared with the same CaPV0 baseline",
                       fontName="Helvetica", fontSize=10.5, fillColor=QUIET))

    points = [(run["dev_gain_pp"], run["sealed_gain_pp"]) for run in results["runs"].values()]
    low = (min(0, *(min(pair) for pair in points)) // 5) * 5 - 5
    high = (max(0, *(max(pair) for pair in points)) // 5) * 5 + 5
    step = 10 if high - low > 45 else 5
    bottom, top = 68, 231

    def y(value):
        return bottom + (top - bottom) * (value - low) / (high - low)

    drawing.add(String(60, 242, "Success-rate gain (percentage points)",
                       fontName="Helvetica", fontSize=9.5, fillColor=QUIET))
    for tick in range(0, high + 1, step):
        gridline(drawing, tick, y(tick))
    for tick in range(-step, low - 1, -step):
        gridline(drawing, tick, y(tick))

    for center, name, label in ((198, "independent", "Independent sampling"),
                                (437, "iterative", "Iterative C4")):
        for trial, offset in ((1, -50), (2, 50)):
            x = center + offset
            run = results["runs"][f"v3_{name}_{trial}"]
            yd, ys = y(run["dev_gain_pp"]), y(run["sealed_gain_pp"])
            drawing.add(Line(x - 11, yd, x + 11, ys, strokeColor=GRID, strokeWidth=2))
            drawing.add(Circle(x - 11, yd, 5.5, fillColor=DEV, strokeColor=white, strokeWidth=1))
            drawing.add(Circle(x + 11, ys, 5.5, fillColor=HELD_OUT, strokeColor=white, strokeWidth=1))
            drawing.add(String(x, 52, f"Run {trial}", fontSize=9.5,
                               textAnchor="middle", fillColor=QUIET))
        drawing.add(String(center, 34, label, fontName="Helvetica-Bold", fontSize=11,
                           textAnchor="middle", fillColor=INK))

    for x, color, label in ((212, DEV, "Development"), (331, HELD_OUT, "Held-out")):
        drawing.add(Circle(x, 12, 3.8, fillColor=color, strokeColor=None))
        drawing.add(String(x + 9, 9, label, fontName="Helvetica", fontSize=9.5, fillColor=QUIET))
    return drawing


def gridline(drawing, tick, ypos):
    drawing.add(Line(60, ypos, 568, ypos, strokeColor=GRID if tick else QUIET,
                     strokeWidth=0.6 if tick else 0.9))
    drawing.add(String(50, ypos - 3, f"{tick:+}" if tick else "0", textAnchor="end",
                       fontSize=9, fillColor=QUIET))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw = figure(json.loads(args.results.read_text()))
    renderPDF.drawToFile(draw, str(args.output), title="v3 held-out and development gains")


if __name__ == "__main__":
    main()
