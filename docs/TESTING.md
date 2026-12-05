# Verification status — v1.3.0

## Completed locally

22 isolated Python tests pass using synthetic two-second color/sine fixtures, with real FFmpeg conversion and ffprobe checks. They cover authorization/options, supported/unsafe URLs, mode output and codecs, pending-job protection, ready/source reuse, cleanup-only recovery, lock handling, path validation, tool import directory/setup failure behavior, callback percent encoding, blank exceptions, command stderr capture and launch-directory behavior.

The native workflow validator passes: binary plist, balanced control flow, valid action-output references and UTF-16 token ranges, exact embedded worker/source match, ready/Photos routing before error lookup, no cd/$SHORTCUTS launch preamble, and post-save cleanup ordering.

Apple signing completed using the installed macOS Shortcuts CLI in Anyone mode. The generated signed file is checked in; checksums are in CHECKSUMS.sha256. Earlier workflow revisions imported into macOS Shortcuts. The iOS-only a-Shell actions require the companion app on iPhone; Mac import is not a runtime pass.

## User-provided iPhone evidence

Runtime logs show successful tool setup/use, YouTube extraction with the Apple WebKit challenge provider, source merging, hardware H.264/AAC MP4 conversion and a ready output file. These confirm the downloader/converter path on that device; no private logs, screenshots, source URL, title, job ID or app-group ID are included in this repository.

## Not yet confirmed end to end

- v1.3 actual file handoff and successful saving/playback in iPhone Photos.
- Automatic cleanup following Photos success on a physical device.
- Full cancellation/permission-denial/interruption recovery matrix on device.
- Audio-mode Photos save on a physical device.
- Reliable Safari direct-file installation across iOS versions.

Treat this as an experimental preview. It has not been demonstrated as an always-reliable production app.

## Reproduce local tests

Python 3 plus FFmpeg/ffprobe on PATH:

```bash
python3 test_worker.py
python3 generate_shortcut.py
python3 validate_shortcut.py
```

Tests use temporary local fixtures. They do not download source media, use a production token, access a user's Photos library or contact a paid API. They do not emulate every iOS/a-Shell behavior.
