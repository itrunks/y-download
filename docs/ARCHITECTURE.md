# Architecture and privacy

## Components

`generate_shortcut.py` serializes native Apple Shortcuts actions and embeds `worker.py` as base64. Action payload data is independently base64-encoded and passed as one quoted argument; raw URLs are not inserted into shell source. `worker.py` executes in a-Shell's intent workspace, manages one local job and uses yt-dlp plus FFmpeg/ffprobe.

The native integration identifiers come from a-Shell's official intent definitions:

- `AsheKube.app.a-Shell.ExecuteCommandIntent`: foreground worker calls; a lightweight extension call marks a successful Photos save.
- `AsheKube.app.a-Shell.GetFileIntent`: reads the local response and actual MP4.
- `is.workflow.actions.savetocameraroll`: saves the renamed MP4 to Recents.

## State and recovery

Successful responses are routed by explicit status before any error-field handling. `ready` retrieves the existing MP4; `tools_ready` and `idle` report completion/setup notices. Download/processing failures retain retry state. Generic operation failures cannot downgrade a persisted ready media job. Cleanup state/saved marker suppress a second save when retrying deletion.

The source is deleted after successful conversion, while the output MP4 remains until Photos saving succeeds. Abandoned failed/pending media can remain locally; automatic success cleanup is not an expiry service. The narrow Photos-save/pre-marker crash interval remains a known duplicate-save risk.

## Network and storage

No runtime backend, Firebase or cloud storage is used. Package setup contacts PyPI. Downloads contact YouTube and its media/challenge infrastructure. The fixed `YDLOCALRESULT` callback travels through Apple's local URL scheme, without the media URL or binary in the callback.

State, tools and diagnostics stay in the a-Shell workspace. Some local metadata/logs can contain a source URL, title or device path. The final media may sync through iCloud Photos if enabled by the user. The app does not control that setting.

## Signing

Signing is performed by Apple's macOS `shortcuts sign --mode anyone`. Apple receives the generic workflow, including its embedded Python code, for validation. The signing file has no user API key, Firebase credentials or hardcoded personal source URL. Anyone mode permits importing by recipients; public hosting occurs separately through this repository. No iCloud shortcut sharing identifier is invented.

Reference: https://support.apple.com/en-mo/guide/shortcuts-mac/-apd455c82f02/mac
