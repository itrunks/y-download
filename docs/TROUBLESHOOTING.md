# Troubleshooting

Always use one installed shortcut named **Y Download On Device**. Replace older copies with the signed v1.3 file; do not delete pending local media just to retry.

| Symptom | Meaning and next action |
|---|---|
| `Could not find the shortcut` with plus signs in its name | Old callback encoded spaces as `+`. Replace with v1.3, preserving the exact name. |
| `No module named yt_dlp` | The active Python cannot import the downloader. Use v1.3 Resume or Setup / Update Tools; keep a-Shell foregrounded during installation. |
| Setup appears to show an old job error | Old builds reused stale error fields. v1.3 reports setup separately and preserves the job. |
| `A pending job exists` | One job is already tracked. Choose Resume / Save Existing rather than creating another. |
| Terminal shows `status: ready` and `output.mp4` | Download/conversion succeeded. Choose Resume to retry handoff; it is not evidence of Photos save success. |
| `cd .../$SHORTCUTS: no such file or directory` | Old launch preamble relied on unsupported shell expansion. v1.3 uses the intent's starting workspace directly. |
| Blank/general failure despite ready MP4 | v1.3 routes explicit success states before error-field checks and provides typed/staged Python errors. Native action errors may still use Apple's own UI. |
| Photos permission denied | Grant normal access through Apple settings/prompts when appropriate, then Resume. A ready file is retained. |
| Saved to Photos; cleanup pending | Resume retries cleanup after its saved marker; do not start a new download. |
| App was suspended or network interrupted | Reopen a-Shell/Shortcuts and Resume. yt-dlp continuation depends on the source; app-to-Shortcuts binary transfer may restart. |
| YouTube extraction/challenge failure | Update tools. Availability can change; some media is unsupported. No guarantee is made that every video works. |

## Local diagnostics

Under a-Shell's shared Shortcuts workspace, `YDownloadOnDevice/` contains:

- `state.json`: one pending job and its status.
- `response.json`: latest result returned to the shortcut.
- `setup.log`: package installer output.
- `command.log`: most recent external command output where applicable.
- `tools.json`: installed package versions and runtime metadata.
- `jobs/<id>/`: retry source/MP4 until successful Photos save and cleanup.

**Do not upload these files wholesale to a public issue.** They can contain source URLs, media titles and private app/device paths. Copy only a redacted error stage, exception type and relevant message. Include the worker version and whether the state was downloading, processing, ready, failed or cleanup. The project's own source/artifacts contain no user-specific credentials or runtime logs.

## Pending job limitations

There is no destructive discard UI yet. A failed job is preserved for retry. If the media already appears in Photos following an interruption right after saving, verify before Resume: the pre-marker interruption window can duplicate a Photos item. Do not wipe a-Shell's storage as a routine troubleshooting step.
