#!/usr/bin/env python3
"""build_manim.py — The Wealth Desk Ep. 04 (Upgraded v2)
Renders 6 animated Manim scenes (1280x720, 15 fps) directly from finance_data.json.
Bottom 16% kept clean & dark for burned-in uppercase subtitles.
"""
import json
from pathlib import Path
from manim import *

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
DATA = json.loads((ROOT / "finance_data.json").read_text())
HIST = DATA["history"]

BG = "#0B1220"
PANEL = "#111C2E"
EMERALD = "#34D399"
GOLD = "#FBBF24"
BLUE = "#60A5FA"
ORANGE = "#FB923C"
RED = "#F87171"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
GRID = "#1E293B"

config.background_color = BG
config.pixel_width = 1280
config.pixel_height = 720
config.frame_rate = 15
config.media_dir = str(ROOT / "assets" / "manim_media")

def make_kicker(text, color=GOLD, text_color="#0B1220"):
    txt = Text(text, font="Noto Sans", weight=BOLD, font_size=18, color=text_color)
    box = RoundedRectangle(corner_radius=0.12, width=txt.width + 0.45, height=0.44,
                           fill_color=color, fill_opacity=1, stroke_color="#05070A", stroke_width=2.5)
    return VGroup(box, txt).to_corner(UL, buff=0.45)

def fmt_money(v):
    return f"${int(round(v)):,}"


class ManimPhoneReveal(Scene):
    def construct(self):
        kicker = make_kicker("FRIDAY 7:40 PM  ·  FOUR QUIET ACCOUNTS", EMERALD)
        title = Text("Exact Verified Balance Sheet (Age 40)", font="Noto Sans", weight=BOLD, font_size=36, color=WHITE)
        title.next_to(kicker, DOWN, aligned_edge=LEFT, buff=0.22)
        self.play(FadeIn(kicker, shift=DOWN * 0.1), Write(title), run_time=0.9)

        accounts = [
            ("401(k) Retirement", DATA["final_balances"]["401k"], "Auto-escalated + 5% match", EMERALD),
            ("Roth IRA", DATA["final_balances"]["roth_ira"], "Maxed 2013-2026 · Tax-free", BLUE),
            ("HSA Vault", DATA["final_balances"]["hsa"], "Triple-tax advantaged", GOLD),
            ("Taxable Brokerage", DATA["final_balances"]["brokerage"], "No Car Payment Rule", ORANGE),
        ]
        rows = VGroup()
        for label, amt, sub, col in accounts:
            dot = Dot(radius=0.10, color=col)
            l_txt = Text(label, font="Noto Sans", weight=BOLD, font_size=24, color=WHITE)
            s_txt = Text(sub, font="Noto Sans", font_size=15, color=MUTED)
            l_grp = VGroup(l_txt, s_txt).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
            a_txt = Text(fmt_money(amt), font="Noto Sans", weight=BOLD, font_size=28, color=col)
            bg = RoundedRectangle(corner_radius=0.14, width=7.5, height=0.82,
                                  fill_color=PANEL, fill_opacity=0.95, stroke_color="#26354D", stroke_width=2)
            dot.move_to(bg.get_left() + RIGHT * 0.42)
            l_grp.next_to(dot, RIGHT, buff=0.28)
            a_txt.move_to(bg.get_right() + LEFT * (a_txt.width / 2 + 0.35))
            rows.add(VGroup(bg, dot, l_grp, a_txt))
        rows.arrange(DOWN, buff=0.18).move_to(LEFT * 2.55 + DOWN * 0.35)

        # Right total panel with live ticking counter
        t_box = RoundedRectangle(corner_radius=0.28, width=4.4, height=3.85,
                                 fill_color="#0E1B24", fill_opacity=1, stroke_color=EMERALD, stroke_width=4)
        t_box.move_to(RIGHT * 4.15 + DOWN * 0.35)
        t_lbl = Text("TOTAL NET WORTH", font="Noto Sans", weight=BOLD, font_size=19, color=MUTED)
        t_lbl.move_to(t_box.get_top() + DOWN * 0.72)
        t_age = Text("AGE 40  ·  2026  ·  57.9% GROWTH", font="Noto Sans", weight=BOLD, font_size=14, color=GOLD)
        t_age.move_to(t_box.get_bottom() + UP * 1.15)
        sub_stats = Text("You: $525,040  |  Match: $79,700", font="Noto Sans", font_size=15, color="#CBD5E1")
        sub_stats.move_to(t_box.get_bottom() + UP * 0.65)

        tracker = ValueTracker(0)
        total_num = always_redraw(lambda: Text(
            fmt_money(tracker.get_value()),
            font="Noto Sans", weight=BOLD, font_size=44, color=EMERALD
        ).move_to(t_box.get_center() + UP * 0.12))

        self.play(FadeIn(t_box), FadeIn(t_lbl), FadeIn(t_age), FadeIn(sub_stats), run_time=0.6)
        self.add(total_num)

        running = 0
        for row, (_, amt, _, _) in zip(rows, accounts):
            running += amt
            self.play(
                FadeIn(row, shift=RIGHT * 0.35),
                tracker.animate.set_value(running),
                run_time=1.05,
                rate_func=smooth,
            )
            self.wait(0.25)

        self.play(Indicate(t_box, color=EMERALD, scale_factor=1.02), run_time=0.8)
        self.wait(2.8)


