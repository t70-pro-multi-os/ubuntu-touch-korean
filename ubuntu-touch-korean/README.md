# ubuntu-touch-korean

Korean for Ubuntu Touch, as one Debian package: fonts and hardware keyboard
input.

## Fonts

- `64-ubuntu-touch-cjk.conf`: Korean in Nanum (NanumGothic, NanumMyeongjo,
  D2Coding), then Noto CJK KR; Japanese and Chinese in their Noto CJK faces;
  Latin in DejaVu.
- `45-ubuntu-touch-emoji.conf`: emoji in colour. Written by
  `tools/mk-emoji-rule.py` from Noto Color Emoji's character set
  (`tools/noto-color-emoji-charset.txt`, from `fc-query -f '%{charset}'`), it
  takes the emoji codepoints out of every other font at scan time, so no
  black-and-white glyph wins over the colour one.

Both are linked into `/etc/fonts/conf.d` and copied to
`/etc/fonts/snap-override`, which snaps read.

## Input

Korean typed on a hardware keyboard (a tablet's keyboard cover, USB or
Bluetooth) in every app of the Lomiri session, next to the on-screen
keyboard.

### How it fits together

- **Wayland apps** (Qt 5/6 apps started by Lomiri, GTK 3/4, Electron with
  `--ozone-platform=wayland --enable-wayland-ime`, Firefox) use Wayland
  text-input. Mir's text input hub hands each text field to every input
  method: maliit (input-method-v1, the on-screen keyboard) and fcitx5
  (input-method-v2). While a text field has the focus, fcitx5 grabs the
  hardware keys, composes Hangul and commits it, and forwards the keys it
  does not handle through a virtual keyboard.
  - qtmir grants input-method-v2 and the virtual keyboard to
    `/usr/bin/fcitx5` only (t70-pro-multi-os/qtmir).
  - Mir's keyboard grab leaves out the input method's own virtual keyboard,
    or the forwarded keys would loop back to it, and the power, volume and
    sleep keys (t70-pro-multi-os/mir2-packaging, patch 3002).
- **X11 apps** (Xwayland, Libertine) use XIM: `XMODIFIERS=@im=fcitx`
  (`/usr/lib/environment.d/70-fcitx5-xim.conf`). GTK 3 X11 apps use XIM when
  GTK_IM_MODULE=xim (checked); whether GTK 3 picks XIM by itself in a Korean
  locale is not checked. Qt 5 X11 apps have no XIM.
- `GTK_IM_MODULE` and `QT_IM_MODULE` stay unset: with them, apps would talk
  to fcitx5 directly and the on-screen keyboard would not show.
- The on-screen keyboard is unchanged; Lomiri hides it while a hardware
  keyboard is attached.

### Defaults (`/etc/xdg/fcitx5`, overridden by `~/.config/fcitx5`)

- English (`keyboard-us`) and Hangul (두벌식), toggled with the Hangul key,
  the right Alt key or Shift+Space; one state for all apps.
- No addon that opens windows of its own (candidate window, tray,
  notifications) or a second on-screen keyboard. Hanja conversion therefore
  has no candidate list.

### Session

`lomiri-fcitx5.service` (user unit) starts with Lomiri, as maliit-server
does, and restarts with it.

### Checked

Offline, on a headless Mir 2.28 (miral-shell, virtual output) with the
patched Mir and these defaults, keys typed through a virtual keyboard:

- "dkssud " after right Alt gives "안녕 ", Shift+Space and the Hangul key
  toggle too, BackSpace in English mode reaches the app: GTK 3 on Wayland
  (text-input-v3), Qt 5 on Wayland (text-input-v2), GTK 3 on X11 (XIM).
- A text-input-v1 client (weston-editor, Chromium's default protocol) gets
  "안", "녕" committed with preedit in between.
- With an on-screen keyboard on input-method-v1 at the same time
  (weston-keyboard, in place of maliit), both are activated and Hangul
  still composes.
- The power and volume keys are not grabbed.

### Limits

- Lomiri's own text fields (the app drawer's search, the lock screen) use
  maliit over D-Bus inside the shell, not text-input: no Hangul from a
  hardware keyboard there.
- No candidate window (classicui is off): Hanja conversion shows nothing.
- fcitx5 connects to the X11 display at login for XIM, which starts
  Lomiri's Xwayland if it was not running.
- No mode indicator: the composition shows inline in the text field.
