from manim import *
import numpy as np

class MaxwellParadox3D(ThreeDScene):
    def construct(self):
        # -----------------------------
        # Fixed title / equations
        # -----------------------------
        title = Text("Maxwell's Paradox", font_size=40)
        subtitle = Text(
            "Same boundary C, different surfaces S1 and S2",
            font_size=24
        )
        title.to_edge(UP)
        subtitle.next_to(title, DOWN, buff=0.15)

        eq_old = MathTex(
            r"\oint_C \vec{B}\cdot d\vec{\ell} = \mu_0 I_{\rm enc}"
        ).scale(0.75)

        eq_new = MathTex(
            r"\oint_C \vec{B}\cdot d\vec{\ell} = \mu_0\left(I_c + I_d\right)"
        ).scale(0.75)

        eq_old.next_to(subtitle, DOWN, buff=0.25)
        eq_new.move_to(eq_old)

        self.add_fixed_in_frame_mobjects(title, subtitle, eq_old)
        self.play(Write(title), FadeIn(subtitle), Write(eq_old))
        self.wait(0.5)

        # -----------------------------
        # 3D camera
        # -----------------------------
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)

        # -----------------------------
        # Capacitor plates and wires
        # x-axis is left-right
        # -----------------------------
        left_plate = Line(
            np.array([-1.6, -1.4, 0]),
            np.array([-1.6,  1.4, 0]),
            color=GRAY_B,
            stroke_width=10
        )
        right_plate = Line(
            np.array([1.6, -1.4, 0]),
            np.array([1.6,  1.4, 0]),
            color=GRAY_B,
            stroke_width=10
        )

        wire_left = Line(
            np.array([-4.0, 0, 0]),
            np.array([-1.6, 0, 0]),
            color=WHITE,
            stroke_width=4
        )
        wire_right = Line(
            np.array([1.6, 0, 0]),
            np.array([4.0, 0, 0]),
            color=WHITE,
            stroke_width=4
        )

        capacitor = VGroup(left_plate, right_plate, wire_left, wire_right)

        # current arrow on wire
        current_arrow = Arrow(
            start=np.array([-3.2, 0.35, 0]),
            end=np.array([-2.2, 0.35, 0]),
            buff=0,
            color=GREEN
        )
        current_label = Tex(r"$I_c$", color=GREEN).scale(0.8)
        current_label.next_to(current_arrow, UP, buff=0.1)

        # electric field arrows between plates
        e_arrows = VGroup()
        for y in [-0.9, -0.3, 0.3, 0.9]:
            arr = Arrow(
                start=np.array([-1.2, y, 0]),
                end=np.array([1.2, y, 0]),
                buff=0,
                color=YELLOW
            ).scale(0.5)
            e_arrows.add(arr)

        e_label = Tex(r"changing $E$", color=YELLOW).scale(0.8)
        e_label.move_to(np.array([0, 1.8, 0]))

        self.play(Create(capacitor))
        self.play(
            GrowArrow(current_arrow),
            FadeIn(current_label),
            LaggedStart(*[GrowArrow(a) for a in e_arrows], lag_ratio=0.15),
            FadeIn(e_label)
        )
        self.wait(0.5)

        # -----------------------------
        # Amperian loop C (same boundary)
        # Use a circle in the yz-plane at x = 0
        # -----------------------------
        loop = ParametricFunction(
            lambda t: np.array([0, 1.15 * np.cos(t), 1.15 * np.sin(t)]),
            t_range=[0, TAU],
            color=RED
        )

        loop_label = Tex(r"$C$", color=RED).scale(0.8)
        loop_label.move_to(np.array([0, 1.4, 0.9]))

        self.play(Create(loop), FadeIn(loop_label))
        self.wait(0.5)

        # -----------------------------
        # Surface S1: flat disk at x = 0
        # This "cuts the wire"
        # -----------------------------
        surface1 = Surface(
            lambda r, theta: np.array([
                0,
                1.15 * r * np.cos(theta),
                1.15 * r * np.sin(theta)
            ]),
            u_range=[0, 1],
            v_range=[0, TAU],
            resolution=(16, 32),
            checkerboard_colors=[BLUE_E, BLUE_E],
            fill_opacity=0.45,
            stroke_color=BLUE_B,
            stroke_opacity=0.5
        )

        s1_text = VGroup(
            Tex(r"Surface $S_1$", color=BLUE).scale(0.85),
            Tex(r"cuts the wire", color=WHITE).scale(0.65),
            Tex(r"$I_{\rm enc}=I_c$", color=GREEN).scale(0.75)
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        s1_text.to_corner(UL).shift(DOWN * 1.4 + RIGHT * 0.2)

        self.add_fixed_in_frame_mobjects(s1_text)
        self.play(FadeIn(surface1), FadeIn(s1_text))
        self.wait(1.0)

        # -----------------------------
        # Surface S2: bulged surface
        # Same boundary C, but bows into capacitor gap
        # -----------------------------
        surface2 = Surface(
            lambda r, theta: np.array([
                1.2 * (1 - r**2),    # bulges toward the capacitor gap
                1.15 * r * np.cos(theta),
                1.15 * r * np.sin(theta)
            ]),
            u_range=[0, 1],
            v_range=[0, TAU],
            resolution=(16, 32),
            checkerboard_colors=[PURPLE_E, PURPLE_E],
            fill_opacity=0.45,
            stroke_color=PURPLE_B,
            stroke_opacity=0.5
        )

        s2_text = VGroup(
            Tex(r"Surface $S_2$", color=PURPLE).scale(0.85),
            Tex(r"passes through the gap", color=WHITE).scale(0.65),
            Tex(r"no conduction current", color=WHITE).scale(0.7),
            Tex(r"but changing $E \Rightarrow I_d$", color=YELLOW).scale(0.7)
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        s2_text.to_corner(UL).shift(DOWN * 1.4 + RIGHT * 0.2)
        self.add_fixed_in_frame_mobjects(s2_text)
        self.play(
            ReplacementTransform(surface1, surface2),
            FadeOut(s1_text),
            FadeIn(s2_text)
        )
        self.wait(1.0)

        # -----------------------------
        # Show contradiction without Maxwell correction
        # -----------------------------
        contradiction = VGroup(
            Tex(r"For $S_1$: $\oint_C \vec B\cdot d\vec \ell = \mu_0 I_c$", color=GREEN).scale(0.72),
            Tex(r"For $S_2$: $\oint_C \vec B\cdot d\vec \ell = 0$", color=RED).scale(0.72),
            Text("Contradiction!", font_size=28, color=RED)
        ).arrange(DOWN, center=False, aligned_edge=LEFT, buff=0.12)
        contradiction.to_corner(DR).shift(UP * 0.7 + LEFT * 0.3)

        self.add_fixed_in_frame_mobjects(contradiction)
        self.play(FadeIn(contradiction))
        self.wait(1.2)

        # -----------------------------
        # Maxwell correction
        # -----------------------------
        resolved = VGroup(
            Tex(r"For $S_1$: $\oint_C \vec B\cdot d\vec \ell = \mu_0 I_c$", color=GREEN).scale(0.72),
            Tex(r"For $S_2$: $\oint_C \vec B\cdot d\vec \ell = \mu_0 I_d$", color=YELLOW).scale(0.72),
            Tex(r"In a charging capacitor, $I_c = I_d$", color=BLUE).scale(0.72),
            Text("Resolved.", font_size=28, color=GREEN)
        ).arrange(DOWN, center=False, aligned_edge=LEFT, buff=0.12)
        resolved.to_corner(DR).shift(UP * 0.7 + LEFT * 0.3)

        self.play(
            Transform(eq_old, eq_new),
            FadeOut(contradiction),
            FadeIn(resolved)
        )
        self.wait(2)