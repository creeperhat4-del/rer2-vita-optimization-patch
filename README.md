# Resident Evil Revelations 2 for PS Vita: performance, texture and sound patches

Unofficial patches for the official PlayStation Vita version of Resident Evil Revelations 2. They make the game run faster,
fix many of its bugs, and give it back textures and sounds closer to the PC version.

There are three patches and an optional icon, so you can take only what you want:

| | Patch | What it does | Needed? |
|---|---|---|---|
| 1 | [Optimizations](#1-optimizations) | Higher frame rate, shorter loading, bug fixes, shadows | Yes, the other two need it |
| 2 | [Better textures](#2-better-textures) | Sharper textures, light maps and the colours of each stage, from the PC version | Optional |
| 3 | [Better sound](#3-better-sound) | Clearer voices and effects, from the PC version | Optional |
| + | [New icon](#optional-new-icon) | A LiveArea icon that is not squished | Optional |

> **Status: in development. There is nothing to download yet.** The first release and exact installation steps will be added
> here. What works and what doesn't is under [Status](#status).

## Please read first: these patches are vibecoded

Almost all of the code and documentation was written by an AI coding assistant. I directed the work, tested it on a real Vita
and made the decisions, but I did not write or review the code line by line.

I did it this way because I have a full-time job. I don't have the time to reverse engineer a game by hand, and I just want to
play it on the go. If you would rather not use or support AI-assisted software, that is a fair position. Please don't download
it, and no hard feelings.

## About this account

The account hosting this repository is a throwaway account, created only for these releases.

- **Please do not send direct messages to this account** in any form. They will not be read or answered.
- **If you find a problem, open an issue in the [Issues](../../issues) tab.** See [Reporting a problem](#reporting-a-problem).

## No game files included

This repository will never contain the game or parts of it: no game program, no textures, no sounds, no data files. Please do
not ask for them or for links to them in the issues, and don't post any.

You need your own legally obtained copies:

| For | You need |
|---|---|
| Patch 1 | The Vita game, **PCSE00608** (US) with update **1.04** |
| Patches 2 and 3, and the icon | The same, and the PC version of the game |

The better textures and sounds are the PC version's own. They can't be shared here, so scripts will make both patches on your
PC, from your copy. Patch 1 also needs a changed copy of the Vita game's program, made from yours in the same way. What the
scripts make is yours alone: never share it.

Other regions and versions of the Vita game are not supported. The patches rely on exact places in the program of this one.

## 1. Optimizations

**Speed.** The Vita version draws far more than you can see. This patch leaves that out:

- Walls, objects and rooms hidden behind other things are not drawn. What is visible from where was worked out in advance.
- Characters, enemies and objects in the distance use fewer triangles.
- Lamps that don't reach a surface are no longer calculated for it.
- Work that one processor core did alone is shared with the others.
- Effects outside your view are updated less often.
- When the graphics chip can't keep up, the 3D picture gets slightly narrower for that moment, by up to 9 %.

**Loading.** Starting the game to the first level took 129 seconds. It now takes 54. The hitch at checkpoints is gone.

**Fixes and additions:**

- The game could freeze while loading. This is fixed.
- Characters have shadows. The Vita version had none.
- Blood no longer glows in dark rooms.
- Characters are lit by the lamps around them, and the flashlight has a softer edge.
- Pieces of broken boxes no longer hang in the air.
- Sounds start on time more often in busy scenes.

The patch is meant to leave enemy behaviour, damage and difficulty exactly as they are.

## 2. Better textures

The Vita version's textures are 2 to 8 times smaller than the PC's.

- Sharper textures for rooms, objects, glass and clothes, as far as the Vita's memory allows.
- Sharper light maps, with darker corners where walls and floors meet. The corners are stronger than on the PC, as a style
  choice.
- The colours of each stage. The PC version has them, the Vita version left them out, so dark areas looked grey.
- Repaired surfaces where a texture was stretched into stripes, such as door frames and pipes. The PC version has this fault
  too.

Faces, hair and hands stay as they are.

**Space:** about 940 MB on the memory card for all episodes and Raid mode at the moment.

## 3. Better sound

The Vita version's voices and effects are stored at 12 kHz, so everything above 6 kHz is missing. That is why they sound
muffled.

- 12,893 voices and effects are replaced with the PC version's, at 24 kHz.
- Voices are English only.
- **Music and films keep the Vita's own sound.** Our better versions were silent on a real Vita, and the cause is not found yet.

**Space:** about 150 MB on the memory card.

## Optional: new icon

The game's icon on the Vita is its wide title picture squeezed into a square, which makes the eye oval and the logo narrow. The
new icon shows the same picture in its real proportions, with the logo readable below the eye.

It is separate from the three patches and changes nothing in the game. A script will make it from your own copies of the Vita
and PC versions, because it consists of the game's art.

## Status

Speed in Episode 1, on a real Vita at the normal clock speed (processor 333 MHz, graphics 111 MHz):

| | Frames per second |
|---|---|
| Before, in the slowest rooms | about 13 to 16 |
| Now, in most places | 23 to 30 |
| Now, in the biggest fights | about 20 |

"Now" was measured with our recording tool running, which costs some speed itself. The game's own limit is 30.

**For a smoother game, raise the clock speeds** as described under [Recommended clock speeds](#recommended-clock-speeds).

| Part of the game | Optimized | Tested on a real Vita |
|---|---|---|
| Episode 1 | Yes | Played to the end |
| Episodes 2 to 4 and the extra episodes | Yes | Not yet |
| Raid mode | In progress | Briefly |

**Known problems:**

- A steady 30 frames per second is not reached yet, mostly in fights with many enemies.
- The main menu, the inventory and the Raid results screen are still slow.
- Edges look jagged: the game draws its 3D picture at 720x408 and enlarges it.
- Some sounds may still start late, or a voice line may end early.

## Installing

The steps will be written here with the first release. In short, you will need:

- a PS Vita on HENkaku/Ensō (PS TV is not tested), with the [rePatch](https://github.com/SonicMastr/rePatch-reLoaded) plugin;
- the game, as listed under [No game files included](#no-game-files-included);
- a PC to run the scripts;
- up to about 1.2 GB of free space on `ux0:` for all three patches.

**Turn VitaGrafix off for this game.** It was off in all our tests, and both change the picture size.

**Back up your save before you start.** Every improvement has its own switch file, so a single one can be turned off if it
causes trouble.

## Recommended clock speeds

We recommend running the game at these speeds:

| | Normal | Recommended |
|---|---|---|
| Processor (CPU) | 333 MHz | **444 MHz** |
| Graphics (GPU) | 111 MHz | **166 MHz** |

You can set them with a plugin such as [PSVshell](https://github.com/Electry/PSVshell). The patches also work at the normal
speeds, but fights with many enemies then drop to about 20 frames per second. The higher speeds use more battery and make the
Vita warmer. All speeds listed under [Status](#status) were measured at the normal clock speeds.

## Reporting a problem

Open an issue and include:

- which of the three patches you use;
- your Vita model, firmware, clock speeds and other plugins;
- the episode or Raid mission, and roughly where you were;
- what you did and what happened, with a screenshot if something looks wrong.

Please say if it also happens without the patches.

## Credits

- Capcom, for the game.
- [VitaSDK](https://vitasdk.org), which the module is built with.
- [rePatch](https://github.com/SonicMastr/rePatch-reLoaded), which loads the changed files.
- [Vita3K](https://vita3k.org), used for most of the testing.
- [LibAtrac9](https://github.com/Thealexbarney/LibAtrac9) by Alex Barney, the basis of our sound encoder.

This is a fan project. It is not connected to or endorsed by Capcom or Sony. Resident Evil is a trademark of Capcom.
