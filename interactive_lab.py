
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.widgets import (
    Slider, RadioButtons, CheckButtons, Button
)

from matplotlib.patches import (
    Ellipse, Rectangle, FancyArrowPatch, PathPatch
)

from matplotlib.path import Path


# =====================================================
# 1. Physical constants
# =====================================================

EPS0 = 8.8541878128e-12
MU0 = 4 * np.pi * 1e-7

# Fixed vacuum gap (m)
D = 1e-6

plt.style.use("dark_background")


# =====================================================
# 2. Main window and UI layout
# =====================================================

fig = plt.figure(figsize=(14, 8.5))

fig.canvas.manager.set_window_title(
    "Ampere-Maxwell Interactive Lab"
)

fig.suptitle(
    "Ampere-Maxwell Interactive Lab",
    fontsize=24,
    y=0.97
)

# Left: capacitor visualization

ax = fig.add_axes([
    0.05, 0.49, 0.53, 0.39
])

# Right: waveform plot

wave = fig.add_axes([
    0.65, 0.59, 0.30, 0.29
])

# Left: numerical results

info_ax = fig.add_axes([
    0.06, 0.345, 0.53, 0.135
])

info_ax.axis("off")

info = info_ax.text(
    0.0, 1.0, "",
    fontsize=11,
    va="top",
    ha="left",
    linespacing=1.5,
    transform=info_ax.transAxes
)

# Right: independent status panel

status_ax = fig.add_axes([
    0.65, 0.345, 0.30, 0.175
])

status_ax.axis("off")

status = status_ax.text(
    0.0, 1.0, "",
    fontsize=11,
    va="top",
    ha="left",
    linespacing=1.45,
    transform=status_ax.transAxes
)


# =====================================================
# 3. Interactive controls
# =====================================================

slider_color = "#65B8B0"

v_slider = Slider(
    fig.add_axes([0.17, 0.28, 0.35, 0.025]),
    "Voltage (V)",
    1, 20,
    valinit=5,
    valstep=0.1,
    valfmt="%.1f",
    color=slider_color
)

f_slider = Slider(
    fig.add_axes([0.17, 0.23, 0.35, 0.025]),
    "Frequency (Hz)",
    10, 1000,
    valinit=100,
    valstep=10,
    valfmt="%d",
    color=slider_color
)

c_slider = Slider(
    fig.add_axes([0.17, 0.18, 0.35, 0.025]),
    "C (uF)",
    1, 100,
    valinit=10,
    valstep=1,
    valfmt="%d",
    color=slider_color
)

p_slider = Slider(
    fig.add_axes([0.17, 0.13, 0.35, 0.025]),
    "Phase (deg)",
    0, 360,
    valinit=30,
    valfmt="%.0f",
    color=slider_color
)

surface_ax = fig.add_axes([
    0.65, 0.19, 0.14, 0.12
])

surface_ax.set_facecolor("#161B22")

surface = RadioButtons(
    surface_ax,
    ["S1: Wire", "S2: Gap"],
    activecolor="deepskyblue"
)

correction_ax = fig.add_axes([
    0.80, 0.19, 0.16, 0.12
])

correction_ax.set_facecolor("#161B22")

correction = CheckButtons(
    correction_ax,
    ["Maxwell\ncorrection"],
    [True],
    check_props={
        "facecolor": "limegreen",
        "edgecolor": "limegreen"
    },
    frame_props={
        "edgecolor": "white"
    }
)

play_button = Button(
    fig.add_axes([0.65, 0.105, 0.14, 0.055]),
    "Play / Pause",
    color="#30363D",
    hovercolor="#505963"
)

reset_button = Button(
    fig.add_axes([0.81, 0.105, 0.15, 0.055]),
    "Reset",
    color="#30363D",
    hovercolor="#505963"
)

play_button.label.set_color("white")
reset_button.label.set_color("white")

playing = False


# =====================================================
# 4. Physics model
# =====================================================

def model(phase):

    v0 = v_slider.val
    f = f_slider.val
    c = c_slider.val * 1e-6

    # Capacitor voltage

    voltage = v0 * np.sin(phase)

    # Conduction and displacement current

    current = (
        2 * np.pi * f * c * v0 * np.cos(phase)
    )

    # Electric field

    e_field = voltage / D

    # Effective plate area and radius

    area = c * D / EPS0

    a = np.sqrt(area / np.pi)

    # Observation point inside the capacitor

    r = a / 2

    # Azimuthal magnetic field

    b_field = (
        MU0 * current * r / (2 * np.pi * a**2)
    )

    return voltage, current, e_field, b_field, a


# =====================================================
# 5. Arrow drawing function
# =====================================================

