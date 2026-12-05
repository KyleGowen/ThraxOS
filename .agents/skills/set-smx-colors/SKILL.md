---
name: set-smx-colors
description: Change and verify StepManiaX solid panel press colors or underglow using SMXConfig. Use for per-arrow or whole-pad color changes. Route animated idle or pressed effects to manage-smx-animations.
---

# Set StepManiaX Colors

Use the live StepManiaX context in `docs/context/stepmaniax.md` and the [host guide](../../../docs/skills/set-smx-colors.md). Confirm the USB pad, the selected controller in SMXConfig, its build, and the requested panels before a write. A request to apply specific colors authorizes that lighting change. Resolve ambiguous targets and obtain approval before switching a user's pressed animation mode or changing sensors, calibration, or firmware.

## Tune hue and brightness

- For a dimmer version of a color the user likes, scale its current RGB channels by the same factor. For a richer or bluer shade at similar brightness, adjust the channel balance in small steps and keep the peak channel level at or below the previous value. RGB levels and screen previews cannot establish perceived brightness on the pad.
- Treat colors sampled from artwork as starting points. If the user reports a mismatch, use their in-room observation to guide the next adjustment. For press colors, compare the whole panel during a held press against a known unchanged panel. A photo taken during the idle loop can show the animation palette instead.

## Apply the requested colors

1. Record the current lighting mode and look at ITGMania's live state. Use SMXConfig's **Advanced → Export** to save the selected pad's baseline `.smxcfg` under an ignored local directory. Keep the first baseline for rollback. During consecutive tweaks, reuse the latest verified post-change export as the next baseline if the same pad is still selected in the same SMXConfig session and no intervening settings changes or connection interruptions occurred. Export again if that continuity is uncertain. If changing underglow, also record its current hue and swatch because the legacy export omits it and the animations.
2. Use **Settings → Panel colors** for solid press feedback. A panel's step color lights its entire LED grid during a press. The separate bar is the underglow. On Gen4 with the verified legacy build, the hardware idle GIF also plays in Panel Colors mode. If the UI shows GIF animations in use, confirm any switch that would replace the user's pressed effect.
3. For hue adjustments, select the intended swatch first, then drag the slider and read back the hue. **Set all panels to this color** changes all nine press colors and leaves underglow separate. For an exact RGB target or multiple named panels on build `2020-04-03-01`, use `scripts/smx_colors.py prepare` with the verified baseline from step 1, then **Advanced → Import** the compact color-only preset. This build reads JSON `false` as `true`. The preset omits view flags and sensor fields, so the legacy importer defaults Advanced view on and the inner/outer view flags off. Use this method only when both inner/outer options were false in the baseline. Restore the original **Sensitivity → Advanced view** checkbox immediately. For other builds or baselines, use their verified color controls or establish a safe build-specific import path before writing.
4. After every write, export the result and use `scripts/smx_colors.py verify` with the same panel assignments. Verify underglow separately in the UI, and compare the saved idle GIF hash if present. If unrelated fields changed, restore the prior state and verify again. For rollback, build a color-only preset from the current export using the colors in the saved pre-change export.

Report the color or quantized readback and which panels were changed. Remote app verification shows the configuration state. Ask for a physical press check only when confirmation of visible behavior matters or a reported mismatch needs diagnosis.
