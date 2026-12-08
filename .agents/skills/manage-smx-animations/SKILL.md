---
name: manage-smx-animations
description: Create, preview, validate, and install StepManiaX idle or pressed GIFs from PowerShell. Use for recolors, centered starbursts, and restoring saved animation presets with optional underglow. Route standalone solid color changes to set-smx-colors.
---

# Manage StepManiaX Animations

Read the [host guide](../../../docs/skills/manage-smx-animations.md) for commands, preset paths, the LED layout, and supported SDK build. Preview and validate offline. For an authorized install or restore, use the command line by default. If the terminal path is blocked, report the reason before using desktop controls and use them only when the owner explicitly requests that fallback.

## Design, preview, or recolor

- Start from an existing GIF if available. An exact recolor can retain the GIF's movement, timing, transparency, and hardware loop marker. A video-derived recreation is approximate. Keep source videos and screenshots local.
- Run `python scripts/smx_animation.py validate <file.gif>` before loading an animation. Use `23×24` for the verified Gen4 25-LED layout and `14×15` for the older 16-LED layout. The validator rejects interlacing in every frame and checks up to 32 frames and 15 opaque colors per panel over the loop. Legacy SMXConfig reads the rows of interlaced frames out of order.
- Use `python scripts/smx_animation.py preview <device.gif> <preview.gif> --rotate-180` for Thraximundar's owner-facing view. The shared renderer shows the physical gaps and verifies the decoded LED colors, displayed timing, and loop. Choose the preview rotation from the destination pad's viewing direction when migrating the skill.
- Keep the owner-approved GIF when restoring a warm preset. For Large Flame, all 15 palette entries on each panel use warm or off values to avoid the legacy uploader's white fill for unused slots.
- The `recolor` command tints brighter pure-blue LEDs on named panels and retains the darker base. It verifies the exported frames and timing on decoding. Use the bundled [blue with pink highlights](assets/blue-idle-pink-arrows.gif) and [all-blue loop](assets/all-blue-idle.gif) as the first idle presets.
- When the user requests centered bursts or a clearer replacement for an indistinct shape, use `scripts/smx_starburst.py` on the 25-LED layout. The ring starts at each panel's center LED and advances by distance through the physical LED lattice. Its default repeats the owner-tested dark-blue base, pink cardinal pulses, and blue diagonal and center pulses. Its `--preview` option uses the shared renderer. Review the center, intermediate rings, and edge fade before any upload.

## Install or restore

1. Select the intended pad and slot. For a named preset, use its saved GIF and recorded SHA-256. A similar bundled animation may differ. Check the preset manifest for underglow and press settings. Include a saved underglow color only for a lighting-preset restore or when requested explicitly.
2. Run `scripts/Set-SmxAnimation.ps1 -Action Install -Pad <1 or 2> -Slot Idle -Gif <file>` from 32-bit Windows PowerShell. Use `-Slot Pressed` for a pressed GIF. The command validates the GIF, checks the pad and game state, backs up the cache and live configuration, and waits for the vendor DLL to complete the upload. Use `-AllowMissingRollback` only after the owner accepts replacing an animation without a recoverable original. SMXConfig can stay open on the verified host. Avoid concurrent changes in its UI.
3. Keep the existing press mode for idle effects. A pressed GIF enables GIF Animations mode. For a restore with an explicitly recorded prior mode, use `-PlaybackMode PanelColors` or `-PlaybackMode GifAnimations`. The command verifies the resulting configuration from a fresh SDK connection and checks both cached slot hashes. For a partial failure, use the saved files and the reported upload stage to plan recovery. The owner's view on the physical pad verifies playback.