def arrow(x1, y1, x2, y2, color, alpha=1):

    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=13,
            color=color,
            lw=2,
            alpha=alpha
        )
    )


# =====================================================
# 6. Update the simulation
# =====================================================

def update(_=None):

    phase = np.deg2rad(p_slider.val)

    voltage, current, e, b, a = model(phase)

    on = correction.get_status()[0]

    s1 = surface.value_selected.startswith("S1")

    gamma1 = MU0 * current

    gamma2 = gamma1 if on else 0.0

    selected = gamma1 if s1 else gamma2

    ax.clear()

    ax.set(
        xlim=(0, 10),
        ylim=(-2.3, 2.5),
        aspect="equal"
    )

    ax.axis("off")


    # =================================================
    # Surface S1 or S2
    # =================================================

    if s1:

        ax.add_patch(
            Ellipse(
                (2, 0),
                0.65,
                3.5,
                facecolor="royalblue",
                alpha=0.35,
                edgecolor="dodgerblue"
            )
        )

    else:

        vertices = [
            (2, 1.75),
            (5.5, 1.75),
            (5.5, -1.75),
            (2, -1.75),
            (2, 1.75)
        ]

        codes = [
            Path.MOVETO,
            Path.LINETO,
            Path.LINETO,
            Path.LINETO,
            Path.CLOSEPOLY
        ]

        ax.add_patch(
            PathPatch(
                Path(vertices, codes),
                facecolor="purple",
                edgecolor="violet",
                alpha=0.22
            )
        )

        ax.add_patch(
            Ellipse(
                (5.5, 0),
                0.65,
                3.5,
                facecolor="purple",
                edgecolor="violet",
                alpha=0.35
            )
        )


    # =================================================
    # Capacitor plates and wires
    # =================================================

    ax.plot(
        [0.3, 4],
        [0, 0],
        color="white",
        lw=3
    )

    ax.plot(
        [7, 9.7],
        [0, 0],
        color="white",
        lw=3
    )

    for x in [4, 7]:

        ax.add_patch(
            Rectangle(
                (x - 0.08, -1.2),
                0.16,
                2.4,
                color="silver"
            )
        )


    # =================================================
    # Fixed Amperian loop
    # =================================================

    ax.add_patch(
        Ellipse(
            (2, 0),
            0.65,
            3.5,
            fill=False,
            edgecolor="red",
            lw=2.5
        )
    )

    ax.text(
        2, 2.0,
        "Fixed loop C",
        ha="center",
        color="salmon"
    )

    ax.text(
        5.5, 2.0,
        "Parallel-plate capacitor",
        ha="center",
        fontsize=11
    )

    ax.text(
        2, -2.05,
        "S1: wire" if s1 else "S2: cup into gap",
        ha="center",
        fontsize=10,
        color="deepskyblue" if s1 else "violet"
    )


    # =================================================
    # Electric field
    # =================================================

    strength = abs(np.sin(phase))

    rate = abs(np.cos(phase))

    if strength > 1e-5:

        for y in [-0.85, -0.42, 0, 0.42, 0.85]:

            ends = (
                (4.25, 6.75)
                if voltage > 0
                else (6.75, 4.25)
            )

            arrow(
                ends[0], y,
                ends[1], y,
                "gold",
                strength
            )


        # Positive and negative charges

        for y in [-0.9, -0.45, 0, 0.45, 0.9]:

            ax.text(
                3.72, y,
                "+" if voltage > 0 else "-",
                color="gold",
                ha="center",
                va="center",
                alpha=strength
            )

            ax.text(
                7.28, y,
                "-" if voltage > 0 else "+",
                color="gold",
                ha="center",
                va="center",
                alpha=strength
            )


    # =================================================
    # Conduction and displacement currents
    # =================================================

    if rate > 1e-5:

        ends = (
            (0.4, 1.6)
            if current > 0
            else (1.6, 0.4)
        )

        arrow(
            ends[0], 0.4,
            ends[1], 0.4,
            "limegreen",
            rate
        )

        ends = (
            (4.5, 6.5)
            if current > 0
            else (6.5, 4.5)
        )

        arrow(
            ends[0], -1.45,
            ends[1], -1.45,
            "deepskyblue",
            rate
        )


        # =============================================
        # Magnetic field ring
        # =============================================

        theta = np.linspace(
            0, 2 * np.pi, 160
        )

        xx = 6.1 + 0.38 * np.cos(theta)
        yy = 0.96 * np.sin(theta)

        ax.plot(
            xx,
            yy,
            color="orange",
            alpha=0.8 * rate,
            lw=1.7
        )

        t0 = np.pi / 2

        t1 = t0 + (
            0.42 if current > 0 else -0.42
        )

        arrow(
            6.1 + 0.38 * np.cos(t0),
            0.96 * np.sin(t0),
            6.1 + 0.38 * np.cos(t1),
            0.96 * np.sin(t1),
            "orange",
            rate
        )


    # =================================================
    # Labels
    # =================================================

    ax.text(
        0.45, 0.7,
        "Ic",
        color="limegreen"
    )

    ax.text(
        5.5, -1.8,
        "Id (actual)",
        color="deepskyblue",
        ha="center"
    )

    ax.text(
        6.65, 1.05,
        "B",
        color="orange"
    )

    ax.text(
        5.5, 1.35,
        "E",
        color="gold",
        ha="center"
    )


    # =================================================
    # AC waveforms
    # =================================================

    theta = np.linspace(
        0, 2 * np.pi, 400
    )

    ms = (
        theta /
        (2 * np.pi * f_slider.val)
        * 1000
    )

    wave.clear()

    wave.plot(
        ms,
        np.sin(theta),
        color="gold",
        linewidth=2,
        label="E / E_peak"
    )

    wave.plot(
        ms,
        np.cos(theta),
        color="limegreen",
        linewidth=3,
        label="Ic / I_peak"
    )

    wave.plot(
        ms,
        np.cos(theta),
        "--",
        color="deepskyblue",
        linewidth=1.8,
        label="Id / I_peak"
    )

    wave.axvline(
        p_slider.val / 360
        * 1000 / f_slider.val,
        color="white",
        ls=":",
        linewidth=1.5
    )

    wave.set(
        xlabel="Time (ms)",
        ylabel="Normalized amplitude",
        ylim=(-1.15, 1.15),
        title="One AC cycle"
    )

    wave.xaxis.label.set_size(10)
    wave.yaxis.label.set_size(10)

    wave.tick_params(
        axis="both",
        labelsize=9
    )

    wave.grid(alpha=0.2)

    wave.legend(
        fontsize=8,
        loc="upper right",
        facecolor="#161B22",
        framealpha=0.85
    )


    # =================================================
    # Numerical results
    # =================================================

    info.set_text(

        f"V = {voltage:+.3f} V     "
        f"E = {e:+.3e} V/m\n"

        f"Ic = {current * 1000:+.3f} mA     "
        f"Id = {current * 1000:+.3f} mA\n"

        f"Actual B at r = a/2: "
        f"{b * 1e9:+.3f} nT\n"

        f"Effective plate radius = {a:.3f} m\n"

        f"Fixed gap = {D * 1e6:g} um"
    )


    # =================================================
    # Maxwell paradox
    # =================================================

    mismatch = not np.isclose(
        gamma1,
        gamma2,
        rtol=0,
        atol=1e-14
    )

    result = (
        "CONTRADICTION"
        if mismatch
        else "CONSISTENT AT THIS INSTANT"
    )

    status.set_text(

        f"Predicted circulation (T m)\n"

        f"S1: {gamma1:+.3e}\n"

        f"S2: {gamma2:+.3e}\n"

        f"Selected: {selected:+.3e}\n"

        f"{result}"
    )

    status.set_color(
        "salmon"
        if mismatch
        else "lightgreen"
    )

    fig.canvas.draw_idle()


