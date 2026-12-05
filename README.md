# Y Download — On-device iPhone media downloader

**Download authorized YouTube media on your iPhone, convert it to a Photos-compatible MP4, and resume an interrupted local job.** Built with Apple Shortcuts, the free full a-Shell app, yt-dlp and FFmpeg.

**Version 1.3.0 · Experimental preview · Apple-signed shortcut**

[Download the signed Shortcut](https://github.com/itrunks/y-download/raw/refs/heads/main/Y%20Download%20On%20Device.shortcut) · [Installation](docs/INSTALLATION.md) · [தமிழ் வழிகாட்டி](docs/INSTALLATION_TAMIL.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Test status](docs/TESTING.md)

> **Current verification:** iPhone runtime logs confirm successful YouTube extraction and H.264/AAC conversion to a completed MP4. The complete Photos-save → cleanup flow has **not yet been confirmed on an iPhone**. This is a preview, not a claim of production reliability. Local tests and Apple signing do not replace device testing.

## What it does

- Accepts YouTube watch, Shorts and youtu.be links from the Share Sheet or a pasted URL.
- Offers Video and Audio modes; video quality options are Best Available, 1080p, 720p and 480p, subject to source availability.
- Produces H.264/yuv420p MP4 with AAC when the source has audio. Audio mode produces an MP4 with a dark static background and AAC, suitable for the same Photos workflow.
- Uses native **Save to Photo Album → Recents** for the final handoff.
- Keeps one local pending job, with partial-download continuation when yt-dlp supports it and reuse of completed files on Resume.
- Attempts to remove local transfer media only after the native Photos action succeeds. Cleanup-only retries avoid another media save once a saved marker is present.
- Installs missing Python download tools before starting/resuming; also provides **Setup / Update Tools**.

There is **no Mac runtime dependency, server, LAN address, API token, Firebase project, paid downloader or cloud hosting**. Your internet provider's data charges still apply. Apple receives the workflow for signing; runtime package installation contacts PyPI and downloads contact YouTube/CDN services.

## Requirements

| Requirement | Details |
|---|---|
| Device | iPhone with Apple Shortcuts and a current iOS version supported by a-Shell; a minimum tested iOS version has not been established |
| Companion app | [Full a-Shell by Nicolas Holzschuch](https://apps.apple.com/us/app/a-shell/id1473805438); this build targets full a-Shell, not mini |
| Python | a-Shell Python 3.10+ for the WebKit challenge plugin |
| Local media tools | a-Shell FFmpeg and ffprobe; H.264 encoder `libx264` or `h264_videotoolbox` |
| Connection | Wi-Fi or mobile data; no connection to a Mac is required during use |
| Permissions | Normal Shortcuts/a-Shell file-transfer and Photos permissions |
| Space | Enough free iPhone storage for source streams, conversion output and temporary transfer data |

No developer account, company email, API key or cloud subscription is required for use.

## Install

1. Install the **full a-Shell** app and open it once.
2. Download **[Y Download On Device.shortcut](https://github.com/itrunks/y-download/raw/refs/heads/main/Y%20Download%20On%20Device.shortcut)**. Confirm **Add Shortcut** using Apple's normal interface. If Safari does not open it in Shortcuts, download it on a Mac and AirDrop the signed file to your iPhone.
3. When updating, choose **Replace**, not **Keep Both**. Keep the exact shortcut name **Y Download On Device**; the return callback uses that name.
4. Run **Y Download On Device → Setup / Update Tools** and keep a-Shell foregrounded until it returns to Shortcuts. It installs `yt-dlp`, `yt-dlp-ejs` and `yt-dlp-apple-webkit-jsi` from PyPI. Missing packages can also be installed during a download/resume.
5. Share a media link you own or have permission to download → **Y Download On Device** → choose Video/Audio and quality → confirm permission.
6. Keep a-Shell open during downloading/conversion. Allow Photos access if prompted. Check the saved MP4 in Photos before treating the run as complete.

**Already downloaded a file?** Open the shortcut and choose **Resume / Save Existing**. Do not create another job. Replacing the shortcut does not intentionally erase its a-Shell pending-job cache.

## Menus

| Menu | Purpose |
|---|---|
| Download Video | Start an authorized video job and select quality |
| Download Audio | Make a dark-background AAC/H.264 MP4 |
| Resume / Save Existing | Continue the pending job, save an existing ready MP4, or retry cleanup |
| Setup / Update Tools | Install/update and verify local Python dependencies |
| Help | Show basic usage guidance |
| Cancel | End without starting a new job |

## How it works

```mermaid
flowchart LR
  A[Share or paste YouTube URL] --> B[Choose mode and confirm permission]
  B --> C[a-Shell downloads and converts]
  C --> D[Validate MP4 and persist ready state]
  D --> E[Return to Shortcuts]
  E --> F[Get local MP4 and save to Photos]
  F --> G[Mark saved and clean local media]
```

The `shortcuts://` return link contains a fixed callback marker. It does not carry the source URL or media bytes. Local state and retry media live under `YDownloadOnDevice/` in a-Shell's shared Shortcuts workspace. Completed media stays there if Photos saving fails; successful cleanup removes the job folder. Metadata, tools and diagnostics can remain locally. No permanent Files/iCloud media export is intended; Photos may sync according to the user's iCloud Photos settings.

## Limits and known issues

- Keep a-Shell foregrounded. iOS can suspend it; unlimited background execution is not promised.
- YouTube extraction, JS challenges and format availability change. Some links may fail even after updating tools. Live streams and playlist downloads are not supported.
- Only one pending job is supported. Failed jobs remain for retry; a destructive discard interface is not currently implemented.
- App-to-Shortcuts binary transfers are not guaranteed resumable. Large files may encounter iOS memory/transfer limits.
- A crash immediately after Photos save and before the saved marker can cause a duplicate Photos item on Resume. Check Photos first in that case.
- Native action/permission failures can stop the shortcut before a custom diagnostic appears.
- v1.3 fixes percent-encoded callback names, the a-Shell launch-directory preamble, dependency-path verification, and success-state handling before the error field. Device verification of the complete Photos/cleanup path is still pending.

See [troubleshooting](docs/TROUBLESHOOTING.md) before retrying or clearing any local data.

## Build and test

Source changes do not modify an already installed shortcut: regenerate, re-sign, then replace it on iPhone.

```bash
python3 test_worker.py
python3 generate_shortcut.py
python3 validate_shortcut.py
sh sign_shortcut.sh
```

Building/structural validation uses Python's standard library. Local fixture tests need FFmpeg and ffprobe on PATH. Signing requires macOS, its `shortcuts` CLI and access to Apple's signing service. Anyone signing mode allows a recipient to import the file; it does not itself publish an iCloud link.

The checked-in signed artifact has [SHA-256 checksums](CHECKSUMS.sha256). **22 local tests pass** for the published source. Read the [test report](docs/TESTING.md) for the distinction between Mac fixtures, user-provided device evidence and unverified behavior.

## Repository contents

| File | Role |
|---|---|
| `Y Download On Device.shortcut` | Actual Apple-signed installation artifact |
| `Y Download On Device.unsigned.shortcut` | Generated binary-plist build artifact; not the installation file |
| `worker.py` | Local download, conversion, job state, dependency setup and cleanup |
| `generate_shortcut.py` | Native workflow generator; embeds the worker |
| `validate_shortcut.py` | Serialization, references, handoff ordering and embedded-source checks |
| `test_worker.py` | Isolated tests using synthetic local media |
| `sign_shortcut.sh` | Atomic signing through Apple's native CLI |
| `docs/` | Installation, Tamil guide, troubleshooting, architecture and test status |

## Responsible use and credits

Use this only for media you own or have explicit permission to download. It is not intended to bypass DRM, paywalls or access restrictions. This project is not affiliated with Apple, YouTube or WhatsApp.

- [a-Shell](https://github.com/holzschu/a-shell): local iOS runtime and native Shortcuts intents.
- [yt-dlp](https://github.com/yt-dlp/yt-dlp), [yt-dlp-ejs](https://github.com/yt-dlp/ejs) and [Apple WebKit JSI plugin](https://github.com/grqz/yt-dlp-apple-webkit-jsi): extraction and challenge support.
- [FFmpeg](https://ffmpeg.org/): media conversion and validation.
- [SW-DLT](https://github.com/net00-1/SW-DLT): reference for a-Shell action serialization; its downloader is not bundled or fetched by this project.

Third-party projects retain their own licenses. Repository source is provided under the [MIT License](LICENSE).
