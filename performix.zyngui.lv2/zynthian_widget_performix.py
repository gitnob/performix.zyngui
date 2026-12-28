# -*- coding: utf-8 -*-
# ******************************************************************************
# ZYNTHIAN PROJECT: Zynthian widget for "Perfomix"
#
# Plugin: <lv2://nobisoft.de/Perfomix>
# Declared as a zyngui:widget LV2 UI (see the bundle's manifest.ttl).
#
# Full-height tabbed control surface covering all ~90 Perfomix parameters.
# It renders inside its allocated chain-control pane (full column height),
# not as a standalone fullscreen view.
#
# Layout:
#   - 13 tabs across the top (MAIN, NOISE, WAVEFOLD, DISTORT, FREQSHIFT,
#     STUTTER, LOW PASS, HIGH PASS, BAND PASS, NOTCH, FLANGER, PHASER,
#     DELAY, REVERB). Tapping a tab shows its parameters and rebinds the knobs
#     to that group's first control.
#   - The parameter grid of the selected tab fills the middle: drag a slider,
#     double-tap a slider to reset it to its default, tap a switch or one of
#     the build-up style segments.
#   - Right edge: a vertical crossfader bar (the _00_cross_fader parameter) that
#     can be dragged up and down; double-tap resets it.
#   - Bottom-left: a half-height, read-only build-up position meter (fills from
#     the bottom as buildup_position goes 0 -> 1). Beside it, in very small
#     letters, the active build-up style; tapping it jumps to the Style control
#     so you can change it with the knobs.
#
# Data: LV2 output control ports ("monitors"), polled ~30 times/s while shown:
#   self.monitors[symbol] -> float        (buildup_position, host_bpm)
# Controls: self.processor.controllers_dict[symbol] (zctrl: .value, .set_value(v, True))
#
# Zero idle cost: canvas items are created once per tab; refresh_gui() only
# touches the items whose value actually changed since the last tick.
#
# Copyright (C) 2026 Zynthian
# License: GPL-3.0-or-later
# ******************************************************************************

import time
import tkinter
import tkinter.font as tkfont

from zyngui import zynthian_gui_config
from zyngui import zynthian_widget_base


