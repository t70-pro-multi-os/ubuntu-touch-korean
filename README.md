# ubuntu-touch-korean

Korean for Ubuntu Touch. Each directory is one Debian source package with
its own `debian/`; build one with `dpkg-buildpackage` inside its directory.

| Directory | Package | What it is |
|---|---|---|
| `ubuntu-touch-korean/` | ubuntu-touch-korean | Fonts (Nanum, Noto CJK, colour emoji) and hardware keyboard input (fcitx5 with Hangul, started with Lomiri) |
| `lomiri-keyboard-dict-ko/` | lomiri-keyboard-dict-ko | Korean word prediction database for the Lomiri on-screen keyboard |

Each directory keeps its own history (`git log -- <directory>`).
