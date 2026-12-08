# Manage StepManiaX Animations execution

An on-demand workflow under `manage-smx-animations`, with no recurring trigger or scheduler entry. Run from the ThraxOS checkout. Offline validation and preview use Python 3 and Pillow. A live upload uses 32-bit Windows PowerShell with the installed vendor DLL, an explicitly selected USB pad, and owner authorization for the target animation.

To migrate, copy the animation skill and follow the [host guide](../skills/manage-smx-animations.md) to verify the DLL, pad, and GIF layout locally. Run the terminal `Validate` and `Status` commands before the first approved upload. The installer checks that the game is closed, backs up both cached slots, and verifies the result through a fresh SDK connection and file hashes. Check physical playback with the owner. An unattended job must not replace on-pad animations.
