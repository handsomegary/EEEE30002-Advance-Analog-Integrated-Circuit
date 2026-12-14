"""Block-diagram primitives (matplotlib) shared by all project reports.

Style follows the Project 3 figure `fig1_ota_c_block_diagram.svg`: black lines on
white, bold Arial labels, triangles for amplifiers / transconductors, a circle
for summing nodes, solid lines for the signal path and dashed lines for
common-mode / bias / control paths.  Every diagram is saved as .svg, .pdf and .png.

Coordinates are in "grid units"; 1 unit = 1 inch at scale 1.  Typical use:

    from bd_lib import Diagram
    d = Diagram(width=10, height=4.6)
    a = d.amp(2.0, 2.5, 'G_I')               # triangle pointing right, returns anchors
    d.wire([(0.3, 2.5), a.inp], arrow=True)   # polyline, arrow at the end
    d.text(0.9, 2.9, r'v_{in}')               # mathtext subscripts are allowed
    d.save('figures/fig_block_diagram')

Labels: plain strings are drawn in bold Arial.  Use `_{}` for subscripts
(e.g. 'C_{F}', 'V_{CM}'); the text is passed through matplotlib mathtext with a
bold sans font, so do not add your own $...$.
"""
from types import SimpleNamespace as NS

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle

matplotlib.rcParams.update({
    'font.family': 'Arial', 'font.weight': 'bold', 'mathtext.fontset': 'custom',
    'mathtext.rm': 'Arial:bold', 'mathtext.it': 'Arial:bold', 'mathtext.bf': 'Arial:bold',
    'mathtext.default': 'rm', 'svg.fonttype': 'path', 'pdf.fonttype': 42,
})

INK = '#121212'


def _fmt(s):
    """Wrap a label for mathtext when it contains sub/superscripts or TeX commands."""
    if s is None:
        return ''
    if '$' in s:
        return s
    if any(c in s for c in '_^\\'):
        out = []
        for line in s.split('\n'):
            if any(c in line for c in '_^\\'):
                line = '$' + line.replace(' ', r'\ ') + '$'
            out.append(line)
        return '\n'.join(out)
    return s


