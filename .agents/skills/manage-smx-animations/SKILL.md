---
name: manage-smx-animations
description: Create, preview, recolor, validate, install, back up, or restore StepManiaX idle and pressed GIF animations using SMXConfig. Use for timed LED effects, centered starbursts, and animated pad presets. Route solid press colors and underglow to set-smx-colors.
---

# Manage StepManiaX Animations

Read the [host guide](../../../docs/skills/manage-smx-animations.md) for storage paths, the supported LED layout, and version-specific behavior. Check the connected pad, active mode, installed SMXConfig build, and requested idle or pressed slot. For a preview or file-only task, keep the pad untouched. Apply a verified animation when authorized for that slot. Confirm any replacement when exact rollback is unavailable and the user has yet to accept that loss.

## Design, preview, or recolor

- Start from an existing GIF if available. An exact recolor can retain the GIF's movement, timing, transparency, and hardware loop marker. A video-derived recreation is approximate. Keep source videos and screenshots local.
- Run `python scripts/smx_animation.py validate <file.gif>` before loading an animation. Select `23×24` for the full 25-LED layout of the verified Gen4 pad. Use `14×15` for the older 16-LED layout. The validator checks up to 32 frames and 15 opaque colors per panel over the loop. Compare original and candidate timing and visually inspect any recolor.
- The `recolor` command tints brighter pure-blue LEDs on named panels and retains the darker base. It verifies the exported frames and timing on decoding. Use the bundled [blue with pink highlights](assets/blue-idle-pink-arrows.gif) and [all-blue loop](assets/all-blue-idle.gif) as the first idle presets.
- When the user requests centered bursts or a clearer replacement for an indistinct shape, use `scripts/smx_starburst.py` on the 25-LED layout. The ring starts at each panel's center LED and advances by distance through the physical LED lattice. Its default repeats the owner-tested dark-blue base, pink cardinal pulses, and blue diagonal and center pulses. Generate the optional enlarged preview from the decoded device GIF to review the center, intermediate rings, and edge fade before any upload. Change the geometry independently of press colors and underglow.

## Install or restore

1. Record the selected pad and current **Panel colors** or **GIF animations** mode. Back up and hash any existing idle and pressed GIFs for that pad before uploading. The `.smxcfg` settings export is separate. In the verified legacy build, an absent local GIF may mean the pad is running a hardware animation with no available export. The app's bundled fallback can differ from that animation.
2. Select **Settings → GIF animations → Load idle GIF** or **Load pressed GIF**, and choose the exact local file. Wait for **Storing animations on pad** to finish on upload-capable firmware. If the app takes over playback instead, explain that SMXConfig needs to stay running. Check the saved file matches the intended hash and check the other slot's local file when it exists. Legacy uploads can transmit both loaded slots, so account for the companion animation before approving a write.
3. For an idle-only update on Gen4, restore the prior pressed mode, typically **Panel colors** to retain full-panel solid press feedback. For a requested pressed GIF, keep the mode that enables it. Verify the final mode and any preserved colors in the app, then distinguish app upload/readback evidence from physical playback.
4. Restore a known-good GIF through the same verified slot and put the prior mode back. Keep the backed-up assets local unless explicitly approved as portable presets.
