# NEMESIS Package Builds

Community-maintained, experimental NEMESIS packages for Hyundai/Kia Gen5W
infotainment systems. Not affiliated with Hyundai, Kia, or the upstream NEMESIS
project.

## HKMC Startup Confirmation Auto-Dismiss (v4.3.0)

On compatible systems, automatically dismisses the startup confirmation/warning
screen that normally requires a tap before the infotainment interface is
usable. The screen may briefly appear first. On a 2022 Kia EV6, an earlier v4
implementation worked; v4.3.0 (cleanup release; the Binder logic is the same as v4.2) has been tested with mocked Android services, not
physically tested on a car. Transaction `82` is undocumented, and compatibility
may vary by model and firmware.

**Downloads:** [Latest release](https://github.com/armandodollia/nemesis-package-builds/releases/latest)
| [All releases](https://github.com/armandodollia/nemesis-package-builds/releases)
| [Automated builds](https://github.com/armandodollia/nemesis-package-builds/actions/workflows/build.yml)

| Artifact | Purpose |
| --- | --- |
| `hkmc.factory82.bootready-v4.3.0.USB.zip` | Easiest installation; extract onto a USB drive |
| `hkmc.factory82.bootready-v4.3.0.nemesis.zip` | Installable NEMESIS package used by USB descriptor or CLI |
| `hkmc.factory82.bootready-v4.3.0.source.zip` | Source snapshot, including tests/build tooling |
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
       hkmc.factory82.bootready-v4.3.0.nemesis.zip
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
  on a 2022 Kia EV6; **v4.3.0 is not yet vehicle-tested**.
- The Binder transaction and its full side effects are undocumented.
- A `Parcel(00000000)` response alone does not prove the prompt was dismissed.
- No inverse transaction has been established. Uninstallation doesn't reverse
  any unknown persistent effects.
- Diagnostic exports may include information identifying a vehicle or device.
  Review before uploading or sharing them.
- Never experiment with infotainment modifications while driving.

[Upstream NEMESIS](https://github.com/xwtk/hmg_nemesis) ·
[NEMESIS Package Store](https://xwtk.cloud/services/nemesis#package-store)


### New Package Store submission (NEMESIS 1.16+)

This package uses descriptor **`version=1.1`** and package release **`package-version=4.3.0`**.
The service identifies itself as v4.3; no Binder behavior has changed from v4.2.
The `type`, `short-desc`, `detailed-desc`, `os`, `models` and `depends` fields
are included for Store display and compatibility. `os=any` and `models=any`
currently mean that **we have not collected enough device fingerprints to
make accurate restrictions**—they must **not** be interpreted as verified
support for all vehicles. Test a unit before publicly distributing a build.

To learn the head unit strings NEMESIS uses for compatibility (especially
useful before submitting), run `nemesis compat-check any any` and record the
reported `os` and `model` values. Per NEMESIS source, these come from
`ro.build.product` and `ro.mobis.targetdir` (with a fallback to `/system/onebin`).
Use observed values to narrow the manifest for tested firmware/models.

The old GitHub Community Catalog is no longer the submission process.
The maintainer now accepts packages through the **xwtk Portal**:

1. Review [NEMESIS package submission requirements](https://github.com/xwtk/hmg_nemesis/blob/main/07-Submit-a-Package.md).
2. Create/sign in with an [xwtk.Account](https://account.xwtk.cloud/).
3. Install, exercise, and uninstall the ZIP on a compatible **parked** head unit; confirm it returns to its original behavior. The uninstall here stops future executions, but cannot guarantee reversing an undocumented Binder transaction.
4. Visit [Submit a new package](https://portal.xwtk.cloud/nemesis/), upload the standalone `.nemesis.zip`, and enter this GitHub repository URL. Check the parsed descriptor and submit for approval.
5. Future updates require a **higher** `package-version` and another portal submission.

Automated builds publish new versioned releases but **do not overwrite existing release assets**. This prevents invalidating package hashes already approved by the Store. You can still use the USB-ready installer without listing the package online.
