"""DrawAI inserts (Manim CE 0.19).

Rendered on black; Remotion overlays them with a screen blend so only the light
lines survive. Geometry only -- every label stays in the Remotion layer so the
typography matches the rest of the film.
"""
import math
import numpy as np
from manim import *

VIOLET = "#B9A5FF"
MAGENTA = "#D98CF5"
AXIS = "#4A4A6E"
FAINT = "#3F3F63"


class EulerSpiral(Scene):
    """Partial sums of e^i: the series walks around i's four phases and converges."""

    def construct(self):
        self.camera.background_color = BLACK
        plane = ComplexPlane(
            x_range=[-0.45, 1.45, 0.25],
            y_range=[-0.45, 1.45, 0.25],
            x_length=13.2,
            y_length=13.2,
            background_line_style={"stroke_color": "#2A2A44", "stroke_width": 1.4, "stroke_opacity": 0.9},
            axis_config={"color": AXIS, "stroke_width": 2.4, "include_ticks": True, "tick_size": 0.07},
        )
        u = float(np.linalg.norm(plane.c2p(1, 0) - plane.c2p(0, 0)))
        unit = Circle(radius=u, color=FAINT, stroke_width=2.6).move_to(plane.c2p(0, 0))
        unit.set_stroke(opacity=0.7)
        self.add(plane, unit)

        pts, s = [], 0j
        for k in range(11):
            s += (1j ** k) / math.factorial(k)
            pts.append(s)

        limit = complex(math.cos(1), math.sin(1))
        limit_dot = Dot(plane.c2p(limit.real, limit.imag), radius=0.13, color=MAGENTA)

        theta = ValueTracker(0.0)

        def spoke():
            t = theta.get_value()
            return Line(plane.c2p(0, 0), plane.c2p(math.cos(t), math.sin(t)),
                        color=MAGENTA, stroke_width=2.2).set_stroke(opacity=0.55)

        def sweep():
            t = max(0.001, theta.get_value())
            return Arc(radius=u * 0.42, start_angle=0, angle=t, color="#34CFF0", stroke_width=3.4)

        self.add(always_redraw(spoke), always_redraw(sweep))

        start = Dot(plane.c2p(0, 0), radius=0.08, color="#8C8CFF")
        self.play(FadeIn(start), run_time=0.6)

        for i in range(1, len(pts)):
            newp = plane.c2p(pts[i].real, pts[i].imag)
            prev = plane.c2p(pts[i - 1].real, pts[i - 1].imag)
            seg = VMobject(stroke_width=7, color=VIOLET)
            seg.set_points_as_corners([prev, newp])
            dot = Dot(newp, radius=0.085, color="#FFFFFF")
            ang = math.atan2(pts[i].imag, pts[i].real) if abs(pts[i]) > 0 else 0
            self.play(
                Create(seg, run_time=1.05),
                FadeIn(dot, run_time=0.28),
                theta.animate.set_value(ang),
                run_time=1.05,
            )

        self.play(FadeIn(limit_dot, scale=0.6), run_time=1.0)
        glow = Circle(radius=0.5, color=MAGENTA, stroke_width=2.4).move_to(limit_dot)
        glow.set_stroke(opacity=0.0)
        self.play(glow.animate.set_stroke(opacity=0.5).scale(1.5), run_time=1.6)
        self.wait(4.4)
        self.play(glow.animate.set_stroke(opacity=0.18), run_time=1.2)
        self.wait(2.0)


class Phasor(Scene):
    """A vector of constant length on the unit circle: only the angle changes."""

    def construct(self):
        self.camera.background_color = BLACK
        plane = ComplexPlane(
            x_range=[-1.35, 1.35, 0.5],
            y_range=[-1.35, 1.35, 0.5],
            x_length=12.4,
            y_length=12.4,
            background_line_style={"stroke_color": "#2A2A44", "stroke_width": 1.4, "stroke_opacity": 0.7},
            axis_config={"color": AXIS, "stroke_width": 2.4, "include_ticks": True, "tick_size": 0.07},
        )
        u = float(np.linalg.norm(plane.c2p(1, 0) - plane.c2p(0, 0)))
        circ = Circle(radius=u, color=FAINT, stroke_width=2.6).move_to(plane.c2p(0, 0))
        circ.set_stroke(opacity=0.75)
        self.add(plane, circ)

        theta = ValueTracker(0.0)

        def vec():
            t = theta.get_value()
            return Arrow(
                plane.c2p(0, 0),
                plane.c2p(math.cos(t), math.sin(t)),
                color="#FFFFFF",
                buff=0,
                stroke_width=5,
                max_tip_length_to_length_ratio=0.09,
            )

        def tip():
            t = theta.get_value()
            return Dot(plane.c2p(math.cos(t), math.sin(t)), radius=0.11, color=MAGENTA)

        def proj():
            t = theta.get_value()
            return DashedLine(plane.c2p(math.cos(t), math.sin(t)), plane.c2p(math.cos(t), 0),
                              color="#6A6A8A", stroke_width=2, dash_length=0.12)

        def arc():
            return Arc(radius=u * 0.34, start_angle=0, angle=max(0.001, theta.get_value()),
                       color="#34CFF0", stroke_width=3.6)

        self.add(always_redraw(vec), always_redraw(tip), always_redraw(proj), always_redraw(arc))
        self.wait(0.8)
        self.play(theta.animate.set_value(2 * math.pi), run_time=13.5, rate_func=linear)
        self.wait(0.5)
        self.play(theta.animate.set_value(1.0), run_time=3.2, rate_func=smooth)
        self.wait(4.0)