class Diagram:
    def __init__(self, width=10.0, height=4.6, lw=1.6, fs=13):
        self.w, self.h, self.lw, self.fs = width, height, lw, fs
        self.fig = plt.figure(figsize=(width, height))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)
        self.ax.set_aspect('equal')
        self.ax.axis('off')

    # ---- text -------------------------------------------------------------
    def text(self, x, y, s, size=None, ha='center', va='center', **kw):
        self.ax.text(x, y, _fmt(s), fontsize=size or self.fs, ha=ha, va=va, color=INK,
                     fontweight='bold', linespacing=1.15, **kw)

    # ---- wires ------------------------------------------------------------
    def wire(self, pts, arrow=False, dashed=False, start_arrow=False, lw=None):
        """Polyline through pts [(x, y), ...]; arrow=True puts an arrowhead at the last point."""
        lw = lw or self.lw
        ls = (0, (4, 3)) if dashed else 'solid'
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        self.ax.plot(xs, ys, color=INK, lw=lw, ls=ls, solid_capstyle='round', solid_joinstyle='miter', zorder=2)
        if arrow:
            self._head(pts[-2], pts[-1])
        if start_arrow:
            self._head(pts[1], pts[0])

    def _head(self, p0, p1, size=0.13):
        import math
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy) or 1.0
        ux, uy = dx / n, dy / n
        bx, by = p1[0] - ux * size, p1[1] - uy * size
        hw = size * 0.42
        self.ax.add_patch(Polygon([(p1[0], p1[1]), (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)],
                                  closed=True, fc=INK, ec=INK, lw=0.5, zorder=3))

    def dot(self, x, y, r=0.045):
        self.ax.add_patch(Circle((x, y), r, fc=INK, ec=INK, zorder=4))

    def port(self, x, y, r=0.055):
        """Open terminal circle."""
        self.ax.add_patch(Circle((x, y), r, fc='white', ec=INK, lw=self.lw, zorder=4))

    # ---- blocks -----------------------------------------------------------
    def amp(self, x, y, label='', w=1.0, h=0.9, direction='right', size=None, diff=False):
        """Triangle amplifier centred at (x, y).  Returns anchors inp/out/top/bot (+ inp_p/inp_n,
        out_p/out_n when diff=True, spaced h/4 from the axis)."""
        s = 1 if direction == 'right' else -1
        base, tip = x - s * w / 2, x + s * w / 2
        self.ax.add_patch(Polygon([(base, y + h / 2), (base, y - h / 2), (tip, y)], closed=True,
                                  fc='white', ec=INK, lw=self.lw * 1.25, joinstyle='miter', zorder=3))
        self.text(x - s * w * 0.14, y, label, size=size or self.fs + 3, zorder=5)
        a = NS(inp=(base, y), out=(tip, y), top=(x, y + h / 4), bot=(x, y - h / 4), c=(x, y))
        if diff:
            a.inp_p, a.inp_n = (base, y + h / 4), (base, y - h / 4)
            xo = x + s * w / 4      # point on the sloped edge at +/- h/4
            a.out_p, a.out_n = (xo, y + h / 4), (xo, y - h / 4)
        return a

    def box(self, x, y, label='', w=1.4, h=0.7, size=None, dashed=False):
        """Rectangle centred at (x, y).  Returns anchors left/right/top/bot."""
        self.ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc='white', ec=INK, lw=self.lw * 1.25,
                                    ls=(0, (4, 3)) if dashed else 'solid', zorder=3))
        self.text(x, y, label, size=size or self.fs, zorder=5)
        return NS(left=(x - w / 2, y), right=(x + w / 2, y), top=(x, y + h / 2), bot=(x, y - h / 2), c=(x, y))

    def summer(self, x, y, r=0.2, signs=None):
        """Summing node.  signs: dict such as {'left': '+', 'bot': '-'}."""
        self.ax.add_patch(Circle((x, y), r, fc='white', ec=INK, lw=self.lw * 1.25, zorder=3))
        self.text(x, y, r'$\Sigma$', size=self.fs + 1, zorder=5)
        off = {'left': (-r - 0.14, 0.2), 'right': (r + 0.14, 0.2), 'top': (0.2, r + 0.14), 'bot': (0.2, -r - 0.14)}
        for side, sg in (signs or {}).items():
            self.text(x + off[side][0], y + off[side][1], sg, size=self.fs)
        return NS(left=(x - r, y), right=(x + r, y), top=(x, y + r), bot=(x, y - r), c=(x, y))

    # ---- passive symbols --------------------------------------------------
    def cap(self, x, y, label='', horizontal=False, gap=0.09, plate=0.34, lead=0.32, label_side=None):
        """Capacitor centred at (x, y).  Returns anchors a/b at the lead ends
        (a = top or left, b = bottom or right)."""
        lw = self.lw
        if horizontal:
            self.ax.plot([x - gap / 2] * 2, [y - plate / 2, y + plate / 2], color=INK, lw=lw, zorder=3)
            self.ax.plot([x + gap / 2] * 2, [y - plate / 2, y + plate / 2], color=INK, lw=lw, zorder=3)
            self.ax.plot([x - gap / 2 - lead, x - gap / 2], [y, y], color=INK, lw=lw, zorder=2)
            self.ax.plot([x + gap / 2, x + gap / 2 + lead], [y, y], color=INK, lw=lw, zorder=2)
            if label:
                self.text(x, y + (plate / 2 + 0.2) * (-1 if label_side == 'below' else 1), label)
            return NS(a=(x - gap / 2 - lead, y), b=(x + gap / 2 + lead, y))
        self.ax.plot([x - plate / 2, x + plate / 2], [y + gap / 2] * 2, color=INK, lw=lw, zorder=3)
        self.ax.plot([x - plate / 2, x + plate / 2], [y - gap / 2] * 2, color=INK, lw=lw, zorder=3)
        self.ax.plot([x, x], [y + gap / 2, y + gap / 2 + lead], color=INK, lw=lw, zorder=2)
        self.ax.plot([x, x], [y - gap / 2 - lead, y - gap / 2], color=INK, lw=lw, zorder=2)
        if label:
            if label_side == 'left':
                self.text(x - plate / 2 - 0.1, y, label, ha='right')
            else:
                self.text(x + plate / 2 + 0.1, y, label, ha='left')
        return NS(a=(x, y + gap / 2 + lead), b=(x, y - gap / 2 - lead))

    def res(self, x, y, label='', horizontal=True, length=0.7, h=0.12, n=6, label_side='above'):
        """Zig-zag resistor centred at (x, y).  Returns anchors a/b (left/right or top/bottom)."""
        import numpy as np
        t = np.linspace(-length / 2, length / 2, 2 * n + 1)
        z = np.zeros_like(t)
        z[1:-1:2] = h
        z[2:-1:2] = -h
        z[1:-1] = [h if i % 2 == 0 else -h for i in range(len(t) - 2)]
        if horizontal:
            self.ax.plot(t + x, z + y, color=INK, lw=self.lw, solid_joinstyle='miter', zorder=3)
            if label:
                self.text(x, y + (h + 0.2) * (1 if label_side == 'above' else -1), label)
            return NS(a=(x - length / 2, y), b=(x + length / 2, y))
        self.ax.plot(z + x, t + y, color=INK, lw=self.lw, solid_joinstyle='miter', zorder=3)
        if label:
            if label_side == 'left':
                self.text(x - h - 0.1, y, label, ha='right')
            else:
                self.text(x + h + 0.1, y, label, ha='left')
        return NS(a=(x, y + length / 2), b=(x, y - length / 2))

    def switch(self, x, y, label='', length=0.5, label_side='above'):
        """Open switch drawn horizontally, centred at (x, y).  Returns anchors a/b (left/right)."""
        a, b = (x - length / 2, y), (x + length / 2, y)
        self.port(*a, r=0.04)
        self.port(*b, r=0.04)
        self.ax.plot([a[0] + 0.04, b[0] - 0.06], [y + 0.02, y + 0.2], color=INK, lw=self.lw, zorder=3)
        if label:
            self.text(x, y + (0.36 if label_side == 'above' else -0.24), label, size=self.fs - 1)
        return NS(a=a, b=b)

    def ground(self, x, y, label=None, w=0.3):
        """Reference / supply bar under a vertical lead ending at (x, y)."""
        self.ax.plot([x - w / 2, x + w / 2], [y, y], color=INK, lw=self.lw, zorder=3)
        if label:
            self.text(x, y - 0.2, label, size=self.fs - 1)
        else:
            self.ax.plot([x - w / 3.2, x + w / 3.2], [y - 0.06] * 2, color=INK, lw=self.lw, zorder=3)
            self.ax.plot([x - w / 8, x + w / 8], [y - 0.12] * 2, color=INK, lw=self.lw, zorder=3)

    def legend(self, x, y, items):
        """items: list of (label, dashed_bool); drawn left to right starting at (x, y)."""
        for label, dashed in items:
            self.wire([(x, y), (x + 0.45, y)], dashed=dashed)
            self.text(x + 0.55, y, label, size=self.fs - 2, ha='left')
            x += 0.75 + 0.092 * len(label) * (self.fs - 2) / 11

    def save(self, stem, dpi=300):
        for ext in ('svg', 'pdf', 'png'):
            self.fig.savefig('%s.%s' % (stem, ext), dpi=dpi, facecolor='white')
        plt.close(self.fig)
