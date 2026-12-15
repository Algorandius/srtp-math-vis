"""导数的定义。沿用极限系列的图元、字幕与片头。"""
import json
from pathlib import Path

import numpy as np
from manim import *
from _components import C_TERM, C_EPS, C_N, C_FAIL, C_DIM, FONT, make_axes, func_curve, rich_text, xticks

SCRIPT = json.loads(Path(__file__).with_name("derivative_script.json").read_text(encoding="utf8"))

# 每个式子对应剧本中的一拍。数值例子使用同一个横步 h。
FORMULAS = [
    [r"P=(1,1)", r"y-1=k(x-1)", r"Q=(2,4)", r"k_{PQ}=\frac{\Delta y}{\Delta x}", r"Q\to P,\quad h\to0"],
    [r"h=2-1=1", r"\frac{4-1}{2-1}=3", r"\frac{2.25-1}{0.5}=2.5", r"\frac{(1+h)^2-1}{h}", r"\frac{2h+h^2}{h}=2+h"],
    [r"h=0.1,\quad k=2.1",r"h=0.02,\quad k=2.02",r"h=-0.5,\quad k=1.5",r"h=-0.02,\quad k=1.98",r"y-1=2(x-1)"],
    [r"P=(a,f(a))",r"Q=(a+h,f(a+h))",r"\frac{f(a+h)-f(a)}{h}",r"f'(a)=\lim_{h\to0}\frac{f(a+h)-f(a)}{h}",r"h\ne0,\qquad h\to0"],
    [r"a=0.5,\quad k=1",r"a=0,\quad k=0",r"a=-1,\quad k=-2",r"\frac{(a+h)^2-a^2}{h}=2a+h",r"f(x)=x^2\quad\Rightarrow\quad f'(a)=2a"],
    [r"(a+h)^2-a^2",r"a\cdot h",r"ah+ah+h^2",r"\frac{2ah+h^2}{h}=2a+h",r"\lim_{h\to0^+}(2a+h)=2a"],
    [r"f(x)=|x|",r"h>0:\quad \frac{|h|}{h}=1",r"h<0:\quad \frac{|h|}{h}=-1",r"f'_-(0)=-1\ne1=f'_+(0)",r"f(x)=x^2,\quad f'(0)=0"],
    [r"y_{\rm tan}=1+2h",r"h=0.2:\quad 0.44-0.40=0.04",r"h=0.1:\quad 0.21-0.20=0.01",r"dy=f'(a)\,dx",r"v(t)=\lim_{h\to0}\frac{s(t+h)-s(t)}{h}"],
]


# 每一拍的观察时间与字幕读完后的留白，单位为秒。
# 数值代入短停，首次定义、面积分解和反例给出较长的读图时间。
MOTION = [
    (2, 2.4, 2.6, 3.5, 4), (3.4, 1.8, 3.8, 3.6, 2.8),
    (3.8, 3.2, 3.8, 3.2, 3.6), (2.8, 3.8, 3.8, 4.8, 3.8),
    (3.4, 3.6, 3.8, 4.2, 3.8), (2.8, 3.4, 3.8, 4.2, 4.2),
    (2.4, 4.2, 4.2, 3.8, 3.8), (3.6, 4.2, 4.2, 3.8, 3.4),
]
READ = [
    (2.2, 1.8, 2.5, 3.2, 2), (1.8, 2.4, 2.5, 3.8, 3.8),
    (2.3, 1.8, 2.3, 2.6, 3.8), (2.5, 2.8, 3.2, 5, 4),
    (2, 2, 2.5, 4, 3.4), (2.8, 2.8, 3.5, 4, 3.8),
    (2.5, 2.8, 2.8, 4, 3.8), (3, 3.8, 3.8, 4.5, 3),
]


def words(value, size, color=WHITE):
    return Text(value, font=FONT, font_size=size, color=color, disable_ligatures=True)


def fit(mob, maximum):
    if mob.width > maximum:
        mob.scale_to_fit_width(maximum)
    return mob


