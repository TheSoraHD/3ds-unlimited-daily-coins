# 3ds-unlimited-daily-coins

[Español](README.es.md)

A small Luma3DS patch that removes the limit of 10 Play Coins a day. You keep earning 1 coin for every 100 steps, automatically, with no app to open.

The maximum of 300 saved coins is not changed.

## Compatibility

| HOME Menu | Title ID | Status |
|---|---|---|
| Europe, 11.17 | `0004003000009802` | Works on a real console |
| Other regions or versions | | Untested. Don't use the included `code.ips`; [build your own](#build-the-patch-yourself) |

You need a 3DS or 2DS family console with [Luma3DS](https://github.com/LumaTeam/Luma3DS).

## Install

1. Back up your NAND with GodMode9 if you don't have a recent backup.
2. Copy the `luma` folder to the root of your SD card. The patch must end up at `/luma/titles/0004003000009802/code.ips`. If a `code.ips` is already there, it belongs to another HOME Menu patch: don't overwrite it, because Luma3DS loads only one.
3. Hold SELECT while turning the console on, enable **Enable game patching**, and press START to save.

**Before a system update, delete `code.ips`.** The patch only fits the version it was made for.

## Uninstall

Delete `code.ips`. If the HOME Menu doesn't start, hold SELECT while turning the console on, turn off **Enable game patching**, and then delete the file.

## Build the patch yourself

You need Python 3 and the code of your own HOME Menu:

1. In GodMode9, open `[1:] SYSNAND CTRNAND` > `title` > `00040030` > your region's folder > `content`. The folder is `00009802` for Europe, `00008f02` for the USA and `00008202` for Japan.
2. Press A on the largest `.app`, then choose **NCCH image options** > **Extract .code**. The file is saved in `gm9/out` on the SD card.
3. Run `python3 make_patch.py <file>.code`.
4. Put the resulting `code.ips` in `/luma/titles/<title ID>/`.

If the code isn't what the tool expects, it writes nothing. If it works on another region or version, please open an issue to say so.

## How it works

The HOME Menu calculates coins from the pedometer's step history. The patch changes three instructions there:

| Offset in the EUR 11.17 `.code` | Before | After |
|---|---|---|
| `0x642E8` | Skips the calculation once you have 10 coins today | Always calculates |
| `0x64428` | Cuts new coins down to what is left up to 10 | Gives all of them |
| `0x643E4` | Reads the steps already counted today as 16 bits | Reads the full number, so passing 65,535 steps in a day doesn't pay extra coins |

`tests/test_patch.py` runs the original and patched calculation in a CPU emulator. It needs your own `.code` and `pip install unicorn`.

This repository contains no Nintendo files. Please don't upload yours in issues or pull requests.

## Credits

- [Blurro's PlayCoinz](https://github.com/Blurro/Blurros-Sysplugins), whose source code showed where the HOME Menu calculates coins. It does much more, including raising the maximum to 30,000, and needs Nexus3DS.
- [Luma3DS](https://github.com/LumaTeam/Luma3DS) and [GodMode9](https://github.com/d0k3/GodMode9).

Not affiliated with Nintendo. Use at your own risk. [MIT license](LICENSE).
