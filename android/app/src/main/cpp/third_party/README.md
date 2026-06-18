# Vendored decode sources

The native decode pipeline reuses the open-source lineage the Mac build is based
on. Drop these here (as git submodules or source copies), then uncomment the
`add_subdirectory` / `target_link_libraries` lines in `../CMakeLists.txt`:

- **mbelib/** — AMBE/IMBE software vocoder (C). https://github.com/szechyjs/mbelib
- **dsd-fme/** — P25 / DMR / NXDN framing + decode + trunking (C).
  https://github.com/lwvmobile/dsd-fme

> **OP25 is intentionally not vendored.** Its GNU Radio dependency makes it
> impractical on Android; dsd-fme covers P25 on the phone instead.

## Licensing

mbelib and dsd-fme are **GPL** — building them in makes the Android app GPL too.
That's consistent with shipping this as open source. Note the AMBE/IMBE vocoder
patents (DVSI): the older IMBE patents have largely lapsed; AMBE+2 is more recent.
