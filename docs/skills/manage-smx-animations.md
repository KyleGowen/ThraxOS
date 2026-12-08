# Manage StepManiaX Animations

The [skill](../../.agents/skills/manage-smx-animations/SKILL.md) manages the two LED GIF slots from PowerShell. It can restore underglow bundled with an animation preset. For standalone solid color changes, use [Set StepManiaX Colors](set-smx-colors.md).

## Dependencies and migration

Copy the skill directory, including `scripts/` and `assets/`, to a Windows host with the manufacturer's SMXConfig package. The terminal command uses 32-bit Windows PowerShell, the vendor's 32-bit `SMX.dll` build `2020-04-03-01`, and the GIF validator's Python 3 and Pillow. Pass `-SdkDll` if the package is installed outside `C:\Games\SMXConfig`, and `-PythonExe` if the Python with Pillow is outside PATH. Confirm the destination pad's player number and LED layout. Live commands require firmware 5 or newer on this SDK path. Idle uploads were verified on the Gen4 P2 with firmware 5, including while SMXConfig was open. The pressed upload path and locked-desktop operation still need live verification. [Vendor animation API](https://github.com/steprevolution/stepmaniax-sdk/blob/2020-04-03-01/sdk/Windows/SMXPanelAnimation.h#L35-L50)

The legacy app saves imported files to `%APPDATA%\StepManiaX\Animations\Pad1` or `Pad2` as `released.gif` and `pressed.gif`. The command keeps that cache in sync with completed uploads. Copy any personal presets to the destination host separately and verify the saved GIF hash and preset values there. An on-pad animation can exist without a local copy. The app's bundled factory GIF can differ from it. [Legacy settings and animation source](https://github.com/steprevolution/stepmaniax-sdk/blob/2020-04-03-01/smx-config/Helpers.cs)

## Install or restore from PowerShell

Run from the ThraxOS checkout. `Validate` checks the GIF and prepares the upload in memory without opening the device. `Status` connects for a read-only check. This example restores the saved Large Flame package on P2.

```powershell
$ps32 = Join-Path $env:WINDIR 'SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
$cli = '.agents/skills/manage-smx-animations/scripts/Set-SmxAnimation.ps1'
$powershellArgs = @('-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'RemoteSigned', '-File', $cli)
$preset = Join-Path $env:APPDATA 'StepManiaX\Presets\large flame'
$manifest = Get-Content -LiteralPath (Join-Path $preset 'preset.json') -Raw | ConvertFrom-Json
$gif = Join-Path $preset $manifest.idle.file

& $ps32 @powershellArgs -Action Validate -Pad 2 -Slot Idle -Gif $gif -ExpectedSha256 $manifest.idle.sha256
& $ps32 @powershellArgs -Action Status -Pad 2
# Run after the owner asks to restore this preset.
& $ps32 @powershellArgs -Action Install -Pad 2 -Slot Idle -Gif $gif `
    -ExpectedSha256 $manifest.idle.sha256 -Underglow $manifest.underglow -PlaybackMode PanelColors
```

For an idle-only animation, omit `-Underglow` and `-PlaybackMode` to preserve the current values. Use `-Slot Pressed` to upload the pressed GIF and enable GIF Animations mode. Check any press palette in a preset manifest separately. The legacy `.smxcfg` export excludes the animation and underglow. The saved Blue Outrun Starburst and Large Flame used the same press palette. See the [host's approved presets](../context/stepmaniax.md#approved-outrun-lighting) for the exact Starburst hash and generation details.

Close ITGMania or StepMania before a live command and avoid using SMXConfig's controls during upload. The installer backs up both available cached GIFs, the exact candidate, and the live configuration under `%LOCALAPPDATA%\StepManiaX\AnimationBackups` or `-BackupRoot`. If the original slot has no recoverable GIF, use `-AllowMissingRollback` only with the owner's acceptance. To roll back, install the backup GIF into the same slot and supply the original underglow or `-PlaybackMode` if the operation changed either.

The CLI waits for upload completion, checks for device disconnects, updates the local GIF cache, and compares the settings from a fresh USB connection. A progress callback can finish when the SDK drains its queue on disconnect, so the command also checks device identity and SDK errors during upload. Configuration readback verifies settings and file hashes verify the local cache. The owner can confirm the animation and perceived brightness on the pad. If the command stops after starting an upload, read the reported phase and use the backup before retrying. If terminal access is unavailable, report the blocker before switching to SMXConfig's desktop controls.

## Presets and helper

- `assets/blue-idle-pink-arrows.gif` and `assets/all-blue-idle.gif` are portable example loops. Each uses 24 frames at `23×24` and totals 1,580 ms in the GIF. Restore the named Blue Outrun Starburst from its exact saved GIF or the hash-matching Starburst generator output. The owner video remains local.
- The small raster maps LEDs directly. In 25-LED mode, each panel uses a staggered grid in a 7×7 region with an 8-pixel panel stride. The 16-LED layout uses a 4×4 region and a 5-pixel stride. The bottom-left pixel is the hardware loop marker, separate from panel pixels. [Legacy LED mapping and timing source](https://github.com/steprevolution/stepmaniax-sdk/blob/2020-04-03-01/sdk/Windows/SMXPanelAnimation.cpp)

```powershell
$skill = '.agents/skills/manage-smx-animations'
$helper = "$skill/scripts/smx_animation.py"
python $helper validate "$skill/assets/blue-idle-pink-arrows.gif"
python $helper preview "$skill/assets/blue-idle-pink-arrows.gif" .tmp/pad-preview.gif --rotate-180
python $helper recolor "$skill/assets/all-blue-idle.gif" .tmp/idle-accent.gif --panel up --panel left --panel right --panel down --accent '#CD2370'
python "$skill/scripts/smx_starburst.py" .tmp/starbursts.gif --preview .tmp/starbursts-preview.gif --rotate-180
```

### Legacy GIF validation and physical preview

The validator checks the interlace flag in each image descriptor before decoding. Interlaced GIFs can look correct in a browser while playback on the legacy pad scrambles the rows. Re-export flagged GIFs with interlacing disabled. The recolor and Starburst exporters both write non-interlaced frames and validate the result. [Legacy SMXConfig decoder](https://github.com/steprevolution/stepmaniax-sdk/blob/2020-04-03-01/sdk/Windows/SMXGif.cpp#L402-L488) [GIF89a Image Descriptor](https://www.w3.org/Graphics/GIF/spec-gif89a.txt)

The shared `preview` command takes an existing device GIF and writes a separate 324×324 animation. It models each LED cluster inside its panel and leaves the physical gaps visible. It renders the staggered 25-LED layout for `23×24` inputs and the 4×4 layout for `14×15` inputs. Use `--rotate-180` for Thraximundar's photographed viewing direction. The default shows the device raster orientation, which can be checked against the destination stage when migrating. Rotation affects the preview only.

The renderer compares the encoded preview with the decoded LED colors and displayed timeline. Transparent LEDs appear off in the standalone preview. Adjacent identical visible frames can combine while retaining their total display time. The preview approximates panel spacing. Verify perceived brightness on the physical pad.

### Centered starbursts

The owner tested and approved a radial pulse after moving arrow highlights appeared as off-center blobs on the physical pad. The generator starts at the exact center LED of each 25-LED panel, expands through concentric rings, then fades at the outer LEDs. A dark-blue base stays visible throughout. Pink highlights distinguish Up, Down, Left, and Right, and the other five panels pulse blue. The generated device GIF and enlarged preview are separate files. Both use the same decoded 1,580 ms timeline, even if identical frames combine during GIF encoding.

Pass `--base`, `--pulse`, and `--accent` as `'#RRGGBB'` to change the palette. Repeat `--accent-panel` for a different panel group, using names such as `up-left` or `center`. The default recreates the approved pattern without the source video or an existing GIF. For a new effect, check the preview for a distinct center, visible outward movement, and a clean fade into the next loop. The starburst generator never touches hardware or changes press feedback.

Run `python "$skill/scripts/test_smx_animation.py"` from the checkout to verify later-frame interlace detection, single-frame export, preview rotation for both layouts, and display timing.
