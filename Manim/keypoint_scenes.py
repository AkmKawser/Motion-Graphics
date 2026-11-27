from manimlib import *
import numpy as np


def cmu_text(tex_str: str, font_size: int = 48, color=WHITE, **kwargs) -> TexText:
    """Authentic 3Blue1Brown Computer Modern LaTeX text via MiKTeX."""
    return TexText(tex_str, font_size=font_size, color=color, template="basic", **kwargs)


def cmu_math(tex_str: str, font_size: int = 48, color=WHITE, **kwargs) -> Tex:
    """Authentic 3Blue1Brown Computer Modern LaTeX math via MiKTeX."""
    return Tex(tex_str, font_size=font_size, color=color, template="basic", **kwargs)


def make_3b1b_pattern_circle(radius: float = 1.65, color: str = "#20E2B6") -> VGroup:
    """
    Recreates the iconic 3Blue1Brown teal dot-and-bar circle from Sample.mp4 (01:00).
    """
    outer = Circle(radius=radius, stroke_color=WHITE, stroke_width=3)
    pattern = VGroup()
    xs = np.linspace(-radius * 0.72, radius * 0.72, 5)
    ys = np.linspace(-radius * 0.72, radius * 0.72, 6)
    for r_idx, y in enumerate(ys):
        for c_idx, x in enumerate(xs):
            if x * x + y * y <= (radius * 0.82) ** 2:
                if (r_idx + c_idx) % 2 == 0:
                    elem = Dot(point=np.array([x, y, 0.0]), radius=0.11, fill_color=color, fill_opacity=1.0, stroke_width=0)
                else:
                    elem = RoundedRectangle(
                        width=0.34,
                        height=0.14,
                        corner_radius=0.05,
                        fill_color=color,
                        fill_opacity=1.0,
                        stroke_width=0,
                    ).move_to(np.array([x, y, 0.0]))
                pattern.add(elem)
    return VGroup(outer, pattern)