class ManimFirst100K(Scene):
    def construct(self):
        kicker = make_kicker("2010-2015  ·  THE HARDEST MILESTONE", EMERALD)
        title = Text("The First $100K Takes Five Quiet Years", font="Noto Sans", weight=BOLD, font_size=36, color=WHITE)
        title.next_to(kicker, DOWN, aligned_edge=LEFT, buff=0.22)
        self.play(FadeIn(kicker), Write(title), run_time=0.8)

        early = [h for h in HIST if h["year"] <= 2015]
        base_y = -2.05
        max_h = 3.45
        max_v = 140000

        # $100K line
        y100 = base_y + (100000 / max_v) * max_h
        line100 = DashedLine(LEFT * 5.7 + UP * y100, RIGHT * 5.7 + UP * y100, color=GOLD, stroke_width=3, dash_length=0.18)
        lbl100 = Text("$100,000 INFLECTION LINE", font="Noto Sans", weight=BOLD, font_size=16, color=GOLD)
        lbl100.next_to(line100, UP, buff=0.12).align_to(line100, LEFT)
        self.play(Create(line100), FadeIn(lbl100), run_time=0.8)

        xs = np.linspace(-4.5, 4.5, len(early))
        for i, h in enumerate(early):
            bh = max(0.14, (h["net_worth"] / max_v) * max_h)
            col = EMERALD if h["net_worth"] >= 100000 else BLUE
            bar = RoundedRectangle(corner_radius=0.06, width=1.18, height=bh,
                                   fill_color=col, fill_opacity=0.95, stroke_color="#05070A", stroke_width=2.5)
            bar.move_to(RIGHT * xs[i] + UP * (base_y + bh / 2))
            yr = Text(str(h["year"]), font="Noto Sans", weight=BOLD, font_size=19, color="#CBD5E1")
            yr.move_to(RIGHT * xs[i] + UP * (base_y - 0.34))
            val = Text(fmt_money(h["net_worth"]), font="Noto Sans", weight=BOLD, font_size=17,
                       color="#0B1220" if h["year"] == 2014 else WHITE)
            if h["year"] == 2014:
                val.move_to(bar.get_top() + DOWN * 0.32)
            else:
                val.next_to(bar, UP, buff=0.12)
            self.play(GrowFromEdge(bar, DOWN), FadeIn(yr), FadeIn(val), run_time=0.72, rate_func=smooth)
            if h["year"] == 2015:
                self.play(Indicate(bar, color=EMERALD, scale_factor=1.05), run_time=0.7)
            self.wait(0.2)
        self.wait(3.0)


class ManimMistakeFee(Scene):
    def construct(self):
        kicker = make_kicker("THE 2014 MISTAKE  ·  5.75% LOAD + 1.15% ER", RED, WHITE)
        title = Text("What a Glossy Mutual Fund Actually Cost", font="Noto Sans", weight=BOLD, font_size=36, color=WHITE)
        title.next_to(kicker, DOWN, aligned_edge=LEFT, buff=0.22)
        self.play(FadeIn(kicker), Write(title), run_time=0.8)

        m = DATA["mistake_load_fund"]
        items = [
            ("DAY 1 GONE", m["upfront_load_fee"], "5.75% sales load", RED),
            ("SOLD IN 2017", m["locked_gap_2017"], "3-yr drag vs 0.03%", ORANGE),
            ("2026 COST", m["compounded_cost_2026"], "Compounded 9 yrs", GOLD),
            ("IF HELD 13 YRS", m["full_13y_gap_2026"], "On just $10,000", "#EF4444"),
        ]
        xs = [-4.2, -1.4, 1.4, 4.2]
        base_y = -1.75
        max_h = 3.0
        max_v = 8000
        for x, (hd, amt, sub, col) in zip(xs, items):
            bh = max(0.32, (amt / max_v) * max_h)
            bar = RoundedRectangle(corner_radius=0.1, width=1.85, height=bh,
                                   fill_color=col, fill_opacity=0.92, stroke_color="#05070A", stroke_width=2.5)
            bar.move_to(RIGHT * x + UP * (base_y + bh / 2))
            num = Text(f"-${int(round(amt)):,}", font="Noto Sans", weight=BOLD, font_size=28, color=col)
            num.next_to(bar, UP, buff=0.18)
            h_txt = Text(hd, font="Noto Sans", weight=BOLD, font_size=16, color=WHITE)
            h_txt.move_to(RIGHT * x + UP * (base_y - 0.34))
            s_txt = Text(sub, font="Noto Sans", font_size=14, color=MUTED)
            s_txt.next_to(h_txt, DOWN, buff=0.06)
            self.play(GrowFromEdge(bar, DOWN), FadeIn(num, shift=UP * 0.15), FadeIn(h_txt), FadeIn(s_txt), run_time=0.95)
            self.wait(0.35)
        self.wait(2.8)


