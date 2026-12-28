# Widget for Perfomix: specification

- Plugin: Perfomix <lv2://nobisoft.de/Perfomix> (Modulator Plugin)
- Widget: `zynthian_widget_performix` · UI URI `http://zynthian.org/plugins/zyngui/user/performix#performix` · user widget (lv2-widgets)
- Bundle: `/home/norbert/Zynthian/performix.zyngui/performix.zyngui.lv2`

## Data available (output control ports, ~30 Hz) — what the widget can show

| Symbol | Name | Range | Unit | Use in the widget |
|---|---|---|---|---|
| `buildup_position` | buildup position | 0.0 .. 1.0 |  | build-up meter (0–1 bar, bottom row) |
| `host_bpm` | Host BPM | 10.0 .. 400.0 |  | big BPM number (top row) |

## Controls (input control ports) — what the widget may change

| Symbol | Name | Range | Page | Use in the widget |
|---|---|---|---|---|
| `_00_cross_fader` | Crossfader | 0.0 .. 100.0 | Mixer | |
| `_01_cross_trigger` | Crossfade Trig | 0.0 .. 1.0 | Mixer | |
| `_02_bpm_host` | Auto Host BPM | 120.0 .. 120.0 | Tempo | |
| `_03_bpm_custom` | Manual BPM | 40.0 .. 480.0 | Tempo | |
| `_04_bpm_host_switch` | Sync Host BPM | 0.0 .. 1.0 | Tempo | HOST/MANUAL mode label (top row) |
| `_10_looper_onoff` | On Off | 0.0 .. 1.0 | Looper | |
| `_11_looper_measure_counter` | Measure Counter | 1.0 .. 16.0 | Looper | |
| `_12_looper_note_measure` | Note Measure | 0.0 .. 5.0 | Looper | |
| `_13_looper_beat_triplet` | Triplet division | 0.0 .. 1.0 | Looper | |
| `_20_buildup_style` | Style | 0.0 .. 4.0 | Build-up | build-up style label (bottom row) |
| `_21_buildup_length` | 1/4 note length | 1.0 .. 64.0 | Build-up | |
| `_23_buildup_amplitude` | Manual FX | 0.0 .. 100.0 | Mixer | |
| `_40_p_noise_amount` | Volume | 0.0 .. 100.0 | Pink Noise | |
| `_41_p_noise_minimum` | Freq Min | 20.0 .. 10000.0 | Pink Noise | |
| `_42_p_noise_maximum` | Freq Max | 30.0 .. 10000.0 | Pink Noise | |
| `_43_p_noise_raise_exponent` | Freq Mod Curve | 0.25 .. 4.0 | Pink Noise | |
| `_44_p_noise_max_freq_mod` | Freq Modulation | 0.0 .. 100.0 | Pink Noise | |
| `_45_p_noise_q` | Filter Q | 0.5 .. 4.0 | Pink Noise | |
| `_46_p_noise_FX_onoff` | to FX chain | 0.0 .. 1.0 | Pink Noise | |
| `_50_wavefold_amount` | Dry/Wet | 0.0 .. 100.0 | Wavefolder | |
| `_51_wavefold_folding_drive` | Drive | 1.0 .. 20.0 | Wavefolder | |
| `_52_wavefold_folding_minimum` | Folding Min | 0.0 .. 100.0 | Wavefolder | |
| `_53_wavefold_folding_maximum` | Folding Max | 0.0 .. 100.0 | Wavefolder | |
| `_54_wavefold_folding_exponent` | Folding Curve | 0.25 .. 4.0 | Wavefolder | |
| `_55_wavefold_folding_mod` | Folding Modulation | 0.0 .. 100.0 | Wavefolder | |
| `_60_distort_amount` | Wet/Dry | 0.0 .. 100.0 | Distortion | |
| `_61_distort_knee_minimum` | Knee Min | 0.0 .. 300.0 | Distortion | |
| `_62_distort_knee_maximum` | Knee Max | 0.0 .. 300.0 | Distortion | |
| `_63_distort_knee_exponent` | Knee Mod Curve | 0.25 .. 4.0 | Distortion | |
| `_64_distort_knee_mod` | Knee Modulation | 0.0 .. 100.0 | Distortion | |
| `_65_distort_bias_minimum` | Bias Min | 0.0 .. 0.10000000149011612 | Distortion | |
| `_66_distort_bias_maximum` | Bias Max | 0.0 .. 0.10000000149011612 | Distortion | |
| `_67_distort_bias_exponent` | Bias Mod Curve | 0.25 .. 4.0 | Distortion | |
| `_68_distort_bias_mod` | Bias Modulation | 0.0 .. 100.0 | Distortion | |
| `_70_freqshift_amount` | Wet/Dry | 0.0 .. 100.0 | FreqShift | |
| `_71_freqshift_minimum` | FreqShift Min | -1000.0 .. 1000.0 | FreqShift | |
| `_72_freqshift_maximum` | FreqShift Max | -1000.0 .. 1000.0 | FreqShift | |
| `_73_freqshift_exponent` | FreqShift Mod Curve | 0.25 .. 4.0 | FreqShift | |
| `_74_freqshift_mod` | FreqShift Modulation | 0.0 .. 100.0 | FreqShift | |
| `_90_st_stutter_amount` | Wet/Dry | 0.0 .. 1.0 | Stereo Stutter | |
| `_91_st_stutter_interval` | Interval | 0.0 .. 9.0 | Stereo Stutter | |
| `_92_st_stutter_hardness` | Hardness | 0.0 .. 100.0 | Stereo Stutter | |
| `_93_st_stutter_interval_modulation` | Modulation | 0.0 .. 1.0 | Stereo Stutter | |
| `_a0_stereo_switch_amount` | Wet/Dry | 0.0 .. 1.0 | Stereo Switcher | |
| `_a1_stereo_switch_interval` | Interval | 3.0 .. 10.0 | Stereo Switcher | |
| `_a2_stereo_switch_interval_modulation` | Modulation | 0.0 .. 1.0 | Stereo Switcher | |
| `_b0_stutter_amount` | Wet/Dry | 0.0 .. 1.0 | Stutter | |
| `_b1_stutter_interval` | Interval | 3.0 .. 9.0 | Stutter | |
| `_b2_stutter_length` | Length | 13.0 .. 90.0 | Stutter | |
| `_b3_stutter_hardness` | Hardness | 0.0 .. 100.0 | Stutter | |
| `_b4_stutter_interval_modulation` | Modulation | 0.0 .. 1.0 | Stutter | |
| `_c0_filter_amount_lp` | LP | 0.0 .. 100.0 | Filter Wet/Dry | |
| `_c1_lp_freq_min` | Freq Min | 40.0 .. 20000.0 | Low Pass | |
| `_c2_lp_freq_max` | Freq Max | 40.0 .. 20000.0 | Low Pass | |
| `_c3_lp_freq_exponent` | Freq Mod Curve | 0.25 .. 4.0 | Low Pass | |
| `_c4_lp_freq_mod` | Freq Modulation | 0.0 .. 100.0 | Low Pass | |
| `_c5_lp_q_min` | Q Min | 0.10000000149011612 .. 4.0 | Low Pass | |
| `_c6_lp_q_max` | Q Max | 0.10000000149011612 .. 4.0 | Low Pass | |
| `_c7_lp_q_exponent` | Q Mod Curve | 0.25 .. 4.0 | Low Pass | |
| `_c8_lp_q_mod` | Q Modulation | 0.0 .. 100.0 | Low Pass | |
| `_d0_filter_amount_hp` | HP | 0.0 .. 100.0 | Filter Wet/Dry | |
| `_d1_hp_freq_min` | Freq Min | 40.0 .. 20000.0 | High Pass | |
| `_d2_hp_freq_max` | Freq Max | 40.0 .. 20000.0 | High Pass | |
| `_d3_hp_freq_exponent` | Freq Mod Curve | 0.25 .. 4.0 | High Pass | |
| `_d4_hp_freq_mod` | Freq Modulation | 0.0 .. 100.0 | High Pass | |
| `_d5_hp_q_min` | Q Min | 0.10000000149011612 .. 4.0 | High Pass | |
| `_d6_hp_q_max` | Q Max | 0.10000000149011612 .. 4.0 | High Pass | |
| `_d7_hp_q_exponent` | Q Mod Curve | 0.25 .. 4.0 | High Pass | |
| `_d8_hp_q_mod` | Q Modulation | 0.0 .. 100.0 | High Pass | |
| `_e0_filter_amount_bp` | BP | 0.0 .. 100.0 | Filter Wet/Dry | |
| `_e1_bp_freq_min` | Freq Min | 40.0 .. 20000.0 | Band Pass | |
| `_e2_bp_freq_max` | Freq Max | 40.0 .. 20000.0 | Band Pass | |
| `_e3_bp_freq_exponent` | Freq Mod Curve | 0.25 .. 4.0 | Band Pass | |
| `_e4_bp_freq_mod` | Freq Modulation | 0.0 .. 100.0 | Band Pass | |
| `_e5_bp_q_min` | Q Min | 0.10000000149011612 .. 6.0 | Band Pass | |
| `_e6_bp_q_max` | Q Max | 0.10000000149011612 .. 6.0 | Band Pass | |
| `_e7_bp_q_exponent` | Q Mod Curve | 0.25 .. 4.0 | Band Pass | |
| `_e8_bp_q_mod` | Q Modulation | 0.0 .. 100.0 | Band Pass | |
| `_f0_filter_amount_notch` | Notch | 0.0 .. 100.0 | Filter Wet/Dry | |
| `_f1_notch_freq_min` | Freq Min | 40.0 .. 20000.0 | Notch | |
| `_f2_notch_freq_max` | Freq Max | 40.0 .. 20000.0 | Notch | |
| `_f3_notch_freq_exponent` | Freq Mod Curve | 0.25 .. 4.0 | Notch | |
| `_f4_notch_freq_mod` | Modulation | 0.0 .. 100.0 | Notch | |
| `_f5_notch_q_min` | Q Min | 0.10000000149011612 .. 4.0 | Notch | |
| `_f6_notch_q_max` | Q Max | 0.10000000149011612 .. 4.0 | Notch | |
| `_f7_notch_q_exponent` | Q Mod Curve | 0.25 .. 4.0 | Notch | |
| `_f8_notch_q_mod` | Q Modulation | 0.0 .. 100.0 | Notch | |
| `_g0_filter_amount_flanger` | Wet/Dry | 0.0 .. 100.0 | Flanger | |
| `_g1_flanger_freq_max` | Freq | 0.0 .. 10.0 | Flanger | |
| `_g2_flanger_freq_mod` | Freq Modulation | 0.0 .. 100.0 | Flanger | |
| `_g3_flanger_fback_max` | Feedback | 0.0 .. 100.0 | Flanger | |
| `_g4_flanger_fback_mod` | Feedback Modulation | 0.0 .. 100.0 | Flanger | |
| `_g5_flanger_intensity_max` | Intensity | 0.0 .. 100.0 | Flanger | |
| `_g6_flanger_intensity_mod` | Intensity Modulation | 0.0 .. 100.0 | Flanger | |
| `_h0_filter_amount_phaser` | Wet/Dry | 0.0 .. 100.0 | Phaser | |
| `_h1_phaser_freq` | Freq | 0.10000000149011612 .. 10.0 | Phaser | |
| `_h2_phaser_freq_mod` | Freq Modulation | 0.0 .. 100.0 | Phaser | |
| `_h3_phaser_mod_inv` | Mod Inversion | 0.0 .. 1.0 | Phaser | |
| `_i0_pingpong_amount_min` | Wet/Dry Min | 0.0 .. 100.0 | PingPongDelay | |
| `_i1_pingpong_amount_max` | Wet/Dry Max | 0.0 .. 100.0 | PingPongDelay | |
| `_i2_pingpong_amount_exponent` | Wet/Dry Curve | 0.25 .. 4.0 | PingPongDelay | |
| `_i3_pingpong_amount_mod` | Wet/Dry Modulation | 0.0 .. 100.0 | PingPongDelay | |
| `_i4_pingpong_feedback_min` | Feedback Min | 0.0 .. 100.0 | PingPongDelay | |
| `_i5_pingpong_feedback_max` | Feedback Max | 0.0 .. 100.0 | PingPongDelay | |
| `_i6_pingpong_feedback_exponent` | Feedback Curve | 0.25 .. 4.0 | PingPongDelay | |
| `_i7_pingpong_feedback_mod` | Feedback Modulation | 0.0 .. 100.0 | PingPongDelay | |
| `_i8_pingpong_delay_triplet` | Triplett | 0.0 .. 1.0 | PingPongDelay | |
| `_i9_pingpong_delay_synced_partial` | Division | 0.0 .. 5.0 | PingPongDelay | |
| `_ia_pingpong_ping` | Ping Delay | 1.0 .. 8.0 | PingPongDelay | |
| `_ib_pingpong_pong` | Pong Delay | 1.0 .. 8.0 | PingPongDelay | |
| `_ic_pingpong_on_buildup_reset` | Reset On Start | 0.0 .. 1.0 | PingPongDelay | |
| `_k0_reverb_amount` | Wet/Dry | 0.0 .. 100.0 | Reverb | |
| `_k1_reverb_amount_mod` | Wet/Dry Modulation | 0.0 .. 100.0 | Reverb | |
| `_k2_reverb_feedback` | Feedback | 0.0 .. 100.0 | Reverb | |
| `_k3_reverb_damp` | Damping | 0.0 .. 100.0 | Reverb | |
| `_k4_reverb_lowcut` | Low Cut | 5.0 .. 25000.0 | Reverb | |
| `_k5_reverb_highcut` | High Cut | 5.0 .. 25000.0 | Reverb | |
| `_k6_reverb_crossfreq` | Cross Freq | 0.0 .. 25000.0 | Reverb | |
| `_k7_reverb_predelay` | Predelay | 0.0 .. 2800.0 | Reverb | |

