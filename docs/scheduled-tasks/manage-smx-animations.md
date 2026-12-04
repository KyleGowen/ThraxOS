# Manage StepManiaX Animations execution

An on-demand workflow under `manage-smx-animations`, with no recurring trigger or scheduler entry. Run from the ThraxOS checkout. Offline validation and preview use Python 3 and Pillow. A live upload additionally requires SMXConfig, computer-use access, an explicitly selected USB pad, and owner authorization for the target animation.

To reproduce, follow the [skill guide](../skills/manage-smx-animations.md) to validate a preset or edited GIF, preserve existing GIFs locally, and perform one upload at a time. Verify the stored file and final playback mode after the app completes. Keep physical playback verification distinct from software readback. An unattended job must not replace on-pad animations.
