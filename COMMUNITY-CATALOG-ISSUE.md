# Community Catalog: HKMC Startup Confirmation Auto-Dismiss

Following the Community Catalog contribution guidelines, please consider adding
this experimental package:

| Name | Repository | Description | Compatibility |
| ---- | ---------- | ----------- | ------------- |
| HKMC Startup Confirmation Auto-Dismiss | [armandodollia/nemesis-package-builds](https://github.com/armandodollia/nemesis-package-builds) | Automatically dismisses the startup confirmation/warning prompt that normally requires a manual tap before entering the infotainment interface. Monitors cold boots and QuickBoot/display wakes, and runs factory Binder transaction `82` once Android is ready. The prompt may briefly appear. | Experimental Hyundai/Kia Gen5W. Earlier v4 variant observed working on a 2022 Kia EV6; v4.2 has only passed mocked tests and requires vehicle verification. Firmware-dependent. |

The repository contains the unpacked package source, automated tests, and a
GitHub Actions pipeline that produces USB-ready and standalone NEMESIS ZIP
builds. Successful `main` builds publish a versioned GitHub Release.

- [Package source](https://github.com/armandodollia/nemesis-package-builds/tree/main/packages/hkmc-factory82)
- [Latest release](https://github.com/armandodollia/nemesis-package-builds/releases/latest)
- [Automated builds](https://github.com/armandodollia/nemesis-package-builds/actions/workflows/build.yml)

The Binder transaction is undocumented, and uninstall does not automatically
reverse any unknown state changes. Test while parked. Please link the package's
separate repository in the **Community Catalog**; there is no need to merge
package source files or ZIPs into `xwtk/hmg_nemesis`.