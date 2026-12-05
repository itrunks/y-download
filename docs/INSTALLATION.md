# Installation and first run

## Before installing

Install [full a-Shell](https://apps.apple.com/us/app/a-shell/id1473805438), open it once, and ensure Apple Shortcuts is installed. Use the latest compatible a-Shell with Python 3.10+ and its FFmpeg/ffprobe commands. Keep sufficient free local space; conversion may temporarily need source and output copies.

## Add the shortcut

1. Download the signed [Y Download On Device.shortcut](https://github.com/itrunks/y-download/raw/refs/heads/main/Y%20Download%20On%20Device.shortcut).
2. Open it through the normal Apple Shortcuts import interface and tap **Add Shortcut**. File-based import via Safari is device-dependent; if it fails, download on a Mac and AirDrop the same signed file.
3. When updating, choose **Replace**. Avoid duplicate copies. Preserve the exact name **Y Download On Device**.
4. Do not import the `.unsigned.shortcut` source artifact.

No public iCloud sharing URL is currently provided. Do not use an unrelated downloader's QR or an old Mac-backend version's link.

## Install local tools

Run **Setup / Update Tools** from the shortcut menu. It installs three packages from PyPI into `YDownloadOnDevice/tools` and verifies that the running Python can import them. Existing usable tools may be reused during automatic checks. Keep a-Shell foregrounded and connected until it returns to Shortcuts.

If setup fails, the error should include its stage/type and an installer log excerpt. It preserves pending download state. Check the local `YDownloadOnDevice/setup.log` in a-Shell when more detail is needed. Do not post private source URLs or device paths in public issues.

## Download and save

Share an authorized YouTube watch/Shorts/youtu.be link, or open the shortcut and paste a URL. Choose Video or Audio; select video quality when applicable. Confirm that you own the media or have permission to download it. Cancel does not start a job.

Keep a-Shell open. The app downloads, converts, validates, and returns to Shortcuts. Shortcuts retrieves the actual local MP4 and calls **Save to Photo Album → Recents**. Grant normal file/Photos permissions when requested. Confirm playback in Photos. The shortcut then marks the local job as Photos-saved and attempts cleanup.

## Resume

Use **Resume / Save Existing** after interruption. A ready file is reused; the source is not downloaded again merely to retry Photos saving. A saved marker/cleanup state causes cleanup-only retry. If Photos already contains the media after an interruption immediately following save, check before resuming to avoid a possible duplicate in the small pre-marker window.

## Physical-device checklist

- Setup completes and returns to Shortcuts.
- A short authorized video converts and actually appears/plays in Photos.
- Audio mode saves a dark-background MP4 with sound.
- Cancel creates no download.
- Denying Photos access preserves the ready file for retry.
- Resume reuses the same job.
- Cleanup after successful Photos saving removes the local transfer file.

The full checklist has not yet been confirmed by this project's device testing. See [test status](TESTING.md).
