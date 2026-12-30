# Asphalt: Urban GT (N-Gage): cheat code and cheat menu

**Developed by RazvanG** · [github.com/razvang-dev](https://github.com/razvang-dev)

The first Asphalt for the N-Gage has a hidden Cheats page. This repository has two things:

- **The key code** that opens it in the untouched retail game.
- **A patch** that always shows the page and adds five debug switches the game never offered.

![Options with Cheats, the Cheats page, and a race with frozen cars and coordinates](docs/preview.png)

*The patched game: Options, the Cheats page, and a race with Freeze Cars and Show Car Coordinates on.*

**This repository does not contain the game.** For the patch you need your own dump of retail version 1.3.4.

## Contents

1. [Quick start](#quick-start)
2. [The cheats](#the-cheats)
3. [Installing the patch](#installing-the-patch)
4. [What was found](#what-was-found)
5. [How the patch works](#how-the-patch-works)
6. [What was tested](#what-was-tested)
7. [Technical reference](#technical-reference)
8. [Credits](#credits)

## Quick start

**Without the patch:** in the main menu, open **Options** and type **9 2 6 6 2 2 4 3 2 8**. **Cheats** appears at the end of the list.

On a phone keypad the code spells **WANNACHEAT**.

**With the patch:**

1. Run `python add_cheat_menu.py DUMP.zip`
2. Load the new zip in the emulator.
3. Go to **Options > Cheats**. No code is needed.

## The cheats

| Entry | Type | Key code | Patch | What it does |
|---|---|---|---|---|
| Unlock Championships | action | yes | yes | Unlocks every championship in Evolution |
| Unlock Challenges | on / off | yes | yes | Unlocks the challenges |
| Unlock Arcade Categories | action | yes | yes | Unlocks all 9 car categories in Arcade |
| Gimme Money! | action | yes | yes | Adds 10,000 € in Evolution, every time you use it |
| Freeze Cars | on / off | | yes | The other cars stand still |
| Show Car Coordinates | on / off | | yes | Shows the position of your car and of the car in front |
| Camera Front | on / off | | yes | Changes how the camera is chosen. No visible effect was found |
| Hide HUD | on / off | | yes | Removes everything drawn over the race |
| Show MP Latency | on / off | | yes | Multiplayer delay, in the top left corner |

- **What you unlock is saved,** and so is the money.
- **The five switches from the patch** are off every time the game starts.
- **Without the patch,** Cheats disappears when you leave Options or open another page in it. Type the code again.

## Installing the patch

You need [Python](https://www.python.org/downloads/) 3.8 or newer and your own dump of retail version 1.3.4, as a `.zip` or a folder. There is nothing else to install.

1. Open a terminal in the folder with `add_cheat_menu.py` and run:

   ```
   python add_cheat_menu.py DUMP.zip
   ```

   On macOS and Linux the command may be `python3`.

2. You get a new zip next to your dump, with `(Cheat Menu)` in its name. To choose the name yourself, add `-o OUTPUT.zip`.
3. Load the new zip as usual, for example by importing it in [Project ITERUM](https://github.com/razvang-dev/project-iterum).

The script checks the game first and stops if it is another version. Your dump is only read, never changed.

The finished zip contains the full game. If you want to share the mod, share the script instead.

**On a real N-Gage:** not tested.

**To undo the change:** use your original dump again.

## What was found

**The Options menu listens for a code.** It compares the keys you press with a list of ten. A wrong key starts the count again. After the tenth right key it adds Cheats to the list. The code is tied to number keys, not to the direction pad.

**Five debug switches were left behind.** The game still checks them during a race, but nothing in the retail version turns them on. This patch does.

**One more switch does nothing.** Between Show Car Coordinates and Camera Front there is a sixth one that the game never reads. In Asphalt 2, Show FPS has this place.

**Some cheats only left their names.** Win Race, Gimme All Cars!, Win All Championships and Win All Arcade Categories are in the program as text, but nothing uses them. The patch does not bring them back.

**Asphalt 2 has the same family of cheats.** It has a key code of its own, and one entry whose name is missing. The name is in this game, in the same place of the text table: Freeze Cars. See the [Asphalt 2 repository](https://github.com/razvang-dev/asphalt-2-ngage-cheat-menu).

## How the patch works

**Cheats without the code.** The two checks that wait for the right keys are switched off. The game then adds Cheats by itself as soon as Options opens, with its own routine.

**The new switches use the game's own on / off entry,** the same kind as Unlock Challenges. New code at the end of the program creates five of them when the Cheats page is built.

**The names** of Freeze Cars and Show Car Coordinates come from the game's text table. The game has no text for the other three. They are named after the matching entries in Asphalt 2.

## What was tested

All tests ran in Project ITERUM v0.51.1 for Linux, as an N-Gage QD (RH-29) with firmware V04.10.

**Retail, untouched:**

- The code opens the Cheats page, and all four entries work. The money was checked on the screen, the other three in the memory of the game.
- After closing and starting the game again, the unlocks and the money are still there.

**Patched:**

- Cheats is in Options without the code. Typing the code does not add it twice.
- All nine entries appear, and the switches show On and Off.
- Freeze Cars and Show Car Coordinates work in a Free Race. Show MP Latency shows its number.
- Hide HUD was tested in the untouched game, by changing its switch in the memory of the emulator.

**Not tested:**

- Multiplayer
- Other languages than English
- A real N-Gage or N-Gage QD, and the original N-Gage (NEM-4) in the emulator

## Technical reference

### Files

| `6r67.app` | Size | SHA-256 |
|---|---|---|
| Retail 1.3.4 | 642,196 | `ec78f043b4aff0e3468828de07374325268416b3dbae72254dd7fa5ee0d975e2` |
| Patched | 642,512 | `cc2297d629380037d45f72c7a0dc0b56ed92a76ff7760769169594dc04d8c2f9` |

### Format of the program

`6r67.app` is an ordinary EPOC E32 program and is not compressed. The code starts at offset `0x7C` in the file and at address `0x10000000`. All addresses below are for that base.

### Changed instructions

Bytes are in file order.

| Address | Offset | Before | After | Purpose |
|---|---|---|---|---|
| `0x10086240` | `0x0862BC` | `6800000a` | `0000a0e1` | Key code: do not wait for the right key |
| `0x10086260` | `0x0862DC` | `6800001a` | `0000a0e1` | Key code: do not wait for ten keys |
| `0x1007044C` | `0x0704C8` | `30309ae5` | `39a600ea` | Cheats page: add the switches |

### New code

316 bytes at `0x10099D38`, right after the original code. The code size, the start of the imports and relocations, and the checksum in the header are adjusted. The ARM source is at the end of the script. The code needs no relocations.

### The key code

The list is at `0x10095419`, one byte for each key: 10, 3, 7, 7, 3, 3, 5, 4, 3, 9. The game numbers its keys:

| Number | Key |
|---|---|
| 3 | 2 |
| 4 | 3 |
| 5 | 4 |
| 7 | 6 |
| 9 | 8 |
| 10 | 9 |

### Functions

| Function | Address |
|---|---|
| Options menu: check the key code, add Cheats | `0x100861BC` |
| Build the Cheats page | `0x1006FE90` |
| Create an on / off entry | `0x10041708` |
| Unlock Championships | `0x1006ADC8` |
| Unlock Arcade Categories | `0x1006A1E0` |
| Gimme Money! | `0x100698A4` |

### Values in memory

Offsets in the main game object. Each switch is one byte, 1 is on.

| Value | Offset |
|---|---|
| Freeze Cars | `0x10948` |
| Show Car Coordinates | `0x10949` |
| Unused | `0x1094A` |
| Camera Front | `0x1094B` |
| Hide HUD | `0x1094C` |
| Show MP Latency | `0x1094D` |
| Unlock Challenges | `0x10962` |
| Money, 4 bytes | `0x10968` |
| Championships, 4 bytes each | `0x10990` |
| Arcade categories, 9 of 4 bytes each | `0x10A20` |

## Credits

**RazvanG**: research, development, game dumps and Project ITERUM · [github.com/razvang-dev](https://github.com/razvang-dev)

All testing was done in Project ITERUM.

This is an unofficial, non-commercial fan project. Asphalt, Gameloft, N-Gage and all original game content belong to their respective owners.
