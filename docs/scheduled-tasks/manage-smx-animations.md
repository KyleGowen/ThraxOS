# Manage StepManiaX Animations execution

An on-demand workflow under `manage-smx-animations`, with no recurring trigger or scheduler entry. Run from the ThraxOS checkout. Offline validation and preview use Python 3 and Pillow. A live upload additionally requires SMXConfig, computer-use access, an explicitly selected USB pad, and owner authorization for the target animation.

To reproduce, follow the [skill guide](../skills/manage-smx-animations.md) to generate and preview a starburst offline or validate an existing GIF. Previewing and editing files require no hardware connection. For an authorized installation, preserve existing GIFs locally, perform one upload at a time, and verify the stored file and final playback mode after the app completes. Keep physical playback verification distinct from software readback. An unattended job must not replace on-pad animations.
