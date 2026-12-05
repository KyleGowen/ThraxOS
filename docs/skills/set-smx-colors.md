# Set StepManiaX Colors

The [skill](../../.agents/skills/set-smx-colors/SKILL.md) handles solid press feedback and underglow on an explicitly selected StepManiaX pad. Press feedback uses the pad's step-color mode and lights the full panel during a press. For moving effects, use [Manage StepManiaX Animations](manage-smx-animations.md).

## Dependencies and migration

Copy the skill directory onto a Windows host with a connected pad, the manufacturer's SMXConfig utility, and computer-use access to the utility. Python 3 runs the offline helper using its standard library. Discover the installed SMXConfig path and connected player locally. The legacy import and exact readback steps were verified with build `2020-04-03-01` and a Gen4 pad. Check the installed build before applying those steps on another host. [Official StepManiaX support](https://stepmaniax.com/support/)

Export the current selected pad to an ignored local location such as `.tmp/before.smxcfg`. For example, prepare and verify four dark pink press colors using the same assignments for both steps.

```powershell
$colors = @('--set','up=#CD2370','--set','left=#CD2370','--set','right=#CD2370','--set','down=#CD2370')
$helper = '.agents/skills/set-smx-colors/scripts/smx_colors.py'
python $helper prepare .tmp/before.smxcfg .tmp/press-colors.smxcfg @colors
# Import press-colors.smxcfg in SMXConfig, restore the original Advanced view, and export after.smxcfg.
python $helper verify .tmp/before.smxcfg .tmp/after.smxcfg @colors
```

## Iterating on a color

Retain the original `before.smxcfg` for rollback. In a continuous SMXConfig session with the same pad selected, a verified `after.smxcfg` can become the next `prepare` baseline. A reconnect, selection change, intervening settings edit, or uncertain continuity calls for a fresh export. Keep a distinct output file for every write and verify it before using it as the next baseline.

Use a common RGB scale factor when the hue already works and the press flash is too bright. When the owner wants a richer hue, change the RGB mix in small steps and check a held press under normal room lighting. The artwork-derived plum looked pink on P2, while shifting the channel mix produced the approved `#1A0042` purple. An unchanged reference panel helps compare the actual LEDs. [Approved stage palette](../context/stepmaniax.md#approved-outrun-lighting)

## Safety and verification

- The helper operates on local files. Apply through SMXConfig only when the user authorized the specific lighting change. Choose one controller if multiple are present and serialize edits to that pad.
- On the legacy version, the compact preset contains only the exported panel colors with the requested replacements. A full import can reapply sensor settings and the legacy JSON parser treats `false` as `true`. The documented color-only path assumes the baseline inner/outer view flags were off. Compare the full export after restoring the Advanced view checkbox.
- Legacy hardware scales each channel to 0–170 and SMXConfig scales it back for display. For example, `#CD2370` reads back as `#CE2371`.
- Record underglow separately because it is outside the legacy export. Verify its selected swatch after the edit. Check the saved idle GIF's hash when present. Retain the export and any prior underglow hue locally for rollback.
- Keep skills and portable lighting assets in Git. Keep host-specific exports and backups in an ignored local directory.
