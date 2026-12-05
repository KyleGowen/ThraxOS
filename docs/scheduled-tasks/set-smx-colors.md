# Set StepManiaX Colors execution

An on-demand owner-authorized workflow under `set-smx-colors`, with no recurring trigger or scheduler entry. Run from the ThraxOS checkout on the Windows host with SMXConfig, the selected USB pad, computer-use access, and Python 3. Keep one active lighting edit per pad and leave temporary settings exports under the host's ignored workspace storage.

To reproduce, follow the [skill guide](../skills/set-smx-colors.md) for a verified baseline, a color-only import or swatch edit, and a post-change comparison. Preserve the original baseline for rollback. During continuous tuning on the same pad, reuse the last verified export only when settings have not changed since that export. Verify every write. An unattended job must not apply this configuration.