def make_3b1b_lightbulb_circle(radius: float = 1.65) -> VGroup:
    """
    Recreates the iconic 3Blue1Brown yellow lightbulb circle from Sample.mp4 (01:03).
    """
    outer = Circle(radius=radius, stroke_color=WHITE, stroke_width=3)

    bulb_top = Circle(
        radius=0.46,
        fill_color=YELLOW,
        fill_opacity=1.0,
        stroke_color=YELLOW,
        stroke_width=2,
    ).shift(UP * 0.18)
    bulb_neck = Polygon(
        np.array([-0.28, -0.05, 0.0]),
        np.array([0.28, -0.05, 0.0]),
        np.array([0.19, -0.45, 0.0]),
        np.array([-0.19, -0.45, 0.0]),
        fill_color=YELLOW,
        fill_opacity=1.0,
        stroke_color=YELLOW,
        stroke_width=2,
    )
    base_bars = VGroup(
        RoundedRectangle(width=0.36, height=0.07, corner_radius=0.03, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(DOWN * 0.56),
        RoundedRectangle(width=0.32, height=0.07, corner_radius=0.03, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(DOWN * 0.67),
        RoundedRectangle(width=0.22, height=0.07, corner_radius=0.03, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(DOWN * 0.78),
    )
    rays = VGroup()
    center = UP * 0.18
    for angle in np.linspace(-np.pi * 0.25, np.pi * 1.25, 9):
        direction = np.array([np.cos(angle), np.sin(angle), 0.0])
        ray = Line(
            center + direction * 0.64,
            center + direction * 0.96,
            stroke_color=YELLOW,
            stroke_width=5,
        )
        rays.add(ray)

    return VGroup(outer, bulb_top, bulb_neck, base_bars, rays)


class Component1Scene(Scene):
    """
    Segment 1: 69.50s -> 86.60s (Exact duration: 17.10s)
    Styled directly after Sample.mp4 (01:21 - 01:28 & 11:15):
    - Authentic LaTeX Computer Modern Serif title written stroke-by-stroke (`Write`)
    - Full-width curly LaTeX overbrace (`Brace` + `GrowFromCenter`)
    - Three crisp white-bordered 3b1b panels with internal animated mathematical/geometric graphics
    - Yellow SurroundingRectangle highlights and bottom curly underbrace summary
    """

    TARGET_DURATION = 17.10

    def construct(self):
        # Top Computer Modern title (just like "Compression is Intelligence" at 01:21 in Sample.mp4)
        title = cmu_text(
            "1.\\ Discipline, Manners \\& Etiquette",
            font_size=60,
            t2c={"Discipline": BLUE_C, "Manners": TEAL_C, "Etiquette": YELLOW},
        )
        title.to_edge(UP, buff=0.65)

        # Three crisp white-bordered panels below a full-width curly brace (like Sample.mp4 01:22)
        p1_frame = Rectangle(width=4.0, height=2.35, stroke_color=WHITE, stroke_width=2.5)
        p2_frame = Rectangle(width=4.0, height=2.35, stroke_color=WHITE, stroke_width=2.5)
        p3_frame = Rectangle(width=4.0, height=2.35, stroke_color=WHITE, stroke_width=2.5)
        frames = VGroup(p1_frame, p2_frame, p3_frame).arrange(RIGHT, buff=0.45).move_to(DOWN * 0.15)

        top_brace = Brace(frames, UP, buff=0.22)

        # t = 0.0s -> 3.0s: Write title and grow full-width brace + panel frames
        self.play(Write(title), run_time=1.8)
        self.play(
            GrowFromCenter(top_brace),
            ShowCreation(p1_frame),
            ShowCreation(p2_frame),
            ShowCreation(p3_frame),
            run_time=1.4,
        )
        self.wait(1.4)  # reaches t = 4.6s (~74.1s in video, right as professor says "discipline")

        # Panel 1: Discipline (stepped teal blocks like Sample.mp4 01:24 left panel)
        lbl1 = cmu_text("Discipline", font_size=38, color=BLUE_C).move_to(p1_frame.get_top() + DOWN * 0.42)
        bars1 = VGroup(
            Rectangle(width=3.2, height=0.32, fill_color=BLUE_D, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.5),
            Rectangle(width=1.6, height=0.32, fill_color=BLUE_C, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.5),
            Rectangle(width=1.6, height=0.32, fill_color=TEAL_C, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.5),
        )
        bars1[0].move_to(p1_frame.get_center() + DOWN * 0.55)
        bars1[1].next_to(bars1[0], UP, buff=0, aligned_edge=LEFT)
        bars1[2].next_to(bars1[0], UP, buff=0, aligned_edge=RIGHT)
        hl1 = SurroundingRectangle(p1_frame, color=YELLOW, buff=0.06, stroke_width=3)

        self.play(Write(lbl1), FadeIn(bars1, UP * 0.15), ShowCreation(hl1), run_time=1.0)
        self.wait(0.2)

        # Panel 2: Manners (warm histogram bars like Sample.mp4 01:24 center panel)
        lbl2 = cmu_text("Manners", font_size=38, color=TEAL_C).move_to(p2_frame.get_top() + DOWN * 0.42)
        heights = [0.45, 0.85, 0.65, 1.05, 0.75]
        colors2 = ["#E65A4C", "#F08050", "#D95B82", "#C7519C", TEAL_C]
        bars2 = VGroup(*[
            Rectangle(width=0.52, height=h, fill_color=c, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.5)
            for h, c in zip(heights, colors2)
        ]).arrange(RIGHT, buff=0.06, aligned_edge=DOWN).move_to(p2_frame.get_center() + DOWN * 0.32)
        hl2 = SurroundingRectangle(p2_frame, color=YELLOW, buff=0.06, stroke_width=3)

        self.play(
            FadeOut(hl1),
            Write(lbl2),
            LaggedStart(*(FadeIn(b, UP * 0.15) for b in bars2)),
            ShowCreation(hl2),
            run_time=1.0,
        )
        self.wait(0.2)

        # Panel 3: Etiquette (precision number-line / bit-interval bars like Sample.mp4 01:24 right panel)
        lbl3 = cmu_text("Etiquette", font_size=38, color=YELLOW).move_to(p3_frame.get_top() + DOWN * 0.42)
        num_line = NumberLine(x_range=[0, 4, 1], width=3.2, stroke_color=GREY_B, stroke_width=2).move_to(p3_frame.get_center() + UP * 0.02)
        tier1 = Rectangle(width=3.2, height=0.25, fill_color=BLUE_D, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.2).next_to(num_line, DOWN, buff=0.14)
        tier2 = Rectangle(width=2.1, height=0.25, fill_color=TEAL_D, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.2).next_to(tier1, DOWN, buff=0.06)
        bars3 = VGroup(num_line, tier1, tier2)
        hl3 = SurroundingRectangle(p3_frame, color=YELLOW, buff=0.06, stroke_width=3)

        self.play(
            FadeOut(hl2),
            Write(lbl3),
            ShowCreation(num_line),
            FadeIn(tier1, UP * 0.1),
            FadeIn(tier2, UP * 0.1),
            ShowCreation(hl3),
            run_time=1.0,
        )

        # Wait until "inculcate for long time throughout the whole lifelong stages and levels" (~t = 11.2s)
        self.wait(2.8)

        bottom_brace = Brace(frames, DOWN, buff=0.22)
        bottom_caption = cmu_text(
            "Inculcated across all \\textit{lifelong stages \\& levels}",
            font_size=42,
            t2c={"lifelong stages": YELLOW, "levels": YELLOW},
        ).next_to(bottom_brace, DOWN, buff=0.22)

        self.play(
            FadeOut(hl3),
            GrowFromCenter(bottom_brace),
            Write(bottom_caption),
            run_time=1.5,
        )

        remaining = self.TARGET_DURATION - self.time
        if remaining > 0:
            self.wait(remaining)


class Component2Scene(Scene):
    """
    Segment 2: 89.50s -> 101.60s (Exact duration: 12.10s)
    Styled directly after Sample.mp4 (01:00 - 01:18 "Compression is Intelligence"):
    - Computer Modern Serif words above two large white circles
    - Left circle: 3Blue1Brown teal dot-and-bar matrix pattern
    - Right circle: 3Blue1Brown yellow glowing lightbulb with rays
    - Smooth LaTeX arrow and title expansion
    """

    TARGET_DURATION = 12.10

    def construct(self):
        left_circle = make_3b1b_pattern_circle(radius=1.65, color="#20E2B6").move_to(LEFT * 3.35 + DOWN * 0.55)
        right_circle = make_3b1b_lightbulb_circle(radius=1.65).move_to(RIGHT * 3.35 + DOWN * 0.55)

        top_word_left = cmu_text("2.\\ Excellence", font_size=62, color="#20E2B6")
        top_word_mid = cmu_text("in", font_size=56, color=WHITE)
        top_word_right = cmu_text("Education", font_size=62, color=YELLOW)

        top_word_left.next_to(left_circle, UP, buff=0.55)
        top_word_right.next_to(right_circle, UP, buff=0.55)
        top_word_mid.move_to((top_word_left.get_right() + top_word_right.get_left()) / 2)

        # t = 0.0s -> 3.0s: Draw left circle + Write "2. Excellence in Education" + right lightbulb circle
        self.play(
            Write(top_word_left),
            ShowCreation(left_circle[0]),
            LaggedStartMap(FadeIn, left_circle[1], run_time=1.2),
            run_time=1.4,
        )
        self.play(
            Write(top_word_mid),
            Write(top_word_right),
            ShowCreation(right_circle[0]),
            FadeIn(right_circle[1:4], scale=0.85),
            LaggedStartMap(ShowCreation, right_circle[4], run_time=1.0),
            run_time=1.5,
        )

        # Wait until professor says "by the school authority, experienced teachers..." (~t = 6.2s)
        self.wait(3.3)

        # Morph top headers into two-line 3b1b labels with an arrow between them (just like Sample.mp4 01:13!)
        new_left = VGroup(
            cmu_text("Dedicated", font_size=36, color="#20E2B6"),
            cmu_text("School Authority", font_size=50, color="#20E2B6"),
        ).arrange(DOWN, buff=0.12).next_to(left_circle, UP, buff=0.42)

        new_right = VGroup(
            cmu_text("Experienced", font_size=36, color=YELLOW),
            cmu_text("Teachers \\& Faculty", font_size=50, color=YELLOW),
        ).arrange(DOWN, buff=0.12).next_to(right_circle, UP, buff=0.42)

        arrow = Arrow(
            new_left.get_right() + RIGHT * 0.2,
            new_right.get_left() + LEFT * 0.2,
            stroke_color=WHITE,
            stroke_width=4,
            buff=0.15,
        )

        self.play(
            ReplacementTransform(top_word_left, new_left),
            ReplacementTransform(top_word_mid, arrow),
            ReplacementTransform(top_word_right, new_right),
            run_time=1.4,
        )

        remaining = self.TARGET_DURATION - self.time
        if remaining > 0:
            self.wait(remaining)


class Component3Scene(Scene):
    """
    Segment 3: 111.40s -> 129.80s (Exact duration: 18.40s)
    Styled after Sample.mp4 (01:44 - 02:02 side-by-side Information & Entropy graphs).
    """

    TARGET_DURATION = 18.40

    def construct(self):
        title = cmu_text(
            "3.\\ Mental \\& Physical Development",
            font_size=58,
            t2c={"Mental": BLUE_C, "Physical": GREEN_C, "Development": YELLOW},
        ).to_edge(UP, buff=0.55)

        self.play(Write(title), run_time=1.6)
        self.wait(2.4)

        # Left side: Mental Fitness curve + axes (like Sample.mp4 01:45 left graph)
        lbl_left = cmu_text("Mental Fitness", font_size=46, color=BLUE_C).move_to(LEFT * 3.4 + UP * 1.35)
        axes_l = Axes(
            x_range=[0, 5, 1],
            y_range=[0, 4, 1],
            width=4.8,
            height=2.8,
            axis_config={"stroke_color": GREY_B, "stroke_width": 2},
        ).move_to(LEFT * 3.4 + DOWN * 0.65)
        curve = axes_l.get_graph(lambda x: 0.6 + 2.8 * (1 - np.exp(-0.65 * x)), color=BLUE_C, stroke_width=4)

        # Right side: Physical Fitness & Leadership bar chart (like Sample.mp4 01:45 right histogram)
        lbl_right = cmu_text("Physical \\& Leadership", font_size=46, color=YELLOW).move_to(RIGHT * 3.4 + UP * 1.35)
        base_line = Line(RIGHT * 1.0 + DOWN * 2.05, RIGHT * 5.8 + DOWN * 2.05, stroke_color=GREY_B, stroke_width=2)
        bar_hs = [1.2, 1.65, 1.45, 2.05, 1.85, 2.45]
        bars_r = VGroup(*[
            Rectangle(width=0.72, height=h, fill_color=YELLOW, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.2)
            for h in bar_hs
        ]).arrange(RIGHT, buff=0.04, aligned_edge=DOWN).next_to(base_line, UP, buff=0)

        self.play(Write(lbl_left), ShowCreation(axes_l), ShowCreation(curve), run_time=1.6)
        self.wait(1.2)
        self.play(
            Write(lbl_right),
            ShowCreation(base_line),
            LaggedStart(*(FadeIn(b, UP * 0.2) for b in bars_r)),
            run_time=1.6,
        )
        self.wait(2.5)

        brace = Brace(VGroup(axes_l, bars_r), DOWN, buff=0.25)
        footer = cmu_text(
            "Prepared for \\textit{Leadership Acquaintance \\& Activities}",
            font_size=40,
            t2c={"Leadership Acquaintance \\& Activities": YELLOW},
        ).next_to(brace, DOWN, buff=0.2)

        self.play(GrowFromCenter(brace), Write(footer), run_time=1.4)

        remaining = self.TARGET_DURATION - self.time
        if remaining > 0:
            self.wait(remaining)


class SchoolHighlightsScene(Scene):
    """
    Segment 4: 147.30s -> 161.90s (Exact duration: 14.60s)
    Styled after Sample.mp4 (04:18 & 23:55 stacked probability/feature blocks + Computer Modern labels).
    """

    TARGET_DURATION = 14.60

    def construct(self):
        title = cmu_text(
            "Naafein International Academy",
            font_size=60,
            t2c={"Naafein": YELLOW, "Academy": BLUE_C},
        ).to_edge(UP, buff=0.6)

        self.play(Write(title), run_time=1.5)
        self.wait(1.0)

        # Three stepped 3b1b blocks (like Sample.mp4 04:19 / 05:00)
        b1 = Rectangle(width=3.6, height=1.2, fill_color="#E65A4C", fill_opacity=0.9, stroke_color=WHITE, stroke_width=2)
        b2 = Rectangle(width=3.6, height=1.7, fill_color="#D95B82", fill_opacity=0.9, stroke_color=WHITE, stroke_width=2)
        b3 = Rectangle(width=3.6, height=2.2, fill_color=TEAL_C, fill_opacity=0.9, stroke_color=WHITE, stroke_width=2)
        blocks = VGroup(b1, b2, b3).arrange(RIGHT, buff=0.35, aligned_edge=DOWN).move_to(DOWN * 0.15)

        t1 = cmu_text("Morality", font_size=40, color=WHITE).move_to(b1.get_center())
        t2 = cmu_text("Cognitive Growth", font_size=36, color=WHITE).move_to(b2.get_center())
        t3 = cmu_text("1-to-1 Care", font_size=40, color=WHITE).move_to(b3.get_center())

        s1 = cmu_text("Character", font_size=32, color="#E65A4C").next_to(b1, DOWN, buff=0.3)
        s2 = cmu_text("Intellect", font_size=32, color="#D95B82").next_to(b2, DOWN, buff=0.3)
        s3 = cmu_text("Mentorship", font_size=32, color=TEAL_C).next_to(b3, DOWN, buff=0.3)

        self.play(FadeIn(b1, UP * 0.2), Write(t1), Write(s1), run_time=1.2)
        self.wait(0.8)
        self.play(FadeIn(b2, UP * 0.2), Write(t2), Write(s2), run_time=1.2)
        self.wait(1.8)
        self.play(FadeIn(b3, UP * 0.2), Write(t3), Write(s3), run_time=1.2)

        hl = SurroundingRectangle(b3, color=YELLOW, buff=0.08, stroke_width=3.5)
        self.play(ShowCreation(hl), run_time=0.9)

        remaining = self.TARGET_DURATION - self.time
        if remaining > 0:
            self.wait(remaining)


class ContactCTAScene(Scene):
    """
    Segment 5: 174.50s -> 190.50s (Exact duration: 16.00s)
    Styled after Sample.mp4 (23:55 4-quadrant white divider layout + 30:55 centered serif CTA).
    """

    TARGET_DURATION = 16.00

    def construct(self):
        h_line = Line(LEFT * 6.5, RIGHT * 6.5, stroke_color=GREY_B, stroke_width=2)
        v_line = Line(DOWN * 3.2, UP * 1.8, stroke_color=GREY_B, stroke_width=2)

        header = cmu_text(
            "Visit Naafein International Academy",
            font_size=56,
            t2c={"Naafein International Academy": YELLOW},
        ).to_edge(UP, buff=0.55)

        q1 = VGroup(
            cmu_text("1.\\ Discipline \\& Manners", font_size=36, color=BLUE_C),
            cmu_text("Lifelong character \\& etiquette", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.15).move_to(LEFT * 3.3 + UP * 0.85)

        q2 = VGroup(
            cmu_text("2.\\ Excellence in Education", font_size=36, color=TEAL_C),
            cmu_text("Dedicated authority \\& teachers", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.15).move_to(RIGHT * 3.3 + UP * 0.85)

        q3 = VGroup(
            cmu_text("3.\\ Mental \\& Physical Growth", font_size=36, color=GREEN_C),
            cmu_text("Fitness, leadership \\& 1-to-1 care", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.15).move_to(LEFT * 3.3 + DOWN * 1.45)

        q4 = VGroup(
            cmu_text("www.nia.edu.bd", font_size=40, color=YELLOW),
            cmu_text("01805023220-22 \\quad Mirpur \\#07, Dhaka", font_size=28, color=WHITE),
        ).arrange(DOWN, buff=0.18).move_to(RIGHT * 3.3 + DOWN * 1.45)

        box = SurroundingRectangle(q4, color=YELLOW, buff=0.22, stroke_width=2.5)

        self.play(Write(header), ShowCreation(h_line), ShowCreation(v_line), run_time=1.5)
        self.play(Write(q1), Write(q2), run_time=1.4)
        self.play(Write(q3), Write(q4), ShowCreation(box), run_time=1.5)

        remaining = self.TARGET_DURATION - self.time
        if remaining > 0:
            self.wait(remaining)