class zynthian_widget_performix(zynthian_widget_base.zynthian_widget_base):
    # The up/down CUIAs are handled on release as short or bold pushes (no auto-repeat)
    short_bold_cuias = ("arrow_up", "arrow_down")

    DOUBLE_TAP = 0.35   # Seconds between the taps that reset a slider / crossfader

    SANS = "DejaVu Sans"

    # ---------------------------------------------------------------------------
    # Palette (follows the Zynthian colors, with derived dark surfaces)
    # ---------------------------------------------------------------------------
    BG      = zynthian_gui_config.color_bg
    TX      = zynthian_gui_config.color_tx
    TX_OFF  = zynthian_gui_config.color_tx_off
    HL      = zynthian_gui_config.color_hl
    PANEL   = "#1b2026"   # control row face
    ROW_BG  = "#14181d"   # content background behind the rows
    TRACK   = "#39414a"   # slider track / switch off
    FILL    = None        # set in __init__ (accent)
    HANDLE  = None

    STYLE_SYMBOL = "_20_buildup_style"
    STYLE_LABELS = ["up+hold", "up repeat", "updown", "up+off", "manual"]

    BUILDUP_SYMBOL = "buildup_position"
    XF_SYMBOL = "_00_cross_fader"

    # Controls that are on/off switches (drawn as a switch)
    TOGGLES = {
        "_01_cross_trigger", "_04_bpm_host_switch", "_10_looper_onoff",
        "_13_looper_beat_triplet", "_46_p_noise_fx_onoff",
        "_93_st_stutter_interval_modulation",
        "_a2_stereo_switch_interval_modulation", "_b4_stutter_interval_modulation",
        "_i8_pingpong_delay_triplet", "_ic_pingpong_on_buildup_reset"
    }

    # Value units to append when displaying a number
    UNITS = {
        "_02_bpm_host": "bpm", "_03_bpm_custom": "bpm",
    }

    # ---------------------------------------------------------------------------
    # Parameter map: tab title -> ordered list of control symbols
    # (derived from the plugin's LV2 TTL; grouped by function)
    # ---------------------------------------------------------------------------
    TABS = [
        ("Main", [
            "_01_cross_trigger",
            "_02_bpm_host", "_03_bpm_custom", "_04_bpm_host_switch",
            "_10_looper_onoff", "_11_looper_measure_counter",
            "_12_looper_note_measure", "_13_looper_beat_triplet",
            "_20_buildup_style", "_21_buildup_length", "_23_buildup_amplitude"
        ]),
        ("Noise", [
            "_40_p_noise_amount", "_41_p_noise_minimum", "_42_p_noise_maximum",
            "_43_p_noise_raise_exponent", "_44_p_noise_max_freq_mod",
            "_45_p_noise_q", "_46_p_noise_fx_onoff"
        ]),
        ("Wavefold", [
            "_50_wavefold_amount", "_51_wavefold_folding_drive",
            "_52_wavefold_folding_minimum", "_53_wavefold_folding_maximum",
            "_54_wavefold_folding_exponent", "_55_wavefold_folding_mod"
        ]),
        ("Distort", [
            "_60_distort_amount", "_61_distort_knee_minimum", "_62_distort_knee_maximum",
            "_63_distort_knee_exponent", "_64_distort_knee_mod",
            "_65_distort_bias_minimum", "_66_distort_bias_maximum",
            "_67_distort_bias_exponent", "_68_distort_bias_mod"
        ]),
        ("FreqShift", [
            "_70_freqshift_amount", "_71_freqshift_minimum", "_72_freqshift_maximum",
            "_73_freqshift_exponent", "_74_freqshift_mod"
        ]),
        ("Stutter", [
            "_90_st_stutter_amount", "_91_st_stutter_interval", "_92_st_stutter_hardness",
            "_93_st_stutter_interval_modulation",
            "_a0_stereo_switch_amount", "_a1_stereo_switch_interval",
            "_a2_stereo_switch_interval_modulation",
            "_b0_stutter_amount", "_b1_stutter_interval", "_b2_stutter_length",
            "_b3_stutter_hardness", "_b4_stutter_interval_modulation"
        ]),
        ("Low Pass", [
            "_c0_filter_amount_lp", "_c1_lp_freq_min", "_c2_lp_freq_max",
            "_c3_lp_freq_exponent", "_c4_lp_freq_mod",
            "_c5_lp_q_min", "_c6_lp_q_max", "_c7_lp_q_exponent", "_c8_lp_q_mod"
        ]),
        ("High Pass", [
            "_d0_filter_amount_hp", "_d1_hp_freq_min", "_d2_hp_freq_max",
            "_d3_hp_freq_exponent", "_d4_hp_freq_mod",
            "_d5_hp_q_min", "_d6_hp_q_max", "_d7_hp_q_exponent", "_d8_hp_q_mod"
        ]),
        ("Band Pass", [
            "_e0_filter_amount_bp", "_e1_bp_freq_min", "_e2_bp_freq_max",
            "_e3_bp_freq_exponent", "_e4_bp_freq_mod",
            "_e5_bp_q_min", "_e6_bp_q_max", "_e7_bp_q_exponent", "_e8_bp_q_mod"
        ]),
        ("Notch", [
            "_f0_filter_amount_notch", "_f1_notch_freq_min", "_f2_notch_freq_max",
            "_f3_notch_freq_exponent", "_f4_notch_freq_mod",
            "_f5_notch_q_min", "_f6_notch_q_max", "_f7_notch_q_exponent", "_f8_notch_q_mod"
        ]),
        ("Flanger", [
            "_g0_filter_amount_flanger", "_g1_flanger_freq_max", "_g2_flanger_freq_mod",
            "_g3_flanger_fback_max", "_g4_flanger_fback_mod",
            "_g5_flanger_intensity_max", "_g6_flanger_intensity_mod"
        ]),
        ("Phaser", [
            "_h0_filter_amount_phaser", "_h1_phaser_freq", "_h2_phaser_freq_mod",
            "_h3_phaser_mod_inv"
        ]),
        ("Delay", [
            "_i0_pingpong_amount_min", "_i1_pingpong_amount_max",
            "_i2_pingpong_amount_exponent", "_i3_pingpong_amount_mod",
            "_i4_pingpong_feedback_min", "_i5_pingpong_feedback_max",
            "_i6_pingpong_feedback_exponent", "_i7_pingpong_feedback_mod",
            "_i8_pingpong_delay_triplet", "_i9_pingpong_delay_synced_partial",
            "_ia_pingpong_ping", "_ib_pingpong_pong", "_ic_pingpong_on_buildup_reset"
        ]),
        ("Reverb", [
            "_k0_reverb_amount", "_k1_reverb_amount_mod", "_k2_reverb_feedback",
            "_k3_reverb_damp", "_k4_reverb_lowcut", "_k5_reverb_highcut",
            "_k6_reverb_crossfreq", "_k7_reverb_predelay"
        ]),
    ]

    # Short display names for each control (the plugin does not declare labels)
    NAMES = {
        # main
        "_01_cross_trigger": "Cross Trig",
        "_02_bpm_host": "BPM Host", "_03_bpm_custom": "BPM Custom",
        "_04_bpm_host_switch": "Host BPM?",
        "_10_looper_onoff": "Looper On/Off", "_11_looper_measure_counter": "Measures",
        "_12_looper_note_measure": "Note Value", "_13_looper_beat_triplet": "Beat Triplet",
        "_20_buildup_style": "Style", "_21_buildup_length": "Length",
        "_23_buildup_amplitude": "Amplitude",
        # noise
        "_40_p_noise_amount": "Amount", "_41_p_noise_minimum": "Min",
        "_42_p_noise_maximum": "Max", "_43_p_noise_raise_exponent": "Raise Exp",
        "_44_p_noise_max_freq_mod": "Freq Mod", "_45_p_noise_q": "Q",
        "_46_p_noise_fx_onoff": "FX On/Off",
        # wavefold
        "_50_wavefold_amount": "Amount", "_51_wavefold_folding_drive": "Fold Drive",
        "_52_wavefold_folding_minimum": "Fold Min", "_53_wavefold_folding_maximum": "Fold Max",
        "_54_wavefold_folding_exponent": "Fold Exp", "_55_wavefold_folding_mod": "Fold Mod",
        # distort
        "_60_distort_amount": "Amount", "_61_distort_knee_minimum": "Knee Min",
        "_62_distort_knee_maximum": "Knee Max", "_63_distort_knee_exponent": "Knee Exp",
        "_64_distort_knee_mod": "Knee Mod", "_65_distort_bias_minimum": "Bias Min",
        "_66_distort_bias_maximum": "Bias Max", "_67_distort_bias_exponent": "Bias Exp",
        "_68_distort_bias_mod": "Bias Mod",
        # freqshift
        "_70_freqshift_amount": "Amount", "_71_freqshift_minimum": "Min",
        "_72_freqshift_maximum": "Max", "_73_freqshift_exponent": "Exp",
        "_74_freqshift_mod": "Mod",
        # stutter / stereo stutter / stereo switch / stutter
        "_90_st_stutter_amount": "SS Amount", "_91_st_stutter_interval": "SS Interval",
        "_92_st_stutter_hardness": "SS Hardness", "_93_st_stutter_interval_modulation": "SS Int Mod",
        "_a0_stereo_switch_amount": "SW Amount", "_a1_stereo_switch_interval": "SW Interval",
        "_a2_stereo_switch_interval_modulation": "SW Int Mod",
        "_b0_stutter_amount": "Amount", "_b1_stutter_interval": "Interval",
        "_b2_stutter_length": "Length", "_b3_stutter_hardness": "Hardness",
        "_b4_stutter_interval_modulation": "Int Mod",
        # filters (lp / hp / bp / notch)
        "_c0_filter_amount_lp": "Amount", "_c1_lp_freq_min": "Freq Min",
        "_c2_lp_freq_max": "Freq Max", "_c3_lp_freq_exponent": "Freq Exp",
        "_c4_lp_freq_mod": "Freq Mod", "_c5_lp_q_min": "Q Min", "_c6_lp_q_max": "Q Max",
        "_c7_lp_q_exponent": "Q Exp", "_c8_lp_q_mod": "Q Mod",
        "_d0_filter_amount_hp": "Amount", "_d1_hp_freq_min": "Freq Min",
        "_d2_hp_freq_max": "Freq Max", "_d3_hp_freq_exponent": "Freq Exp",
        "_d4_hp_freq_mod": "Freq Mod", "_d5_hp_q_min": "Q Min", "_d6_hp_q_max": "Q Max",
        "_d7_hp_q_exponent": "Q Exp", "_d8_hp_q_mod": "Q Mod",
        "_e0_filter_amount_bp": "Amount", "_e1_bp_freq_min": "Freq Min",
        "_e2_bp_freq_max": "Freq Max", "_e3_bp_freq_exponent": "Freq Exp",
        "_e4_bp_freq_mod": "Freq Mod", "_e5_bp_q_min": "Q Min", "_e6_bp_q_max": "Q Max",
        "_e7_bp_q_exponent": "Q Exp", "_e8_bp_q_mod": "Q Mod",
        "_f0_filter_amount_notch": "Amount", "_f1_notch_freq_min": "Freq Min",
        "_f2_notch_freq_max": "Freq Max", "_f3_notch_freq_exponent": "Freq Exp",
        "_f4_notch_freq_mod": "Freq Mod", "_f5_notch_q_min": "Q Min",
        "_f6_notch_q_max": "Q Max", "_f7_notch_q_exponent": "Q Exp", "_f8_notch_q_mod": "Q Mod",
        # flanger
        "_g0_filter_amount_flanger": "Amount", "_g1_flanger_freq_max": "Freq Max",
        "_g2_flanger_freq_mod": "Freq Mod", "_g3_flanger_fback_max": "Fback Max",
        "_g4_flanger_fback_mod": "Fback Mod", "_g5_flanger_intensity_max": "Intensity Max",
        "_g6_flanger_intensity_mod": "Intensity Mod",
        # phaser
        "_h0_filter_amount_phaser": "Amount", "_h1_phaser_freq": "Freq",
        "_h2_phaser_freq_mod": "Freq Mod", "_h3_phaser_mod_inv": "Mod Invert",
        # delay (pingpong)
        "_i0_pingpong_amount_min": "Amount Min", "_i1_pingpong_amount_max": "Amount Max",
        "_i2_pingpong_amount_exponent": "Amount Exp", "_i3_pingpong_amount_mod": "Amount Mod",
        "_i4_pingpong_feedback_min": "Fback Min", "_i5_pingpong_feedback_max": "Fback Max",
        "_i6_pingpong_feedback_exponent": "Fback Exp", "_i7_pingpong_feedback_mod": "Fback Mod",
        "_i8_pingpong_delay_triplet": "Delay Triplet", "_i9_pingpong_delay_synced_partial": "Sync Part.",
        "_ia_pingpong_ping": "Ping", "_ib_pingpong_pong": "Pong",
        "_ic_pingpong_on_buildup_reset": "Reset on Build-up",
        # reverb
        "_k0_reverb_amount": "Amount", "_k1_reverb_amount_mod": "Amount Mod",
        "_k2_reverb_feedback": "Feedback", "_k3_reverb_damp": "Damp",
        "_k4_reverb_lowcut": "Low Cut", "_k5_reverb_highcut": "High Cut",
        "_k6_reverb_crossfreq": "Cross Freq", "_k7_reverb_predelay": "Pre Delay"
    }

    def __init__(self, parent):
        super().__init__(parent)
        self.FILL = self.HL
        self.HANDLE = self.TX
        self.widget_canvas = tkinter.Canvas(self, width=1, height=1, bd=0, highlightthickness=0, bg=self.BG)
        self.widget_canvas.pack(fill=tkinter.BOTH, expand=True)
        self.widget_canvas.bind("<ButtonPress-1>", self.on_press)
        self.widget_canvas.bind("<B1-Motion>", self.on_motion)
        self.widget_canvas.bind("<ButtonRelease-1>", self.on_release)

        self.fonts = {}           # (family, size, weight) => Font
        self.cur_tab = 0         # currently shown tab
        self.layout_key = None   # what the drawn layout depends on
        self.hits = []           # [(x0, y0, x1, y1, kind, ref)] touch targets, topmost last
        self.controls = []       # drawn control rows of the current tab
        self.xf_geom = None      # crossfader bar geometry (set in draw)
        self.buildup_geom = None # build-up meter geometry (set in draw)
        self.style_hit = None    # style label hit area
        self.last_tap = (None, 0.0)
        self.drag = None

    # ---------------------------------------------------------------------------
    # Fonts
    # ---------------------------------------------------------------------------

    def get_font(self, size, weight="normal", family=None):
        size = max(8, int(size))
        key = (family or self.SANS, -size if size > 0 else size, weight)
        font = self.fonts.get(key)
        if font is None:
            font = self.fonts[key] = tkfont.Font(family=key[0], size=-abs(size), weight=weight)
        return font

    def fit_font(self, size, texts, width, weight="normal", family=None):
        """Biggest font (<= size) in which all the texts fit in width"""
        size = int(size)
        while True:
            font = self.get_font(size, weight, family)
            if size <= 8 or all(font.measure(t) <= width for t in texts):
                return font
            size -= 1

    def fit_labels(self, size, names, width, height):
        """Biggest font (<= size) in which every name fits in width, one line or two when it fits.
        Returns (font, {name: text})"""
        size = int(size)
        while True:
            font = self.get_font(size)
            texts = {}
            for name in names:
                if font.measure(name) <= width:
                    texts[name] = name
                else:
                    # try a two-line split at a space
                    words = name.split(" ")
                    best = None
                    for i in range(1, len(words)):
                        lines = (" ".join(words[:i]), " ".join(words[i:]))
                        w = max(font.measure(line) for line in lines)
                        if w <= width and (best is None or w < best[0]):
                            best = (w, "\n".join(lines))
                    if best and 2 * font.metrics("linespace") <= height:
                        texts[name] = best[1]
                    else:
                        break
            else:
                return font, texts
            if size <= 8:
                return font, {name: name for name in names}
            size -= 1

    @staticmethod
    def mix(c0, c1, t):
        """Color between c0 (t=0) and c1 (t=1)"""
        t = min(1.0, max(0.0, t))
        a = [int(c0[i:i + 2], 16) for i in (1, 3, 5)]
        b = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
        return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))

    # ---------------------------------------------------------------------------
    # Value formatting
    # ---------------------------------------------------------------------------

    def get_text(self, zctrl):
        v = zctrl.value
        try:
            f = float(v)
        except (TypeError, ValueError):
            return str(v)   # e.g. a non-numeric sentinel such as "buildup"
        if abs(f - round(f)) < 1e-6:
            s = str(int(round(f)))
        else:
            s = ("%g" % round(f, 2))
        unit = self.UNITS.get(zctrl.symbol, "")
        return s + (" " + unit if unit else "")

    def rel(self, zctrl):
        span = zctrl.value_max - zctrl.value_min
        if not span:
            return 0.0
        try:
            v = float(zctrl.value)
        except (TypeError, ValueError):
            return 0.0
        return min(1.0, max(0.0, (v - zctrl.value_min) / span))

    def choice_value(self, zctrl, i, n):
        """Value for the i-th (0..n-1) segment of a choice control with n labels.
        Uses zctrl.ticks when it is a usable list; otherwise interpolates across
        the value range (covers int enums such as _20_buildup_style 0..4)."""
        ticks = zctrl.ticks
        if isinstance(ticks, (list, tuple)) and len(ticks) == n:
            try:
                return ticks[i]
            except IndexError:
                pass
        vmin = zctrl.value_min or 0
        vmax = zctrl.value_max or 0
        if n <= 1:
            v = vmin
        else:
            v = vmin + (i * (vmax - vmin)) / (n - 1)
        # Snap to integer for int enums
        try:
            if abs(v - round(v)) < 1e-6:
                return int(round(v))
        except (TypeError, ValueError):
            pass
        return v

    # ---------------------------------------------------------------------------
    # Knob rebinding: make the hardware knobs drive a given control
    # ---------------------------------------------------------------------------

    def screen_index_for_symbol(self, symbol):
        """Index of the Zynthian control page that contains the given symbol"""
        try:
            screens = self.processor.ctrl_screens_dict
        except AttributeError:
            return None
        for i, title in enumerate(screens):
            for zctrl in screens[title]:
                if zctrl.symbol == symbol:
                    return i
        return None

    def show_page(self, screen_index):
        """Select a control page of this processor in the control view, so the knobs drive it"""
        ctrl = self.zyngui_control
        for i, data in enumerate(ctrl.list_data):
            if len(data) >= 5 and data[1] is not None and data[1] >= 0 \
                    and data[3] is self.processor and data[4] == screen_index:
                ctrl.select(i)
                return

    def rebind(self, symbol):
        idx = self.screen_index_for_symbol(symbol)
        if idx is not None:
            self.show_page(idx)

    # ---------------------------------------------------------------------------
    # Drawing
    # ---------------------------------------------------------------------------

    def draw(self):
        canvas = self.widget_canvas
        canvas.delete("all")
        self.hits = []
        self.controls = []
        self.xf_geom = None
        self.buildup_geom = None
        self.style_hit = None
        self.drag = None

        w, h = self.width, self.height
        fs = zynthian_gui_config.font_size
        tab_h = int(1.0 * fs)
        gap = max(4, int(0.35 * fs))

        # Right vertical crossfader strip
        xf_w = int(1.7 * fs)
        xf_x0 = w - xf_w
        # Bottom-left build-up meter (half height, rising from the bottom)
        meter_w = int(1.4 * fs)
        meter_h = max(tab_h + gap, int((h - tab_h) * 0.5))

        # Tabs across the top
        n = len(self.TABS)
        tab_w = w / n
        titles = [t[0].upper() for t in self.TABS]
        tab_font = self.fit_font(min(1.0 * fs, 0.62 * tab_h), titles, tab_w - 0.7 * fs, "bold",
                                 zynthian_gui_config.font_family)
        for t, title in enumerate(titles):
            x0 = t * tab_w
            cur = t == self.cur_tab
            canvas.create_rectangle(x0, 0, x0 + tab_w, tab_h, width=0, fill=self.mix(self.BG, self.HL, 0.28) if cur else self.BG)
            if cur:
                canvas.create_rectangle(x0 + 6, tab_h - 4, x0 + tab_w - 6, tab_h - 1, width=0, fill=self.HL)
            canvas.create_text(x0 + tab_w / 2, tab_h / 2 - 1, text=title, font=tab_font,
                               fill=self.HL if cur else self.TX_OFF)
            self.hits.append((x0, 0, x0 + tab_w, tab_h, "tab", t))

        # Content region (between the left meter and the right crossfader)
        cx0 = meter_w + gap
        cx1 = xf_x0 - gap
        cy0 = tab_h + gap
        cy1 = h - gap
        cw = cx1 - cx0

        symbols = self.TABS[self.cur_tab][1]
        zctrls = [self.processor.controllers_dict.get(s) for s in symbols]
        zctrls = [(s, z) for s, z in zip(symbols, zctrls) if z is not None]

        # Two columns when wide enough, otherwise one
        cols = 2 if cw > 45 * fs else 1
        rows = max(1, (len(zctrls) + cols - 1) // cols)
        row_gap = gap
        max_row_h = 8.0 * fs
        row_h = min(max_row_h, (cy1 - cy0 - (rows - 1) * row_gap) / rows)
        if rows * row_h + (rows - 1) * row_gap < (cy1 - cy0):
            # not enough controls to fill the height: center the block vertically
            total = rows * row_h + (rows - 1) * row_gap
            cy0 += (cy1 - cy0 - total) / 2

        col_w = (cw - (cols - 1) * gap) / cols
        # Label font sized so the longest name of this tab fits a column width
        names = [self.NAMES.get(s, s) for s, _ in zctrls] or [""]
        label_font, self._label_texts = self.fit_labels(min(0.95 * fs, 0.62 * row_h), names, 0.42 * cw / cols, row_h - 2)

        for k, (sym, zctrl) in enumerate(zctrls):
            c, r = k % cols, k // cols
            x0 = cx0 + c * (col_w + gap)
            y0 = cy0 + r * (row_h + row_gap)
            self.draw_control(sym, zctrl, x0, y0, x0 + col_w, y0 + row_h, label_font)

        # Bottom-left build-up meter (read-only)
        bx0 = 0
        bx1 = meter_w
        by1 = h
        by0 = h - meter_h
        canvas.create_rectangle(bx0, by0, bx1, by1, width=0, fill=self.ROW_BG)
        # Filled portion grows from the bottom
        frac = self._buildup_frac()
        fh = (by1 - by0) * frac
        self.buildup_geom = {"x0": bx0, "w": bx1 - bx0, "y0": by0, "y1": by1, "h": by1 - by0}
        fill_id = canvas.create_rectangle(bx0, by1 - fh, bx1, by1, width=0, fill=self.HL)
        self.buildup_geom["fill"] = fill_id
        # Caption (rotated) at the base of the meter
        cap_font = self.get_font(0.5 * fs, "bold")
        canvas.create_text((bx0 + bx1) / 2, by0 + (by1 - by0) * 0.5, text="BUILD-UP", font=cap_font,
                          fill=self.TX_OFF, anchor=tkinter.CENTER, angle=90)

        # Style label just to the right of the meter, in very small letters
        style = self._buildup_style_label()
        sfont = self.get_font(max(8, int(0.5 * fs)))
        sx0 = bx1 + gap
        sy = by1 - 2
        self.style_hit = canvas.create_text(sx0, sy, text=style.upper(), font=sfont, fill=self.TX_OFF,
                                           anchor=tkinter.SW)
        sw = sfont.measure(style.upper()) + 6
        self.hits.append((sx0 - 4, sy - int(1.2 * fs), sx0 + sw, by1, "style", None))

        # Right vertical crossfader bar
        fx0 = xf_x0 + gap / 2
        fx1 = w - gap / 2
        fy0 = tab_h + gap
        fy1 = h - gap
        canvas.create_rectangle(fx0, fy0, fx1, fy1, width=0, fill=self.ROW_BG)
        fr = min((fx1 - fx0) / 2 - 2, 0.5 * fs)
        # handle sits at the current crossfader value (bottom = 0, top = max)
        xv = self._xf_rel()
        hy = fy1 - xv * (fy1 - fy0)
        handle_id = canvas.create_rectangle(fx0 + 3, hy - fr, fx1 - 3, hy + fr, width=0, fill=self.HL)
        # value readout at the very top of the strip
        vfont = self.get_font(0.6 * fs, "bold")
        canvas.create_text((fx0 + fx1) / 2, fy0 + int(0.4 * fs), text="XF", font=vfont, fill=self.TX_OFF)
        val_id = canvas.create_text((fx0 + fx1) / 2, fy0 + int(1.3 * fs), text="", font=self.get_font(0.55 * fs),
                                    fill=self.HL, anchor=tkinter.N)
        self.xf_geom = {"x0": fx0, "x1": fx1, "y0": fy0, "y1": fy1, "val": val_id, "handle": handle_id}
        self.hits.append((fx0 - 4, fy0, fx1 + 4, fy1, "xf", None))

        # Seed the dynamic readouts once so they are correct before the first tick
        self._update_bars()
        for ctl in self.controls:
            self.update_control(ctl, True)

    def draw_control(self, sym, zctrl, x0, y0, x1, y1, label_font):
        canvas = self.widget_canvas
        fs = zynthian_gui_config.font_size
        pad = max(4, int(0.35 * fs))
        cy = (y0 + y1) / 2
        row_h = y1 - y0
        kind = "toggle" if sym in self.TOGGLES else ("choice" if sym == self.STYLE_SYMBOL else "slider")

        ctl = {"symbol": sym, "zctrl": zctrl, "kind": kind, "last": None, "box": (x0, y0, x1, y1)}
        canvas.create_rectangle(x0, y0, x1, y1, width=0, fill=self.PANEL)

        # Label on the left
        name = self.NAMES.get(sym, sym)
        text = self._label_texts.get(name, name)
        canvas.create_text(x0 + pad, cy, text=text, font=label_font, fill=self.TX, anchor=tkinter.W, justify=tkinter.LEFT)

        gx0 = x0 + 0.42 * (x1 - x0)   # where the widget starts
        right = x1 - pad
        if kind == "slider":
            vfont = self.get_font(int(abs(label_font.cget("size")) * 0.95))
            vw = vfont.measure("-000") + 4
            ctl["value"] = canvas.create_text(right, cy, text="", font=vfont, fill=self.TX_OFF, anchor=tkinter.E)
            tx0, tx1 = gx0 + 0.3 * fs, right - vw - 0.3 * fs
            if tx1 - tx0 < 4 * fs:
                tx1 = tx0 + 4 * fs
            th = max(3, int(0.26 * fs))
            canvas.create_rectangle(tx0, cy - th / 2, tx1, cy + th / 2, width=0, fill=self.TRACK)
            ctl["fill"] = canvas.create_rectangle(tx0, cy - th / 2, tx0, cy + th / 2, width=0, fill=self.FILL)
            hr = min(0.42 * row_h - 2, 0.6 * fs)
            ctl["handle"] = canvas.create_oval(tx0 - hr, cy - hr, tx0 + hr, cy + hr, width=2, fill=self.PANEL, outline=self.HANDLE)
            ctl["track"] = (tx0, tx1)
        elif kind == "toggle":
            sw, sh = 2.6 * fs, min(1.3 * fs, row_h - 4)
            sx1 = right - 0.2 * fs
            sx0 = sx1 - sw
            ctl["pill"] = canvas.create_oval(sx0 - sh / 2, cy - sh / 2, sx1 + sh / 2, cy + sh / 2, width=0, fill=self.TRACK)
            kr = sh / 2 - 2
            ctl["knob"] = canvas.create_oval(sx0 + 2, cy - kr, sx0 + 2 + 2 * kr, cy + kr, width=0, fill=self.PANEL)
            ctl["track"] = (sx0 + 2, sx1 - 2 - 2 * kr)
        else:   # choice: build-up style segments
            labels = self.STYLE_LABELS
            seg_x0, seg_x1 = gx0 + 0.2 * fs, right
            seg_w = (seg_x1 - seg_x0) / len(labels)
            sfont = self.fit_font(int(abs(label_font.cget("size")) * 0.85), labels, seg_w - 4)
            sh = min(row_h - 4, 1.7 * fs)
            ctl["segs"] = []
            for i, label in enumerate(labels):
                sx0 = seg_x0 + i * seg_w
                bg = canvas.create_oval(sx0 + 2, cy - sh / 2, sx0 + seg_w - 2, cy + sh / 2, width=0, fill=self.TRACK)
                txt = canvas.create_text(sx0 + seg_w / 2, cy, text=label, font=sfont, fill=self.TX)
                ctl["segs"].append((bg, txt))
            ctl["track"] = (seg_x0, seg_x1)
        self.hits.append((x0, y0, x1, y1, "ctl", ctl))
        self.controls.append(ctl)

    # ---------------------------------------------------------------------------
    # Dynamic readouts: crossfader + build-up meter
    # ---------------------------------------------------------------------------

    def _buildup_frac(self):
        try:
            return min(1.0, max(0.0, float((self.monitors or {}).get(self.BUILDUP_SYMBOL, 0.0))))
        except (TypeError, ValueError):
            return 0.0

    def _buildup_style_label(self):
        zctrl = (self.processor.controllers_dict or {}).get(self.STYLE_SYMBOL)
        if not zctrl:
            return "style"
        try:
            idx = int(round(float(zctrl.value)))
            if 0 <= idx < len(self.STYLE_LABELS):
                return self.STYLE_LABELS[idx]
        except (TypeError, ValueError):
            pass
        return "style"

    def _xf_rel(self):
        zctrl = (self.processor.controllers_dict or {}).get(self.XF_SYMBOL)
        if not zctrl:
            return 0.0
        return self.rel(zctrl)

    def _update_bars(self):
        canvas = self.widget_canvas
        # Crossfader handle + value
        if self.xf_geom:
            g = self.xf_geom
            xv = self._xf_rel()
            hy = g["y1"] - xv * (g["y1"] - g["y0"])
            fr = min((g["x1"] - g["x0"]) / 2 - 2, 0.5 * zynthian_gui_config.font_size)
            canvas.coords(g["handle"], g["x0"] + 3, hy - fr, g["x1"] - 3, hy + fr)
            try:
                zx = self.processor.controllers_dict.get(self.XF_SYMBOL)
                if zx:
                    canvas.itemconfigure(g["val"], text=self.get_text(zx))
            except Exception:
                pass
        # Build-up meter fill
        if self.buildup_geom and self.buildup_geom.get("fill") is not None:
            g = self.buildup_geom
            frac = self._buildup_frac()
            fh = (g["y1"] - g["y0"]) * frac
            canvas.coords(g["fill"], g["x0"], g["y1"] - fh, g["x0"] + g["w"], g["y1"])

    # ---------------------------------------------------------------------------
    # Updating what changed
    # ---------------------------------------------------------------------------

    def update_control(self, ctl, force=False):
        zctrl = ctl["zctrl"]
        value = zctrl.value
        if value == ctl["last"] and not force:
            return
        ctl["last"] = value
        canvas = self.widget_canvas
        kind = ctl["kind"]
        rel = self.rel(zctrl)
        if kind == "slider":
            tx0, tx1 = ctl["track"]
            x = tx0 + rel * (tx1 - tx0)
            _, y0, _, y1 = canvas.coords(ctl["handle"])
            hr = (y1 - y0) / 2
            canvas.coords(ctl["handle"], x - hr, y0, x + hr, y1)
            _, fy0, _, fy1 = canvas.coords(ctl["fill"])
            canvas.coords(ctl["fill"], tx0, fy0, x, fy1)
            canvas.itemconfigure(ctl["value"], text=self.get_text(zctrl))
        elif kind == "toggle":
            on = rel > 0.5
            k0, k1 = ctl["track"]
            _, y0, _, y1 = canvas.coords(ctl["knob"])
            x = k1 if on else k0
            canvas.coords(ctl["knob"], x, y0, x + (y1 - y0), y1)
            canvas.itemconfigure(ctl["pill"], fill=self.HL if on else self.TRACK)
        elif kind == "choice":
            try:
                idx = int(round(float(zctrl.value)))
            except (TypeError, ValueError):
                idx = 0
            for i, (bg, txt) in enumerate(ctl["segs"]):
                cur = i == idx
                canvas.itemconfigure(bg, fill=self.FILL if cur else self.TRACK)
                canvas.itemconfigure(txt, fill=self.BG if cur else self.TX)

    def refresh_gui(self):
        if self.processor is None or self.width < 10 or self.height < 10:
            return
        key = (self.width, self.height, self.cur_tab)
        if key != self.layout_key:
            self.layout_key = key
            self.draw()
            return
        self._update_bars()
        for ctl in self.controls:
            self.update_control(ctl)

    # ---------------------------------------------------------------------------
    # GUI events
    # ---------------------------------------------------------------------------

    def on_size(self, event):
        if super().on_size(event):
            self.layout_key = None

    def set_processor(self, processor):
        if processor != self.processor:
            self.layout_key = None
        super().set_processor(processor)

    def move_tab(self, step):
        """Select the first control of the next (step 1) or previous (step -1) tab"""
        tab = min(len(self.TABS) - 1, max(0, self.cur_tab + step))
        if tab != self.cur_tab:
            self.cur_tab = tab
            self.layout_key = None
        first = self.TABS[tab][1][0]
        self.rebind(first)

    def arrow(self, step, params):
        """UP/DOWN: a short push is left to Zynthian's default browsing; a bold push moves one tab"""
        if params and str(params[0]).upper() == "B":
            return self.move_tab(step)
        return False

    def cuia_arrow_up(self, params=None):
        return self.arrow(-1, params)

    def cuia_arrow_down(self, params, params2=None):
        return self.arrow(1, params)

    def find_hit(self, x, y):
        for x0, y0, x1, y1, kind, ref in reversed(self.hits):
            if x0 <= x <= x1 and y0 <= y <= y1:
                return kind, ref
        return None, None

    def set_from_x(self, ctl, x):
        zctrl = ctl["zctrl"]
        tx0, tx1 = ctl["track"]
        rel = min(1.0, max(0.0, (x - tx0) / (tx1 - tx0)))
        # 127 steps: what a MIDI CC can carry, so no CC is sent twice for the same value
        rel = round(rel * 127) / 127
        zctrl.set_value(zctrl.value_min + rel * (zctrl.value_max - zctrl.value_min), True)
        self.update_control(ctl)

    def on_press(self, event):
        self.drag = None
        kind, ref = self.find_hit(event.x, event.y)
        if kind == "tab":
            tab = ref
            if tab != self.cur_tab:
                self.cur_tab = tab
                self.layout_key = None
            first = self.TABS[tab][1][0]
            self.rebind(first)
        elif kind == "style":
            # Jump to the build-up Style control (on the Main tab)
            self.cur_tab = 0
            self.layout_key = None
            self.rebind(self.STYLE_SYMBOL)
        elif kind == "xf":
            zctrl = self.processor.controllers_dict.get(self.XF_SYMBOL)
            if not zctrl:
                return
            now = time.monotonic()
            if self.last_tap[0] == "xf" and now - self.last_tap[1] < self.DOUBLE_TAP:
                if zctrl.value_default is not None:
                    zctrl.set_value(zctrl.value_default, True)
                    self._update_bars()
                self.last_tap = (None, 0.0)
                return
            self.last_tap = ("xf", now)
            self.drag = "xf"
            self._set_xf_from_y(event.y)
        elif kind == "ctl":
            ctl = ref
            zctrl = ctl["zctrl"]
            self.rebind(zctrl.symbol)
            now = time.monotonic()
            if ctl["kind"] == "slider":
                if self.last_tap[0] is ctl and now - self.last_tap[1] < self.DOUBLE_TAP:
                    # Double tap: back to the default value
                    if zctrl.value_default is not None:
                        zctrl.set_value(zctrl.value_default, True)
                        self.update_control(ctl)
                    self.last_tap = (None, 0.0)
                    return
                self.last_tap = (ctl, now)
                self.drag = ctl
                self.set_from_x(ctl, event.x)
            elif ctl["kind"] == "toggle":
                zctrl.set_value(zctrl.value_min if self.rel(zctrl) > 0.5 else zctrl.value_max, True)
                self.update_control(ctl)
            elif ctl["kind"] == "choice":
                tx0, tx1 = ctl["track"]
                n = len(self.STYLE_LABELS)
                i = min(n - 1, max(0, int((event.x - tx0) / ((tx1 - tx0) / n))))
                zctrl.set_value(self.choice_value(zctrl, i, n), True)
                self.update_control(ctl)

    def _set_xf_from_y(self, y):
        g = self.xf_geom
        if not g:
            return
        rel = min(1.0, max(0.0, (g["y1"] - y) / (g["y1"] - g["y0"])))
        zctrl = self.processor.controllers_dict.get(self.XF_SYMBOL)
        if not zctrl:
            return
        # 127 steps so no CC is sent twice for the same value
        rel = round(rel * 127) / 127
        zctrl.set_value(zctrl.value_min + rel * (zctrl.value_max - zctrl.value_min), True)
        self._update_bars()

    def on_motion(self, event):
        ctl = self.drag
        if ctl is None:
            return
        if ctl == "xf":
            self._set_xf_from_y(event.y)
        elif isinstance(ctl, dict) and ctl["kind"] == "slider":
            self.set_from_x(ctl, event.x)

    def on_release(self, event):
        self.drag = None


# ------------------------------------------------------------------------------
