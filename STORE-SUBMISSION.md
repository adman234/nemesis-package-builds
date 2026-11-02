# NEMESIS 1.16+ Package Store submission

**The old GitHub issue-based Community Catalog is retired.**
Upstream instructions: <https://github.com/xwtk/hmg_nemesis/blob/main/07-Submit-a-Package.md>

## Upload checklist

- Package archive: GitHub Releases `hkmc.factory82.bootready-v4.2.1.nemesis.zip`
- Repository: <https://github.com/armandodollia/nemesis-package-builds>
- Package id: `local.hkmc.factory82` (unchanged across upgrades)
- Descriptor: `version=1.1`
- Package release: `package-version=4.2.1`
- Package type: `application,service`
- Version policy: increment `package-version` for every future submission
- Device compatibility: `os=any`, `models=any` are placeholders because the tested device's precise values are unknown; narrow them after testing.
- Validation: CI mock tests and ZIP checks are NOT a substitute for a parked real-device install/use/uninstall test.
- Reversal limitation: uninstall stops future calls but does not invert an undocumented Binder transaction. This needs disclosure to the reviewer.

## Submission procedure

1. Sign in to <https://portal.xwtk.cloud/nemesis/> with an xwtk.Account.
2. Choose **Submit a new package** (or **Submit new version** if the ID has already been reserved).
3. Upload the standalone `.nemesis.zip` downloaded from the latest GitHub Release; **do not** upload the outer `.USB.zip`.
4. Enter the source repository URL and verify parsed name, description, version, type and compatibility fields.
5. Submit for approval. A new version is available in the Store only after approval.

This step requires your portal credentials and vehicle verification. It cannot be accomplished from the GitHub connector alone.