class ManimMarch2020(Scene):
    def construct(self):
        kicker = make_kicker("MARCH 2020 CRISIS TEST  ·  33 DAYS", RED, WHITE)
        title = Text("Down -$136,501. Did Not Sell One Share.", font="Noto Sans", weight=BOLD, font_size=36, color=WHITE)
        title.next_to(kicker, DOWN, aligned_edge=LEFT, buff=0.22)
        self.play(FadeIn(kicker), Write(title), run_time=0.8)

        # Clean dramatic curve
        p0 = np.array([-4.6, 0.35, 0])
        p1 = np.array([-0.5, -1.35, 0])
        p2 = np.array([4.6, 1.15, 0])
        seg_down = Line(p0, p1, color=RED, stroke_width=8)
        seg_up = Line(p1, p2, color=EMERALD, stroke_width=8)

        d0 = Dot(p0, radius=0.14, color=WHITE, stroke_color="#05070A", stroke_width=3)
        l0 = Text("DEC 2019\n$401,473", font="Noto Sans", weight=BOLD, font_size=20, color=WHITE).next_to(d0, UP, buff=0.2)
        d1 = Dot(p1, radius=0.16, color=RED, stroke_color="#05070A", stroke_width=3)
        l1 = Text("MARCH 2020 (-34%)\n$264,972  (-$136,501)", font="Noto Sans", weight=BOLD, font_size=20, color=RED).next_to(d1, DOWN, buff=0.2)
        d2 = Dot(p2, radius=0.16, color=EMERALD, stroke_color="#05070A", stroke_width=3)
        l2 = Text("DEC 2020\n$508,045", font="Noto Sans", weight=BOLD, font_size=22, color=EMERALD).next_to(d2, UP, buff=0.2)

        tracker = ValueTracker(401473)
        counter = always_redraw(lambda: Text(
            fmt_money(tracker.get_value()),
            font="Noto Sans", weight=BOLD, font_size=38,
            color=RED if tracker.get_value() < 360000 else EMERALD
        ).to_corner(UR, buff=0.52))

        self.add(counter)
        self.play(FadeIn(d0), FadeIn(l0), run_time=0.5)
        self.play(Create(seg_down), tracker.animate.set_value(264972), run_time=1.8, rate_func=smooth)
        self.play(FadeIn(d1), FadeIn(l1), Flash(d1, color=RED, line_length=0.25), run_time=0.7)
        hold = Text("KEPT BUYING EVERY PAYDAY", font="Noto Sans", weight=BOLD, font_size=18, color=GOLD).move_to(RIGHT * 2.5 + DOWN * 1.15)
        self.play(FadeIn(hold), run_time=0.6)
        self.play(Create(seg_up), tracker.animate.set_value(508045), run_time=2.1, rate_func=smooth)
        self.play(FadeIn(d2), FadeIn(l2), Flash(d2, color=EMERALD, line_length=0.3), run_time=0.8)
        self.wait(2.4)


