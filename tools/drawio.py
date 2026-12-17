"""Tiny generator for .drawio.svg files.

Each diagram is written once as Python and produces an SVG that GitHub renders
and that draw.io (diagrams.net) opens for editing, because the mxGraph model is
embedded in the SVG `content` attribute.
"""
from __future__ import annotations

import html
import zlib
import base64
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

FONT = "Helvetica, Arial, sans-serif"
INK, QUIET, EDGE = "#1f2933", "#52606d", "#7b8794"
ACCENT, ACCENT_FILL = "#2463a6", "#e8f0fa"
ORANGE, ORANGE_FILL = "#c76a12", "#fdf1e4"
GREEN, GREEN_FILL = "#2f855a", "#e6f4ec"
RED, RED_FILL = "#c53030", "#fdecec"
GREY_FILL = "#f5f7fa"


@dataclass
class Box:
    id: str
    x: float
    y: float
    w: float
    h: float
    title: str = ""
    lines: list[str] = field(default_factory=list)
    stroke: str = EDGE
    fill: str = "#ffffff"
    rounded: bool = True
    container: bool = False      # title top-left, children drawn on top
    uml: bool = False            # class box: title, rule, left-aligned lines
    shape: str = "rect"          # rect | ellipse | diamond | actor
    bold: bool = True
    dashed: bool = False
    font: float = 12


@dataclass
class Edge:
    id: str
    points: list[tuple[float, float]]
    label: str = ""
    label_at: tuple[float, float] | None = None
    dashed: bool = False
    arrow: str = "block"          # block | open | none | diamond
    start_arrow: str = "none"
    color: str = EDGE


@dataclass
class Text:
    id: str
    x: float
    y: float
    text: str
    size: float = 12
    bold: bool = False
    color: str = INK
    anchor: str = "start"


