# StepManiaX stage context

Observed locally and researched on 2026-07-31; stage generation identified from new physical evidence on 2026-08-01.

## Connected hardware

- Windows reports a connected USB device with bus description `StepManiaX`.
- Non-unique USB vendor/product ID: `VID_2341&PID_8037`.
- Interfaces include HID game-controller/input and a USB serial interface on COM3.
- StepManiaX Platform software is installed.
- Legacy `SMXConfig.exe` and `SMX.dll` dated 2020-04-03 are installed at `C:\Games\SMXConfig`.
- The owner-provided Settings screenshot reports `Connected: P2` and `SMXConfig version 2020-04-03-01`.
- The screen offers High, Medium, and Low panel sensitivity, calls Medium recommended, and shows a 3x3 panel-color layout. It does not visibly identify which sensitivity is active.
- Local SMXConfig metadata reports application version 1.0.0.0, and its only discovered per-user setting is launch-on-startup enabled.

Owner-provided photos identify this as a **Generation 4 StepManiaX stage** with high confidence. The visible 25-LED matrices establish Gen4 or newer, while its Micro-USB/no-barrel-input connector arrangement matches the official Gen4 wiring diagram rather than Gen5's USB-C and external barrel-power input. The stage is labeled/configured as P2 and has all nine square acrylic panels installed. The factory serial label was visible but is intentionally not recorded.

Sanitized copies of the three photographs are retained under [`docs/evidence/stepmaniax-stage`](../evidence/stepmaniax-stage/README.md). Phone metadata was removed, and the factory serial number in the model-label photograph was redacted before publication.

The firmware revision, selected sensitivity, and enabled sensor mask remain unconfirmed. Illuminated corner panels prove lighting is installed but do not by themselves prove that pressure sensors are installed and enabled in those corners. Do not infer firmware or sensor enablement from the shared Arduino vendor/product identifier.

## Current idle lighting

