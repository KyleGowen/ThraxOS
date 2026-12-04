---
name: set-smx-colors
description: Change and verify StepManiaX solid panel press colors or underglow using SMXConfig. Use for per-arrow or whole-pad color changes. Route animated idle or pressed effects to manage-smx-animations.
---

# Set StepManiaX Colors

Use the live StepManiaX context in `docs/context/stepmaniax.md` and the [host guide](../../../docs/skills/set-smx-colors.md). Confirm the USB pad, the selected controller in SMXConfig, its build, and the requested panels before a write. A request to apply specific colors authorizes that lighting change. Resolve ambiguous targets and obtain approval before switching a user's pressed animation mode or changing sensors, calibration, or firmware.

## Apply the requested colors

1. Record the current lighting mode and look at ITGMania's live state. Use SMXConfig's **Advanced → Export** to save the selected pad's baseline `.smxcfg` under an ignored local directory. If changing underglow, also record its currently selected hue and swatch. The legacy export omits underglow and animations.
2. Use **Settings → Panel colors** for solid press feedback. A panel's step color lights its entire LED grid during a press. The separate bar is the underglow. On Gen4 with the verified legacy build, the hardware idle GIF also plays in Panel Colors mode. If the UI shows GIF animations in use, confirm any switch that would replace the user's pressed effect.
3. For hue adjustments, select the intended swatch first, then drag the slider and read back the hue. **Set all panels to this color** changes all nine press colors and leaves underglow separate. For an exact RGB target or multiple named panels on build `2020-04-03-01`, use `scripts/smx_colors.py prepare` with a fresh baseline, then **Advanced → Import** the compact color-only preset. This build reads JSON `false` as `true`. The preset omits view flags and sensor fields, so the legacy importer defaults Advanced view on and the inner/outer view flags off. Use this method only when both inner/outer options were false in the baseline. Restore the original **Sensitivity → Advanced view** checkbox immediately. For other builds or baselines, use their verified color controls or establish a safe build-specific import path before writing.
4. Export again and use `scripts/smx_colors.py verify` with the same panel assignments. Verify underglow separately in the UI, and compare the saved idle GIF hash if present. If unrelated fields changed, restore the prior state and verify again. Keep the baseline locally. If reverting press colors through the legacy importer, build another color-only preset from the current export using the saved prior colors. Avoid full-config import for color rollback.

Report the color or quantized readback and which panels were changed. Remote app verification shows the configuration state. Ask for a physical press check only when confirmation of visible behavior matters or a reported mismatch needs diagnosis.