# =====================================================
# 7. Play and pause
# =====================================================

def toggle(_):

    global playing

    playing = not playing

    if playing:

        play_button.label.set_text("Pause")
        timer.start()

    else:

        play_button.label.set_text("Play")
        timer.stop()

    fig.canvas.draw_idle()


def tick():

    # Slow-motion animation

    p_slider.set_val(
        (p_slider.val + 4.5) % 360
    )


# =====================================================
# 8. Reset all parameters
# =====================================================

def reset(_):

    global playing

    playing = False

    timer.stop()

    play_button.label.set_text("Play / Pause")

    for slider in [
        v_slider,
        f_slider,
        c_slider,
        p_slider
    ]:
        slider.reset()

    surface.set_active(0)

    if not correction.get_status()[0]:
        correction.set_active(0)

    update()


# =====================================================
# 9. Connect controls
# =====================================================

for slider in [
    v_slider,
    f_slider,
    c_slider,
    p_slider
]:
    slider.on_changed(update)

surface.on_clicked(update)

correction.on_clicked(update)

play_button.on_clicked(toggle)

reset_button.on_clicked(reset)

timer = fig.canvas.new_timer(
    interval=50
)

timer.add_callback(tick)


# =====================================================
# 10. Footer
# =====================================================

fig.text(
    0.05,
    0.045,
    "Ideal vacuum capacitor; quasi-static approximation. "
    "Schematic not to scale.\n"
    "Correction toggle changes predictions, not physical fields. "
    "Playback is slow motion.",
    fontsize=9,
    color="silver",
    linespacing=1.4
)

update()

plt.show()
