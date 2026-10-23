# NEMESIS Package Builds

Community-maintained, experimental NEMESIS packages for Hyundai/Kia Gen5W
infotainment systems. Not affiliated with Hyundai, Kia, or the upstream NEMESIS
project.

## HKMC Startup Confirmation Auto-Dismiss (v4.2)

On compatible systems, automatically dismisses the startup confirmation/warning
screen that normally requires a tap before the infotainment interface is
usable. The screen may briefly appear first. On a 2022 Kia EV6, an earlier v4
implementation worked; v4.2 has been tested with mocked Android services, not
physically tested on a car. Transaction `82` is undocumented, and compatibility
may vary by model and firmware.

**Downloads:** [Latest release](https://github.com/armandodollia/nemesis-package-builds/releases/latest)
| [All releases](https://github.com/armandodollia/nemesis-package-builds/releases)
| [Automated builds](https://github.com/armandodollia/nemesis-package-builds/actions/workflows/build.yml)

| Artifact | Purpose |
| --- | --- |
| `hkmc.factory82.bootready-v4.2.USB.zip` | Easiest installation; extract onto a USB drive |
| `hkmc.factory82.bootready-v4.2.nemesis.zip` | Installable NEMESIS package used by USB descriptor or CLI |
| `hkmc.factory82.bootready-v4.2.source.zip` | Source snapshot, including tests/build tooling |
| `SHA256SUMS` | File checksums for integrity verification |

### Install with USB

1. Download the **USB.zip** file from the latest release.
2. Extract its contents to the **root** of an exFAT/FAT32 USB drive. Do not
   just copy the outer ZIP onto the drive.
3. Expected layout:

   ```text
   USB root/
     NEMESIS.data
     packages/
       hkmc.factory82.bootready-v4.2.nemesis.zip
   ```
4. Insert the USB into the infotainment USB port while parked and confirm the
   installation/update dialog when Android is available.
5. To inspect the service: `nemesis log service local.hkmc.factory82/apply`.

To uninstall: `nemesis uninstall local.hkmc.factory82`. This stops future
invocations; it does not prove that the undocumented Binder call's effects have
been reversed.

### Build from source

Python 3.11+ and POSIX shell (no third-party Python dependencies):

```bash
python3 tools/run_tests.py
python3 tools/build_packages.py
python3 tools/verify_artifacts.py
```

The GitHub Actions workflow runs the simulated tests and builds on pushes,
pull requests, and manual runs. It uploads ZIP files and checksums as CI
artifacts and automatically creates/updates a GitHub Release after a successful
push to `main` (and on version tag pushes). The source files—not generated
ZIPs—are committed to this repository.

### Important limitations

- Only an earlier v4 implementation was observed to dismiss the startup prompt
  on a 2022 Kia EV6; **v4.2 is not yet vehicle-tested**.
- The Binder transaction and its full side effects are undocumented.
- A `Parcel(00000000)` response alone does not prove the prompt was dismissed.
- No inverse transaction has been established. Uninstallation doesn't reverse
  any unknown persistent effects.
- Diagnostic exports may include information identifying a vehicle or device.
  Review before uploading or sharing them.
- Never experiment with infotainment modifications while driving.

[Upstream NEMESIS](https://github.com/xwtk/hmg_nemesis) ·
[Community Catalog](https://github.com/xwtk/hmg_nemesis/blob/main/Packages/README.md)