@dataclass
class Diagram:
    name: str
    width: float
    height: float
    title: str = ""
    boxes: list[Box] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    texts: list[Text] = field(default_factory=list)

    # ---------------------------------------------------------------- SVG
    def _svg_box(self, b: Box) -> str:
        dash = ' stroke-dasharray="5 4"' if b.dashed else ""
        out = []
        if b.shape == "ellipse":
            out.append(f'<ellipse cx="{b.x + b.w/2}" cy="{b.y + b.h/2}" rx="{b.w/2}" ry="{b.h/2}" fill="{b.fill}" stroke="{b.stroke}" stroke-width="1.3"{dash}/>')
        elif b.shape == "diamond":
            cx, cy = b.x + b.w / 2, b.y + b.h / 2
            out.append(f'<polygon points="{cx},{b.y} {b.x+b.w},{cy} {cx},{b.y+b.h} {b.x},{cy}" fill="{b.fill}" stroke="{b.stroke}" stroke-width="1.3"/>')
        elif b.shape == "actor":
            cx = b.x + b.w / 2
            out.append(f'<circle cx="{cx}" cy="{b.y+9}" r="8" fill="none" stroke="{b.stroke}" stroke-width="1.5"/>'
                       f'<path d="M{cx} {b.y+17}V{b.y+34}M{cx-13} {b.y+24}H{cx+13}M{cx} {b.y+34}L{cx-11} {b.y+48}M{cx} {b.y+34}L{cx+11} {b.y+48}" stroke="{b.stroke}" stroke-width="1.5" fill="none"/>')
            out.append(self._t(cx, b.y + b.h - 2, b.title, 12, True, INK, "middle"))
            return "".join(out)
        else:
            r = 8 if b.rounded else 0
            out.append(f'<rect x="{b.x}" y="{b.y}" width="{b.w}" height="{b.h}" rx="{r}" fill="{b.fill}" stroke="{b.stroke}" stroke-width="{2 if b.container else 1.3}"{dash}/>')
        if b.container:
            out.append(self._t(b.x + 12, b.y + 20, b.title, 13, True, INK))
        elif b.uml:
            out.append(self._t(b.x + b.w / 2, b.y + 18, b.title, b.font, True, INK, "middle"))
            out.append(f'<line x1="{b.x}" y1="{b.y+26}" x2="{b.x+b.w}" y2="{b.y+26}" stroke="{b.stroke}" stroke-width="1"/>')
            for i, line in enumerate(b.lines):
                out.append(self._t(b.x + 8, b.y + 42 + i * 15, line, 11, False, QUIET))
        else:
            n = len(b.lines) + (1 if b.title else 0)
            y = b.y + b.h / 2 - (n - 1) * 8 + 4
            if b.title:
                out.append(self._t(b.x + b.w / 2, y, b.title, b.font, b.bold, INK, "middle"))
                y += 16
            for line in b.lines:
                out.append(self._t(b.x + b.w / 2, y, line, 11, False, QUIET, "middle"))
                y += 16
        return "".join(out)

    @staticmethod
    def _t(x, y, s, size=12, bold=False, color=INK, anchor="start") -> str:
        w = ' font-weight="600"' if bold else ""
        return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}"{w} fill="{color}" text-anchor="{anchor}">{html.escape(s)}</text>'

    def _svg_edge(self, e: Edge) -> str:
        d = "M" + " L".join(f"{x} {y}" for x, y in e.points)
        dash = ' stroke-dasharray="5 4"' if e.dashed else ""
        me = f' marker-end="url(#m-{e.arrow}-{_cid(e.color)})"' if e.arrow != "none" else ""
        ms = f' marker-start="url(#m-{e.start_arrow}-{_cid(e.color)})"' if e.start_arrow != "none" else ""
        out = f'<path d="{d}" fill="none" stroke="{e.color}" stroke-width="1.3"{dash}{me}{ms}/>'
        if e.label:
            lx, ly = e.label_at or ((e.points[0][0] + e.points[-1][0]) / 2, (e.points[0][1] + e.points[-1][1]) / 2 - 6)
            out += f'<text x="{lx}" y="{ly}" font-family="{FONT}" font-size="11" fill="{QUIET}" text-anchor="middle" paint-order="stroke" stroke="#ffffff" stroke-width="4">{html.escape(e.label)}</text>'
        return out

    def _markers(self) -> str:
        colors = {e.color for e in self.edges}
        out = []
        for c in colors:
            k = _cid(c)
            out.append(f'<marker id="m-block-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>')
            out.append(f'<marker id="m-open-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10" fill="none" stroke="{c}" stroke-width="1.5"/></marker>')
            out.append(f'<marker id="m-diamond-{k}" viewBox="0 0 16 10" refX="1" refY="5" markerWidth="12" markerHeight="8" orient="auto-start-reverse"><path d="M0 5L8 0L16 5L8 10z" fill="{c}"/></marker>')
        return "".join(out)

    # ---------------------------------------------------------------- mxGraph
    def _mx(self) -> str:
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        for t in self.texts:
            style = f"text;html=1;fontSize={t.size};fontColor={t.color};fontStyle={1 if t.bold else 0};align={'center' if t.anchor == 'middle' else 'left'};verticalAlign=bottom;"
            w = max(40, len(t.text) * t.size * 0.6)
            x = t.x - w / 2 if t.anchor == "middle" else t.x
            cells.append(f'<mxCell id="{t.id}" value="{html.escape(t.text)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{t.y - t.size - 4}" width="{w}" height="{t.size + 8}" as="geometry"/></mxCell>')
        for b in self.boxes:
            if b.uml:
                value = f"<b>{html.escape(b.title)}</b><hr>" + "<br>".join(html.escape(l) for l in b.lines)
                style = f"rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;strokeColor={b.stroke};fillColor={b.fill};fontSize=11;"
            elif b.container:
                value = f"<b>{html.escape(b.title)}</b>"
                style = f"rounded=1;arcSize=3;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=8;strokeWidth=2;strokeColor={b.stroke};fillColor={b.fill};container=1;"
            elif b.shape == "actor":
                value = html.escape(b.title)
                style = f"shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;strokeColor={b.stroke};"
            else:
                head = f"<b>{html.escape(b.title)}</b>" if b.title and b.bold else html.escape(b.title)
                value = "<br>".join([head] + [f'<font color="{QUIET}" style="font-size:11px">{html.escape(l)}</font>' for l in b.lines] if b.title else b.lines)
                shape = {"ellipse": "ellipse;", "diamond": "rhombus;"}.get(b.shape, "")
                style = f"{shape}rounded={1 if b.rounded else 0};whiteSpace=wrap;html=1;strokeColor={b.stroke};fillColor={b.fill};fontSize={b.font};" + ("dashed=1;" if b.dashed else "")
            cells.append(f'<mxCell id="{b.id}" value="{html.escape(value)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{b.x}" y="{b.y}" width="{b.w}" height="{b.h}" as="geometry"/></mxCell>')
        for e in self.edges:
            arrows = {"block": "block;endFill=1", "open": "open", "none": "none", "diamond": "diamond;endFill=1"}
            style = (f"endArrow={arrows[e.arrow]};startArrow={arrows[e.start_arrow].replace('endFill', 'startFill')};html=1;rounded=0;"
                     f"strokeColor={e.color};fontSize=11;fontColor={QUIET};" + ("dashed=1;" if e.dashed else ""))
            pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in e.points[1:-1])
            (sx, sy), (tx, ty) = e.points[0], e.points[-1]
            cells.append(f'<mxCell id="{e.id}" value="{html.escape(e.label)}" style="{style}" edge="1" parent="1">'
                         f'<mxGeometry relative="1" as="geometry"><mxPoint x="{sx}" y="{sy}" as="sourcePoint"/>'
                         f'<mxPoint x="{tx}" y="{ty}" as="targetPoint"/><Array as="points">{pts}</Array></mxGeometry></mxCell>')
        model = f'<mxGraphModel dx="{self.width}" dy="{self.height}" grid="1" gridSize="8" page="0"><root>{"".join(cells)}</root></mxGraphModel>'
        raw = zlib.compressobj(9, zlib.DEFLATED, -15)
        packed = base64.b64encode(raw.compress(quote(model, safe="").encode()) + raw.flush()).decode()
        return f'<mxfile host="multimate-tools" type="device"><diagram id="{self.name}" name="{html.escape(self.title or self.name)}">{packed}</diagram></mxfile>'

    def write(self, path: Path) -> None:
        body = [f'<rect x="0" y="0" width="{self.width}" height="{self.height}" fill="#ffffff"/>']
        if self.title:
            body.append(self._t(24, 34, self.title, 16, True, INK))
        body += [self._svg_box(b) for b in self.boxes if b.container]
        body += [self._svg_edge(e) for e in self.edges]
        body += [self._svg_box(b) for b in self.boxes if not b.container]
        body += [self._t(t.x, t.y, t.text, t.size, t.bold, t.color, t.anchor) for t in self.texts]
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{self.width}" height="{self.height}" '
               f'viewBox="0 0 {self.width} {self.height}" content="{html.escape(self._mx())}">'
               f'<defs>{self._markers()}</defs>{"".join(body)}</svg>')
        path.write_text(svg, encoding="utf-8")


def _cid(color: str) -> str:
    return color.lstrip("#")