## Widget design
Half-height status widget (takes 2 of the 4 control-area rows on V5/Z2; the list of pages stays visible above it). Read-only: it does **not** consume knobs or switches — the 4 controller knobs keep driving the current page's controls as usual. The widget just shows the key performance state at a glance.

- **Top row — Tempo.** Big BPM number on the left (from `host_bpm`, shown as an integer) and the sync mode on the right: `HOST` when `_04_bpm_host_switch` is ON, `MANUAL` when OFF.
- **Bottom row — Build-up.** A horizontal 0–1 meter filling left→right (from `buildup_position`) with the current build-up style label on the right (`_20_buildup_style` scale point: `up+hold`, `up repeat`, `updown`, `up+off`, `manual`).

Colours (all from `zynthian_gui_config`): background `color_bg`; meter track `color_panel_bg`; meter fill and `HOST` `color_hl`; `MANUAL` `color_ml`; text `color_panel_tx`.

Fullscreen: layout is computed purely from `self.width`/`self.height` in `on_size()` (no dependence on the sidebar or `self.wide`). Everything fits at every size — verified headless down to V4 320×240 and all `-full` variants.

Zero idle cost: canvas items are created once in `__init__`; `refresh_gui()` only redraws the item(s) whose value actually changed since the last ~32 ms tick (BPM text, mode label, meter fraction, style label are tracked separately). No per-tick `create_*`/`delete()`, no images, no threads.

## Help page
Contents of `zynthian_widget_performix.html` (plain fragment; zynthian adds the help stylesheet):
- **What it shows** — a half-height status panel: current tempo (BPM + HOST/MANUAL) and build-up progress (0–1 meter + style).
- **How to read each row** — top = tempo, green `HOST` means synced to the host BPM, amber `MANUAL` means using the manual BPM; bottom = how far along the current build-up is, with its style name.
- **Input note** — this widget only *shows* state; change values with the 4 controller knobs / control pages as usual (it does not intercept them).

## Open questions
(none)