On December 7, 2026, the owner requested a return to [Large Flame](#saved-large-flame-preset) after the terminal test with Blue Outrun Starburst. The 32-bit StepManiaX SDK reported the P2 idle upload complete. The cached idle GIF matched the saved Flame by SHA-256, and a fresh SDK session read back the original Large Flame configuration byte for byte, including red underglow and Panel Colors mode. SMXConfig stayed open during the restore. Physical playback awaits owner verification.

Follow the [PowerShell workflow](../skills/manage-smx-animations.md#install-or-restore-from-powershell) for future authorized animation changes.

## Large Flame tuning

On December 7, 2026, the owner approved the narrower full-pad Candle on the physical stage and reported occasional bright white LEDs on the right. The GIF pixels contained warm colors. The legacy upload code initializes unused palette slots to white, so the revised GIF fills all 15 slots on each panel with warm or off values. The loop retains 32 frames over 5.6 seconds. SMXConfig confirmed the P2 upload, and the stage is in **Panel Colors** mode. The approved animation and its settings were saved as [large flame](#saved-large-flame-preset).

## Saved large flame preset

The owner named this nighttime P2 lighting preset **large flame** on December 7, 2026, and selected pure red underglow (`#FF0000`). Its local folder is `%APPDATA%\StepManiaX\Presets\large flame`. It contains the byte-verified idle GIF `large flame.gif`, the SMXConfig export `large flame.smxcfg`, and `preset.json` with the hashes, press colors, underglow, and **Panel Colors** mode. For a lighting-only restore, load the GIF into the idle slot, then verify the mode, press colors, and underglow against the manifest. The settings export can serve as a readback reference when preparing a color-only preset.

After the owner approved the physical look, the GIF, settings export, manifest, and restore instructions were bundled into `%APPDATA%\StepManiaX\Presets\large flame.zip`. Each archive entry matched its source file byte for byte.

## Earlier hood and mask preset

The original red hood and light mask blink and wink in a 2,880 ms GIF loop confined to the center panel. The GIF is stored locally at `.tmp/smx-hooded-mask/hooded-mask-idle.gif`.

## Earlier Mario running presets

On December 4, 2026, the owner asked to adapt a three-frame Mario running GIF as the P2 idle loop. The owner found the full-pad version hard to recognize and suggested using only the lower-right four panels. That version uses Center, Right, Down, and Down-Right as viewed in the owner's stage photo. The upper-right cluster holds most of the hat and face, and the horizontal gap falls near the neck. It retains the source colors and 80 ms GIF delays, with the LEDs off outside the sprite. The owner found both versions hard to recognize in person. The four-panel GIF is at `.tmp/smx-running/four-panels/running-idle.gif`, and the full-pad version is at `.tmp/smx-running/running-idle.gif`.

## Earlier eggplant preset

On December 4, 2026, the owner requested one static eggplant emoji across all nine panels, with the LEDs off outside the shape. The owner's photo showed scrambled rows. The legacy GIF decoder ignores interlacing, so the GIF was re-encoded with interlacing disabled. The photo also showed that the imported raster needs a 180° rotation for the owner's view. SMXConfig completed the corrected idle-slot upload on P2 and saved the verified GIF. The stage is in **Panel Colors** mode for solid press feedback. The corrected GIF is kept locally at `.tmp/smx-eggplant/revision-2/eggplant-idle-stage.gif`, and the starburst rollback is at `.tmp/smx-eggplant/before-idle.gif`. [Legacy GIF decoder](https://github.com/steprevolution/stepmaniax-sdk/blob/2020-04-03-01/sdk/Windows/SMXGif.cpp#L402-L488)

## Approved outrun lighting

The owner approved this setup on December 4, 2026. The Gen4 stage is in **Panel Colors** mode with **Light all panels** enabled. The idle GIF handles the moving effect, and a press lights the full panel in its stored step color.

| Lighting | Panels | Setting |
| --- | --- | --- |
| Press | Up and Down | Deep purple `#1A0042`, chosen to keep the flash subdued during play |
| Press | Left and Right | Pink `#CE2371` |
| Stored press color | Diagonals and center | Blue `#0000FF` |
| Underglow | Stage | Blue `#0000FF` |
| Idle animation | All nine panels | Center-out starbursts on a dark-blue base, with pink pulses on the four arrows and blue pulses on the diagonals and center |

The press colors are SMXConfig readback values. The [color skill guide](../skills/set-smx-colors.md) covers restoring them from the selected pad's baseline. The default command in the [animation skill guide](../skills/manage-smx-animations.md) reproduces the installed 1,580 ms idle loop. The local `released.gif` matched generator output at SHA-256 `AD6B88EFEB2625DFA048160FA2B3381858A89E8F95879B3B280C07E470C6D0C1`.

## Capabilities and maintenance

The official SDK supports regular HID input and direct platform access. It can query up to two controllers, read input state and configuration, control lights, and request test data. A platform may expose up to nine panels, with four sensors per panel. The official guidance recommends using SMXConfig for normal configuration.

The photographed Gen4 platform uses the Gen4+ architecture documented by Step Revolution: software sensitivity adjustment, configurable lighting, up to nine panels, four sensors per input panel, Micro-USB data, integrated standalone AC power, dimensions of roughly 35 x 47 x 7 inches, and weight around 200-220 lb. Dimensions and weight are official family specifications rather than measurements of this unit. Gen5 differs visibly through USB-C data and an additional external barrel-power input.

References:

- [Official StepManiaX SDK](https://steprevolution.github.io/stepmaniax-sdk/)
- [Official StepManiaX support and diagnostics](https://stepmaniax.com/support/)
- [Current fifth-generation stage specifications](https://shop.steprevolution.com/products/stepmaniax-stage-5th-generation)
- [Official stage manuals](https://stepmaniax.com/support/)

## Safety

- Never alter sensitivity, calibration, firmware, or lighting configuration without reading the current state and obtaining approval.
- Treat misfires as a diagnostic problem: inspect sensor values and physical alignment before applying software changes.
- Do not apply physical modifications based only on agent inference.
