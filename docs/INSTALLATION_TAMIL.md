# Y Download — தமிழ் installation வழிகாட்டி

**இது experimental v1.3 version.** iPhone-ல் download/conversion முடிவது உறுதி செய்யப்பட்டுள்ளது. Photos save மற்றும் cleanup முழுமையாக இன்னும் உறுதி செய்யப்படவில்லை.

## தேவையானவை

- Apple Shortcuts உள்ள iPhone.
- Free **full a-Shell** app — developer Nicolas Holzschuch. இந்த build mini version-க்கானது இல்லை.
- Internet மற்றும் போதுமான free storage.
- வழக்கமான Photos / file-transfer permissions.

Mac backend, Firebase, company email, API token அல்லது cloud subscription தேவையில்லை. Mobile/Wi-Fi data கட்டணம் உங்க provider plan-ஐப் பொறுத்தது.

## Install

1. [a-Shell](https://apps.apple.com/us/app/a-shell/id1473805438) install செய்து ஒருமுறை திறக்கவும்.
2. [Signed Shortcut file](https://github.com/itrunks/y-download/raw/refs/heads/main/Y%20Download%20On%20Device.shortcut) download செய்து **Add Shortcut** அழுத்தவும். iPhone Safari import திறக்கவில்லை என்றால் Mac-ல் download செய்து AirDrop செய்யலாம்.
3. Update செய்யும்போது **Replace** தேர்ந்தெடுக்கவும்; **Keep Both** வேண்டாம்.
4. பெயர் சரியாக **Y Download On Device** இருக்க வேண்டும். Rename செய்ய வேண்டாம்.
5. **Setup / Update Tools** இயக்கி, முடிந்து Shortcuts-க்கு திரும்பும்வரை a-Shell திறந்திருக்கட்டும்.

## பயன்படுத்துவது

உங்களுக்கு download செய்ய உரிமை உள்ள YouTube video → Share → **Y Download On Device** → Video / Audio → quality → permission confirmation.

Download/conversion நடக்கும்போது a-Shell-ஐ foreground-ல் வைத்திருக்கவும். முடிந்ததும் Shortcuts MP4-ஐ Photos Recents-க்கு அனுப்பும். Permission கேட்டால் வழக்கமான Apple prompt-ல் அனுமதிக்கவும். Photos-ல் playback-ஐச் சரிபார்க்கவும்.

## இடையில் நின்றால்

**Resume / Save Existing** இயக்கவும். ஏற்கெனவே MP4 ready என்றால் அதையே save செய்ய முயலும்; புதிய download தொடங்க வேண்டாம். Save முடிந்த job-க்கு cleanup மட்டும் retry செய்யும். Save ஆன உடனே interruption ஏற்பட்டிருந்தால் Photos-ஐ முதலில் பார்க்கவும்; சிறிய pre-marker இடைவெளியில் duplicate save வாய்ப்பு உள்ளது.

## Error வந்தால்

- `No module named yt_dlp`: latest version-ல் Resume அல்லது Setup / Update Tools இயக்கவும்; install முடியும் வரை a-Shell திறந்திருக்கட்டும்.
- `Y+Download+On+Device` not found: பழைய callback encoding version; latest signed file-ஐ Replace செய்யவும்.
- `pending job exists`: புதிய download தொடங்காமல் Resume செய்யவும்.
- a-Shell-ல் `status: ready`: download/conversion முடிந்துள்ளது; Photos-ல் save ஆனது இன்னும் தனியாகச் சரிபார்க்க வேண்டும்.
- Native Photos/a-Shell error: அதன் முழு message-ஐக் குறிப்பெடுக்கவும். Public GitHub issue-ல் private URL, phone path அல்லது personal screenshot விவரங்களைப் பகிர வேண்டாம்.

[English troubleshooting](TROUBLESHOOTING.md) · [Test status](TESTING.md)