class ManimCompounding(Scene):
    def construct(self):
        kicker = make_kicker("2010-2026 VERIFIED LEDGER  ·  17 TAX YEARS", EMERALD)
        title = Text("Compounding Takes Over (2010-2026)", font="Noto Sans", weight=BOLD, font_size=34, color=WHITE)
        title.next_to(kicker, DOWN, aligned_edge=LEFT, buff=0.2)
        self.play(FadeIn(kicker), Write(title), run_time=0.8)

        ax = Axes(
            x_range=[2010, 2026, 2],
            y_range=[0, 1600000, 500000],
            x_length=10.6,
            y_length=3.65,
            axis_config={"color": "#475569", "stroke_width": 2},
            tips=False,
        ).move_to(DOWN * 0.55)

        y_labels = VGroup(
            Text("$500K", font="Noto Sans", font_size=14, color=MUTED).next_to(ax.c2p(2010, 500000), LEFT, buff=0.14),
            Text("$1.0M", font="Noto Sans", font_size=14, color=MUTED).next_to(ax.c2p(2010, 1000000), LEFT, buff=0.14),
            Text("$1.5M", font="Noto Sans", font_size=14, color=MUTED).next_to(ax.c2p(2010, 1500000), LEFT, buff=0.14),
        )
        x_labels = VGroup(*[
            Text(str(y), font="Noto Sans", font_size=15, color=MUTED).next_to(ax.c2p(y, 0), DOWN, buff=0.14)
            for y in [2010, 2014, 2018, 2020, 2022, 2024, 2026]
        ])
        self.play(Create(ax), FadeIn(y_labels), FadeIn(x_labels), run_time=0.7)

        pts = [ax.c2p(h["year"], h["net_worth"]) for h in HIST]
        path = VMobject(color=EMERALD, stroke_width=6)
        path.set_points_as_corners(pts)

        # Live counter top-right
        idx_t = ValueTracker(0)
        def current_nw():
            val = idx_t.get_value()
            i0 = min(int(val), len(HIST) - 2)
            frac = val - i0
            nw = HIST[i0]["net_worth"] * (1 - frac) + HIST[i0 + 1]["net_worth"] * frac
            yr = int(round(HIST[i0]["year"] * (1 - frac) + HIST[i0 + 1]["year"] * frac))
            return VGroup(
                Text(f"{yr}  ·  AGE {yr-1986}", font="Noto Sans", weight=BOLD, font_size=15, color=GOLD),
                Text(fmt_money(nw), font="Noto Sans", weight=BOLD, font_size=36, color=EMERALD),
            ).arrange(DOWN, aligned_edge=RIGHT, buff=0.04).to_corner(UR, buff=0.45)

        hud = always_redraw(current_nw)
        self.add(hud)
        self.play(Create(path), idx_t.animate.set_value(len(HIST) - 1), run_time=5.4, rate_func=linear)

        # Highlight key milestone dots
        for idx, tag, col, dvec in [
            (5, "$125K", GOLD, UP),
            (10, "$508K", EMERALD, UP),
            (12, "$608K", RED, UP),
            (14, "$1.05M", GOLD, UP),
            (16, "$1.44M", EMERALD, UL),
        ]:
            pt = pts[idx]
            dot = Dot(pt, radius=0.09, color=col, stroke_color="#05070A", stroke_width=2)
            lbl = Text(tag, font="Noto Sans", weight=BOLD, font_size=16, color=col).next_to(dot, dvec, buff=0.14)
            self.play(FadeIn(dot), FadeIn(lbl), run_time=0.25)

        footer = Text("57.9% Market Growth ($832,430)  ·  $525,040 You Put In  ·  $79,700 Free Match",
                      font="Noto Sans", weight=BOLD, font_size=16, color="#CBD5E1")
        footer.next_to(title, DOWN, aligned_edge=LEFT, buff=0.14)
        self.play(FadeIn(footer), run_time=0.5)
        self.wait(2.5)


class ManimBMWShowdown(Scene):
    def construct(self):
        kicker = make_kicker("DEREK'S LEASED BMW  ·  $1,180 / MONTH", RED, WHITE)
        title = Text("One Car Lease vs Investing That Exact Payment", font="Noto Sans", weight=BOLD, font_size=34, color=WHITE)
        title.next_to(kicker, DOWN, aligned_edge=LEFT, buff=0.2)
        self.play(FadeIn(kicker), Write(title), run_time=0.8)

        bars = [
            ("12y Cash\nSPENT", 169920, RED),
            ("12y @ 7%\nINVESTED", 266687, BLUE),
            ("12y @ 10%\nINVESTED", 328915, EMERALD),
            ("20y @ 8%\nINVESTED", 699678, EMERALD),
            ("30y @ 8%\nINVESTED", 1770348, GOLD),
        ]
        xs = np.linspace(-4.7, 4.7, len(bars))
        base_y = -1.75
        max_h = 3.25
        max_v = 1900000
        for x, (lbl, val, col) in zip(xs, bars):
            bh = max(0.32, (val / max_v) * max_h)
            bar = RoundedRectangle(corner_radius=0.08, width=1.45, height=bh,
                                   fill_color=col, fill_opacity=0.94, stroke_color="#05070A", stroke_width=2.5)
            bar.move_to(RIGHT * x + UP * (base_y + bh / 2))
            v_txt = Text(fmt_money(val), font="Noto Sans", weight=BOLD, font_size=19, color=col)
            v_txt.next_to(bar, UP, buff=0.14)
            l_txt = Text(lbl, font="Noto Sans", weight=BOLD, font_size=15, color="#CBD5E1")
            l_txt.move_to(RIGHT * x + UP * (base_y - 0.42))
            self.play(GrowFromEdge(bar, DOWN), FadeIn(v_txt), FadeIn(l_txt), run_time=0.82)
            if val > 1500000:
                self.play(Indicate(bar, color=GOLD, scale_factor=1.04), run_time=0.7)
            self.wait(0.25)
        self.wait(2.8)
