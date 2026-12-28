# -*- coding: utf-8 -*-
# ******************************************************************************
# ZYNTHIAN PROJECT: Zynthian widget for "Perfomix"
#
# Plugin: <lv2://nobisoft.de/Perfomix>
# Declared as a zyngui:widget LV2 UI (see the bundle's manifest.ttl).
#
# Half-height status widget (design A):
#   top    - tempo readout: big BPM number + HOST/MANUAL mode
#            (host_bpm output port; mode from _04_bpm_host_switch control)
#   bottom - build-up meter: 0..1 bar + style label
#            (buildup_position output port; label from _20_buildup_style control)
#
# Data: LV2 output control ports ("monitors"), polled ~30 times/s while shown:
#   self.monitors[symbol] -> float
# Controls: self.processor.controllers_dict[symbol] (zctrl: .value, .set_value(v, True), .nudge(n))
#
# Zero idle cost: canvas items are created once; refresh_gui() only touches the
# items whose value actually changed since the last tick.
#
# Copyright (C) 2026 Zynthian
# License: GPL-3.0-or-later
# ******************************************************************************

import tkinter

from zyngui import zynthian_gui_config
from zyngui import zynthian_widget_base

# _20_buildup_style is an integer enumeration 0..4; index -> scale-point label
BUILDUP_STYLES = ('up+hold', 'up repeat', 'updown', 'up+off', 'manual')


class zynthian_widget_performix(zynthian_widget_base.zynthian_widget_base):

    def __init__(self, parent):
        super().__init__(parent)
        # Half-height widget: the list of pages stays visible above it
        self.rows = max(1, self.rows // 2)
        self.widget_canvas = tkinter.Canvas(self, highlightthickness=0, relief='flat',
                                            bg=zynthian_gui_config.color_bg)
        self.widget_canvas.grid(sticky='news')

        tx = zynthian_gui_config.color_panel_tx
        # Top row: big BPM number (left) + HOST/MANUAL mode (right)
        self.bpm_text = self.widget_canvas.create_text(0, 0, anchor=tkinter.W, text='', fill=tx)
        self.mode_text = self.widget_canvas.create_text(0, 0, anchor=tkinter.E, text='', fill=tx)
        # Bottom row: build-up bar (background + fill) + style label (right)
        self.bar_bg = self.widget_canvas.create_rectangle(0, 0, 0, 0,
                                                          fill=zynthian_gui_config.color_panel_bg, width=0)
        self.bar_fill = self.widget_canvas.create_rectangle(0, 0, 0, 0,
                                                            fill=zynthian_gui_config.color_hl, width=0)
        self.style_text = self.widget_canvas.create_text(0, 0, anchor=tkinter.E, text='', fill=tx)

        # Last drawn values; refresh_gui() only redraws what changed (zero idle cost)
        self.last = {'bpm': None, 'mode': None, 'frac': None, 'style': None}

    def on_size(self, event):
        if not super().on_size(event):
            return
        w, h = self.width, self.height
        split = int(h * 0.56)          # top band (BPM) vs bottom band (build-up)
        margin = max(10, int(w * 0.03))

        # --- Top row: BPM big number + mode ---
        bpm_cy = split // 2
        self.bpm_fs = max(24, int(h * 0.44))
        self.mode_fs = max(11, int(h * 0.18))
        self.widget_canvas.coords(self.bpm_text, margin, bpm_cy)
        self.widget_canvas.itemconfigure(self.bpm_text,
                                         font=(zynthian_gui_config.font_family, self.bpm_fs))
        self.widget_canvas.coords(self.mode_text, w - margin, bpm_cy)
        self.widget_canvas.itemconfigure(self.mode_text,
                                         font=(zynthian_gui_config.font_family, self.mode_fs))

        # --- Bottom row: build-up bar + style label ---
        band_h = h - split
        bar_top = split + int(band_h * 0.24)
        bar_bot = h - int(band_h * 0.24)
        bar_cy = (bar_top + bar_bot) // 2
        style_w = int(w * 0.30)        # reserve room for the style label on the right
        bar_x1 = max(margin + 20, w - margin - style_w)
        self.widget_canvas.coords(self.bar_bg, margin, bar_top, bar_x1, bar_bot)
        self.widget_canvas.coords(self.bar_fill, margin, bar_top, margin, bar_bot)
        self.style_fs = max(11, int(band_h * 0.36))
        self.widget_canvas.coords(self.style_text, w - margin, bar_cy)
        self.widget_canvas.itemconfigure(self.style_text,
                                         font=(zynthian_gui_config.font_family, self.style_fs))
        # Redraw everything with the new geometry
        self.last = {'bpm': None, 'mode': None, 'frac': None, 'style': None}

    def _get_mode(self):
        """'HOST' when synced to host BPM (_04_bpm_host_switch == 1), else 'MANUAL'."""
        try:
            z = self.processor.controllers_dict.get('_04_bpm_host_switch')
            if z is not None:
                return 'HOST' if z.value >= 0.5 else 'MANUAL'
        except Exception:
            pass
        return 'HOST'

    def _get_style_label(self):
        """Scale-point label for the current build-up style (_20_buildup_style)."""
        try:
            z = self.processor.controllers_dict.get('_20_buildup_style')
            if z is not None:
                i = int(round(z.value))
                if 0 <= i < len(BUILDUP_STYLES):
                    return BUILDUP_STYLES[i]
        except Exception:
            pass
        return ''

    def refresh_gui(self):
        # Called ~every 32 ms while shown, after self.monitors was refreshed.
        if not self.monitors:
            return

        # --- BPM + mode (top) ---
        bpm = self.monitors.get('host_bpm')
        bpm_txt = str(int(round(bpm))) if bpm is not None else ''
        mode = self._get_mode()
        if bpm_txt != self.last['bpm'] or mode != self.last['mode']:
            self.last['bpm'] = bpm_txt
            self.last['mode'] = mode
            self.widget_canvas.itemconfigure(self.bpm_text, text=bpm_txt)
            self.widget_canvas.itemconfigure(self.mode_text, text=mode,
                                             fill=zynthian_gui_config.color_hl if mode == 'HOST'
                                             else zynthian_gui_config.color_ml)

        # --- Build-up bar (bottom) ---
        pos = self.monitors.get('buildup_position')
        frac = round(min(1.0, max(0.0, pos)), 3) if pos is not None else 0.0
        if frac != self.last['frac']:
            self.last['frac'] = frac
            x0, y0, x1, y1 = self.widget_canvas.coords(self.bar_bg)
            self.widget_canvas.coords(self.bar_fill, x0, y0, x0 + frac * (x1 - x0), y1)

        # --- Style label (bottom right) ---
        style = self._get_style_label()
        if style != self.last['style']:
            self.last['style'] = style
            self.widget_canvas.itemconfigure(self.style_text, text=style)