class DerivativeDefinition(Scene):
    def construct(self):
        self.camera.background_color = BLACK
        for chapter, (name, beats) in enumerate(SCRIPT):
            self.next_section(name)
            self.a = ValueTracker(1)
            self.h = ValueTracker(1)
            if chapter == 0:
                title = Text("导数的定义", font=FONT).scale(.95)
                sub = Text("割线的极限与曲线的切线", font=FONT, color=GREY).scale(.46)
                sub.next_to(title, DOWN, buff=.45)
                self.play(Write(title), run_time=1.7)
                self.play(Write(sub), run_time=1.6)
                self.wait(.8)
                self.play(FadeOut(title), FadeOut(sub), run_time=1.4)
            if 1 <= chapter <= 4:
                self.add(*self.plot_objects, self.anchor)
            elif chapter != 5:
                self.graph(chapter)
            else:
                self.area_origin = np.array([-4.9, -1.65, 0.])
                self.h.set_value(.66)
                self.step_label = MathTex("h",color=C_N,font_size=30)
            if chapter != 5:
                self.annotate_graph(chapter)
            caption = formula = None
            for i, line in enumerate(beats):
                if caption is not None:
                    self.play(Unwrite(caption), FadeOut(formula), run_time=1)
                caption = self.note(line)
                formula = fit(MathTex(FORMULAS[chapter][i], font_size=48), 5.75)
                formula.move_to([3.61, -.1, 0]).set_z_index(10)
                self.play(Write(caption), run_time=1.55)
                changes = self.illustrate(chapter, i)
                if chapter != 5:
                    changes.extend(self.frame_graph(chapter, i))
                self.play(Write(formula), *changes, run_time=MOTION[chapter][i], rate_func=smooth)
                if (chapter, i) in ((2,4), (6,3), (7,4)):
                    self.remove(self.masks)
                self.wait(READ[chapter][i], frozen_frame=True)
                if chapter == 7 and i == 3:
                    self.compare_increments(caption, formula)
                    caption = None
            details = {2: self.compare_slopes, 3: self.read_definition, 4: self.trace_derivative,
                       5: self.area_ratio, 7: self.position_and_speed}
            if chapter in details:
                self.play(FadeOut(caption), FadeOut(formula), run_time=.7)
                details[chapter]()
            keep = (*self.plot_objects, self.anchor) if chapter < 4 else ()
            visible = [m for m in self.mobjects if m not in keep and len(m.get_all_points())]
            for mob in visible:
                mob.clear_updaters()
            self.play(*[FadeOut(mob) for mob in visible], run_time=1.2)
            self.clear()

    def note(self, line):
        return rich_text(line, max_width=config.frame_width * .78).move_to(UP * 3.4).set_z_index(10)

    def compare_slopes(self):
        title = self.note("把两侧的差商并排记录，可以看清它们怎样趋于同一个值")
        self.play(Write(title), run_time=1.8)
        headings = VGroup(words("左侧", 27, C_N), words("右侧", 27, C_TERM))
        for head, x in zip(headings, (2.0, 5.0)):
            head.move_to([x, 1.65, 0])
        self.play(FadeIn(headings), run_time=1)
        # 配对绘制同样大小、方向相反的步长。两个斜率围住极限值。
        step = ValueTracker(.8)
        def paired_chord(sign, color):
            h = sign * step.get_value()
            line = self.slope_line(1, 2+h, color)
            return VGroup(line, Dot(self.axes.c2p(1+h, (1+h)**2), radius=.06, color=color))
        left = always_redraw(lambda: paired_chord(-1, C_N))
        right = always_redraw(lambda: paired_chord(1, C_TERM))
        self.add(left, right)
        for index, h in enumerate((.5, .1, .01)):
            self.play(step.animate.set_value(h), run_time=2.6)
            rows = VGroup(*[MathTex(f"2{sign}{h:g}={2+factor*h:g}", font_size=34,
                                    color=color).move_to([x, .85-index*.77, 0])
                            for sign, factor, color, x in (("-", -1, C_N, 2), ("+", 1, C_TERM, 5))])
            self.play(Write(rows), run_time=1.6)
            self.wait(1.7, frozen_frame=True)
        conclusion = MathTex(r"f'(1)=2", font_size=48, color=C_EPS).move_to([3.5,-1.85,0])
        self.play(Write(conclusion), run_time=2)
        self.wait(3.4, frozen_frame=True)

    def read_definition(self):
        title = self.note("在图上分别量出分子和分母，再观察它们的比值")
        self.play(Write(title), self.h.animate.set_value(.75), run_time=2.8)
        ax = self.axes
        def width_mark():
            h = self.h.get_value()
            return Line(ax.c2p(1,1), ax.c2p(1+h,1), color=C_N, stroke_width=7)
        def height_mark():
            h = self.h.get_value()
            return Line(ax.c2p(1+h,1), ax.c2p(1+h,(1+h)**2), color=C_TERM, stroke_width=7)
        width = always_redraw(width_mark)
        height = always_redraw(height_mark)
        dx = MathTex(r"\Delta x=h", color=C_N).move_to([3.6,1.35,0])
        dy = MathTex(r"\Delta y=(1+h)^2-1", color=C_TERM).next_to(dx, DOWN, buff=.48)
        ratio = MathTex(r"\frac{\Delta y}{\Delta x}=2+h", font_size=46).next_to(dy, DOWN, buff=.55)
        self.play(Create(width), Write(dx), run_time=2.6)
        self.wait(2, frozen_frame=True)
        self.play(Create(height), Write(dy), run_time=3)
        self.wait(2.6, frozen_frame=True)
        self.play(Write(ratio), run_time=2.4)
        self.play(self.h.animate.set_value(.06), run_time=4.2)
        final = self.note("两个增量都趋于零，它们的比值却趋于二")
        self.play(ReplacementTransform(title,final), run_time=1.4)
        self.play(self.h.animate.set_value(.012), run_time=3)
        self.wait(3.8, frozen_frame=True)

    def trace_derivative(self):
        title = self.note("在右图记录切点的横坐标和斜率，就能画出导函数")
        self.play(Write(title), self.a.animate.set_value(-1.35), run_time=3.5)
        ax = make_axes([-1.6,1.6,1], [-3.2,3.2,1], x_length=4.7, y_length=3.9,
                       center=np.array([3.57,-.26,0.]))
        labels = ax.get_axis_labels(MathTex("a").scale(.6), MathTex("f'(a)").scale(.65))
        self.play(Create(ax), FadeIn(labels), run_time=2.3)
        point = always_redraw(lambda: Dot(ax.c2p(self.a.get_value(), 2*self.a.get_value()),
                                          color=C_EPS, radius=.075))
        first = -1.35
        projection = self.axis_guide(ax, lambda: (self.a.get_value(), 2*self.a.get_value()), C_EPS)
        self.add(point, projection)
        for x in (-1, 0, .5, 1.35):
            trace = Line(ax.c2p(first, 2*first), ax.c2p(x,2*x), color=C_EPS, stroke_width=4)
            self.play(self.a.animate.set_value(x), Create(trace), run_time=3.4, rate_func=linear)
            self.add(Dot(ax.c2p(x,2*x), color=C_EPS, radius=.045))
            self.wait(1.4, frozen_frame=True)
            first = x
        equation = MathTex(r"f'(a)=2a", font_size=42, color=C_EPS).move_to([3.55,-2.9,0])
        self.play(Write(equation), run_time=2.2)
        self.wait(3.8, frozen_frame=True)

    def area_ratio(self):
        title = self.note("取原边长为二，比较两次边长增量对应的面积差商")
        self.play(Write(title), self.h.animate.set_value(2.65*.25), run_time=3)
        eq1 = MathTex(r"h=0.5,\quad \frac{2.5^2-2^2}{0.5}=4.5",
                      font_size=40).move_to([3.52,.95,0])
        eq2 = MathTex(r"h=0.1,\quad \frac{2.1^2-2^2}{0.1}=4.1",
                      font_size=40).move_to([3.52,-.25,0])
        self.play(Write(eq1), run_time=3)
        self.wait(3.4, frozen_frame=True)
        self.play(self.h.animate.set_value(2.65*.05), run_time=3.4)
        self.play(Write(eq2), run_time=2.8)
        self.wait(3.4, frozen_frame=True)
        result = MathTex(r"f'(2)=2+2=4", color=C_EPS).move_to([3.52,-1.72,0])
        self.play(Write(result), run_time=2.6)
        self.wait(3.6, frozen_frame=True)

    def compare_increments(self, caption, formula):
        self.play(FadeOut(caption), FadeOut(formula), run_time=.7)
        note = self.note("在这条抛物线上，实际增量比微分多出的恰好是步长的平方")
        actual = MathTex(r"\Delta y=(1+h)^2-1=2h+h^2", font_size=39, color=C_TERM)
        actual.move_to([3.5,1.3,0])
        linear = MathTex(r"dy=2h", font_size=39, color=C_EPS).move_to([3.5,.4,0])
        error = MathTex(r"\Delta y-dy=h^2", font_size=39, color=C_FAIL).move_to([3.5,-.53,0])
        self.play(Write(note), Write(actual), run_time=3)
        self.wait(2, frozen_frame=True)
        self.play(Write(linear), run_time=1.8)
        self.play(Write(error), run_time=2.4)
        self.wait(3.8, frozen_frame=True)
        self.play(FadeOut(VGroup(note, actual, linear, error)), run_time=.85)

    def position_and_speed(self):
        self.play(FadeOut(self.error_bar), FadeOut(self.error_label), run_time=.7)
        title = self.note("设位置等于时间的平方，求第一秒末的瞬时速度")
        unit = MathTex(r"s(t)=t^2,\quad t=1", font_size=42).move_to([3.5,1.5,0])
        axis_labels = self.plot_objects[1]
        t_label = MathTex("t").scale(.65).move_to(axis_labels[0])
        s_label = MathTex("s").scale(.65).move_to(axis_labels[1])
        motion_label = self.curve_label("s(t)=t^2")
        self.play(Write(title), Write(unit), Transform(self.curve_name, motion_label),
                  Transform(axis_labels[0], t_label),
                  Transform(axis_labels[1], s_label), self.h.animate.set_value(.8), run_time=3)
        rail = NumberLine(x_range=[0,4,1], length=5, include_numbers=True, font_size=23)
        rail.move_to([3.45,-1.65,0])
        label = words("位置（米）", 24).next_to(rail,DOWN,buff=.2)
        left = Dot(rail.n2p(1),color=C_EPS)
        right = always_redraw(lambda: Dot(rail.n2p((1+self.h.get_value())**2),radius=.065,color=C_N))
        self.play(Create(rail), Write(label), FadeIn(left), FadeIn(right), run_time=2.6)
        previous = None
        for step, expr in ((.5, r"\bar v=\frac{2.25-1}{0.5}=2.5"),
                           (.1, r"\bar v=\frac{1.21-1}{0.1}=2.1"),
                           (.01,r"\bar v=\frac{1.0201-1}{0.01}=2.01")):
            self.play(self.h.animate.set_value(step),run_time=3)
            current = MathTex(expr,font_size=42).move_to([3.5,.18,0])
            self.play(Write(current) if previous is None else ReplacementTransform(previous,current),run_time=1.8)
            self.wait(2.3, frozen_frame=True)
            previous = current
        result = MathTex(r"v(1)=s'(1)=2\,\mathrm{m/s}",color=C_EPS,font_size=43).move_to(previous)
        self.play(ReplacementTransform(previous,result),run_time=2.2)
        self.wait(4, frozen_frame=True)

    def graph(self, chapter):
        ax = self.axes = make_axes([-2, 2.35, 1], [-.45, 4.7, 1],
                                   x_length=6.45, y_length=4.6,
                                   center=np.array([-2.92, -.28, 0.]))
        self.f = abs if chapter == 6 else lambda x: x*x
        if chapter == 6:
            self.a.set_value(0)
        self.curve = func_curve(ax, self.f, [-2, 2.12, .02])
        labels = ax.get_axis_labels(MathTex("x").scale(.65), MathTex("y").scale(.65))
        labels.add(xticks(ax, [-1, 0, 1, 2], size=.34, skip_zero=False))
        for y in [1, 2, 3, 4]:
            labels.add(words(str(y), 16).next_to(ax.c2p(0, y), LEFT, buff=.12))
        self.play(Create(ax), FadeIn(labels), run_time=1.6)
        self.play(Create(self.curve), run_time=1.8)
        self.anchor = always_redraw(lambda: Dot(ax.c2p(self.a.get_value(), self.f(self.a.get_value())),
                                                 radius=.075, color=C_EPS).set_z_index(4))
        self.add(self.anchor)
        self.plot_objects = ax, labels, self.curve

    def curve_label(self, equation):
        label = MathTex(equation, font_size=32, color=C_TERM)
        if self.f is abs:
            return label.next_to(self.axes.c2p(-1.85,1.85), UR, buff=.18)
        return label.move_to(self.axes.c2p(-1.6,4.0) + .82*UP)

    def axis_guide(self, ax, coords, color):
        # 细投影线与点共用坐标。过原点时避免创建零长度虚线。
        def project():
            x, y = coords()
            point = ax.c2p(x, y)
            ends = (ax.c2p(x, 0), ax.c2p(0, y))
            return VGroup(*[
                DashedLine(point, end, dash_length=.095, color=color,
                           stroke_width=1.8, stroke_opacity=.68)
                for end in ends if np.linalg.norm(point - end) > .04
            ])
        return always_redraw(project)

    def annotate_graph(self, chapter):
        ax = self.axes
        self.chapter = chapter
        self.curve_name = self.curve_label(r"f(x)=|x|" if chapter == 6 else "f(x)=x^2")
        self.p_tag = MathTex("O" if chapter == 6 else "P", font_size=34, color=C_EPS)
        def follow_anchor(tag):
            a = self.a.get_value()
            direction = DL if chapter == 6 else UL
            if chapter == 4:
                # 将点名放在曲线法线一侧，经过顶点时平滑地换边。
                offset = np.array([-1.2*a, 1, 0])
                tag.move_to(ax.c2p(a, a*a) + .44 * offset / np.linalg.norm(offset))
                return
            tag.next_to(ax.c2p(a, self.f(a)), direction, buff=.13)
        self.p_tag.add_updater(follow_anchor, call_updater=True)
        self.p_tag.set_stroke(BLACK, width=4, background=True)
        self.add(self.curve_name, self.p_tag.set_z_index(4))

        if chapter in (0, 1, 3, 4):
            self.add(self.axis_guide(ax, lambda: (self.a.get_value(), self.f(self.a.get_value())), C_EPS))
        if chapter == 6:
            self.plot_objects[1][2][1].set_opacity(0)
        if chapter == 3:
            # 用一般坐标替代相应数值，避免同一个刻度上叠字。
            self.plot_objects[1][2:].set_opacity(0)
            self.add(MathTex("a", color=C_EPS, font_size=31).next_to(ax.c2p(1,0), DOWN, buff=.16),
                     MathTex("f(a)", color=C_EPS, font_size=31).next_to(ax.c2p(0,1), LEFT, buff=.16))
        if chapter == 4:
            self.plot_objects[1][2:].set_opacity(1)
            self.plot_objects[1][2].set_opacity(0)
            marker = MathTex("a", color=C_EPS, font_size=32)
            marker.add_updater(lambda m: m.next_to(ax.c2p(self.a.get_value(),0), DOWN, buff=.48))
            self.add(marker)

    def label_secant(self):
        ax = self.axes
        def coords():
            x = self.a.get_value() + self.h.get_value()
            return x, self.f(x)
        self.q_tag = MathTex("Q", color=C_N, font_size=34).set_z_index(4)
        def follow_point(tag):
            x, y = coords()
            direction = RIGHT if self.h.get_value() > 0 else LEFT
            tag.next_to(ax.c2p(x,y), direction, buff=.20)
            if self.h.get_value() < 0 and self.chapter == 2:
                tag.shift(DOWN * .06)
        self.q_tag.add_updater(follow_point, call_updater=True)
        self.add(self.q_tag)
        if self.chapter in (1, 3):
            self.add(self.axis_guide(ax, coords, C_N))
        if self.chapter == 3:
            for expr, direction in [("a+h", DOWN), ("f(a+h)", LEFT)]:
                label = MathTex(expr, font_size=30, color=C_N)
                def follow_tick(mob, side=direction):
                    x, y = coords()
                    tick = ax.c2p(x,0) if side is DOWN else ax.c2p(0,y)
                    gap = np.linalg.norm(tick - (ax.c2p(1,0) if side is DOWN else ax.c2p(0,1)))
                    mob.next_to(tick, side, buff=.16)
                    mob.set_opacity(np.clip((gap - .58) / .23, 0, 1))
                label.add_updater(follow_tick, call_updater=True)
                self.add(label)
        if self.chapter in (0, 1, 3):
            dx = MathTex(r"\Delta x" if self.chapter == 0 else "h", font_size=29, color=C_N)
            dy = MathTex(r"\Delta y", font_size=29, color=C_TERM)
            def follow_edges(group):
                x, y = coords()
                group[0].next_to(ax.c2p((x+1)/2,1), DOWN, buff=.10)
                group[1].next_to(ax.c2p(x,(y+1)/2), RIGHT, buff=.11)
                group.set_opacity(np.clip((x-1-.32) / .16, 0, 1))
            self.add(VGroup(dx, dy).add_updater(follow_edges, call_updater=True))

    def frame_graph(self, chapter, beat):
        # 只移动左侧坐标窗口。坐标点由变换后的轴重新定位，
        # 字幕、公式、点名与线宽始终采用屏幕尺寸。
        shots = {
            2: (0, 4, (1,1), 2.85, [-3.1,-.35,0]),
            6: (1, 3, (0,0), 1.85, [-3.12,-1.05,0]),
            7: (0, 4, (1,1), 3.8, [-3.95,-1.05,0]),
        }
        if chapter not in shots:
            return []
        enter, leave, focus, scale, target = shots[chapter]
        if beat == enter:
            self.masks = VGroup(
                Rectangle(width=15, height=1.35).move_to([0,3.56,0]),
                Rectangle(width=15, height=1).move_to([0,-3.95,0]),
                Rectangle(width=7.7, height=8).move_to([4.25,0,0]),
                Rectangle(width=1, height=8).move_to([-7.27,0,0]),
            ).set_fill(BLACK, 1).set_stroke(width=0).set_z_index(6)
            self.add(self.masks)
            pivot = self.axes.c2p(*focus)
            for mob in (self.axes, self.curve):
                mob.save_state()
            # 刻度使用与坐标轴相同的仿射变换，淡出途中也对准刻度线。
            self.zoom_labels = (self.plot_objects[1], self.curve_name)
            self.zoom_centers = [target + (label.get_center() - pivot) * scale
                                 for label in self.zoom_labels]
            return [mob.animate.scale(scale, about_point=pivot).shift(target-pivot)
                    for mob in (self.axes, self.curve)] + [
                FadeOut(label, target_position=center, scale=scale)
                for label, center in zip(self.zoom_labels, self.zoom_centers)]
        if beat == leave:
            return [Restore(self.axes), Restore(self.curve)] + [
                FadeIn(label, target_position=center, scale=scale)
                for label, center in zip(self.zoom_labels, self.zoom_centers)]
        return []

    def slope_line(self, a, k, color):
        # 将延长线裁在当前坐标窗口内。
        lo,hi=-2,2.13
        if abs(k)>1e-8:
            ycuts=sorted([a+(y-self.f(a))/k for y in (-.4,4.58)])
            lo,hi=max(lo,ycuts[0]),min(hi,ycuts[1])
        return Line(self.axes.c2p(lo,self.f(a)+k*(lo-a)),self.axes.c2p(hi,self.f(a)+k*(hi-a)),
                    color=color,stroke_width=3.5)

    def secant(self):
        a,h=self.a.get_value(),self.h.get_value()
        f,ax=self.f,self.axes
        k=(f(a+h)-f(a))/h if abs(h)>1e-8 else 2*a
        p=ax.c2p(a,f(a)); q=ax.c2p(a+h,f(a+h)); elbow=ax.c2p(a+h,f(a))
        group=VGroup(self.slope_line(a,k,C_N))
        if abs(h)>.001:
            group.add(Line(p,elbow,color=C_DIM,stroke_width=3))
            if np.linalg.norm(q-elbow)>.001:
                group.add(Line(elbow,q,color=C_TERM,stroke_width=3))
        if self.chapter == 7:
            prediction = ax.c2p(a+h, f(a)+2*a*h)
            group.add(Line(prediction, q, color=C_FAIL, stroke_width=5))
        group.add(Dot(q,radius=.06,color=C_N))
        return group

    def show_secant(self):
        self.chord=always_redraw(self.secant)
        self.add(self.chord)
        self.label_secant()

    def tangent(self):
        return self.slope_line(self.a.get_value(),2*self.a.get_value(),C_EPS)

    def area(self,stage):
        h=self.h.get_value(); a=2.65; start=self.area_origin
        def block(w,height,x,y,color):
            return Rectangle(width=w,height=height,color=color,stroke_width=2,
                             fill_color=color,fill_opacity=.26).move_to(start+[x+w/2,y+height/2,0])
        parts=VGroup(block(a,a,0,0,C_DIM),words("a",24).move_to(start+[a/2,-.21,0]))
        if stage >= 1:
            parts.add(block(h,a,a,0,C_N))
            parts.add(self.step_label.copy().move_to(start+[a+h/2,-.23,0]))
        if stage>=2: parts.add(block(a,h,0,a,C_TERM),block(h,h,a,a,C_EPS))
        return parts

    def illustrate(self,ch,i):
        if ch==0:
            if i==1:
                self.fan=VGroup(*[self.slope_line(1,k,C_DIM) for k in [-.5,1,2.7]])
                return [Create(self.fan)]
            if i==2:
                self.show_secant()
                return [FadeOut(self.fan)]
            if i in (3,4):return [self.h.animate.set_value(.55 if i==3 else .12)]
        if ch in (1,2,3,7):
            if ch == 3 and i == 0:
                return []
            if i == (1 if ch == 3 else 0):
                self.h.set_value({1:.12,2:.25,3:.6,7:.55}[ch])
                self.show_secant()
                if ch==7:self.add(always_redraw(self.tangent))
            steps={1:[1,1,.5,.82,.25],2:[.1,.02,-.5,-.02,-.004],
                   3:[.6,.9,.52,.055,.013],7:[.3,.2,.1,.045,.018]}
            if ch==2 and i==2:self.h.set_value(-.72)
            if ch==2 and i==4:
                self.remove(self.q_tag, self.chord)
                self.add(always_redraw(self.tangent))
                return []
            if ch == 7 and i == 1:
                # 对平方函数，纵向误差恰为 h²。条宽固定按同一倍率绘制。
                def error_length():
                    width = 40 * self.h.get_value()**2
                    return Rectangle(width=width, height=.13, color=C_FAIL,
                                     fill_opacity=.8).move_to([1.7 + width/2, -1.28, 0])
                self.error_bar = always_redraw(error_length).set_z_index(9)
                self.error_label = words("误差（放大）",17,C_DIM).move_to([2.35,-1.58,0])
                self.add(self.error_bar, self.error_label.set_z_index(9))
            return [self.h.animate.set_value(steps[ch][i])]
        if ch==4:
            if i==0:self.add(always_redraw(self.tangent))
            return [self.a.animate.set_value([.5,0,-1,.75,1.3][i])]
        if ch==5:
            if i<3:
                if i:self.remove(self.blocks)
                self.blocks=self.area(i)
                return [FadeIn(self.blocks)]
            if i==3:
                self.remove(self.blocks);self.blocks=always_redraw(lambda:self.area(2));self.add(self.blocks)
                return [self.h.animate.set_value(.46)]
            return [self.h.animate.set_value(.075)]
        if ch==6:
            if i==1:self.h.set_value(1.6);self.show_secant();return [self.h.animate.set_value(.18)]
            if i==2:self.h.set_value(-1.1);return [self.h.animate.set_value(-.18)]
            if i==3:
                self.remove(self.chord, self.q_tag)
                self.sides = always_redraw(lambda: VGroup(
                    self.slope_line(0,1,C_N), self.slope_line(0,-1,C_FAIL)))
                self.add(self.sides)
                return []
            if i==4:
                self.f = lambda x: x*x
                parabola = func_curve(self.axes, self.f, [-2, 2.12, .02])
                return [Transform(self.curve, parabola), FadeOut(self.sides), Create(self.tangent()),
                        Transform(self.curve_name, self.curve_label("f(x)=x^2"))]
        return []

