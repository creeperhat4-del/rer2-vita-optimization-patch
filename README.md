# Resident Evil Revelations 2 for PS Vita: performance, texture and sound patches (BETA)

## Changelog

There are no separate releases. Every update goes into this repository and is listed here, newest first. To update, download the
repository again, run the script again, and copy the new files over the old ones (see [Installing](#installing)).

### 29 December 2026: second beta

This update changes patches 1 and 2. Patch 3 (sound) stays the same. Copy both folders again, because they belong together. An
earlier build with most of these changes is being played on a real Vita now, and the first impression is that it runs clearly
better. We have not measured it yet. This exact version has only been tested in an emulator.

**Speed**
- Characters, enemies, weapons and parts of the levels use fewer triangles, mostly in the distance.
- Many walls in Raid mode get a shorter graphics program.

**Picture**
- New light in every stage: darker corners, moonlight only where the moon can be seen, and light
  that bounces off coloured surfaces. Dark places stay dark.
- Many walls and floors look less flat, because their bumps are now painted into the texture.
- Large surfaces such as the ground stay sharp further away.

**Fixes**
- The frame rate could drop to 4 or 5 when a spider lost its position while climbing. We think a division by zero in the original
  game causes this. The fix has only been tested in an emulator so far.

**Space:** patch 1 now takes about 245 MB on the memory card, patch 2 about 1 GB.

**Scripts**
- The files for the light maps are new. Please delete the old `tools` folder instead of copying the new one over it.

### 29 December 2026: first beta

- The first public version of the three patches: [optimizations](#1-optimizations), [better textures](#2-better-textures) and
  [better sound](#3-better-sound), plus the [new icon](#optional-new-icon).
- Scripts that make the files from your own copies of the game.

## About these patches

Unofficial patches for the official PlayStation Vita version of Resident Evil Revelations 2. They make the game run faster,
fix many of its bugs, and give it back textures and sounds closer to the PC version.

There are three patches and an optional icon, so you can take only what you want:

| | Patch | What it does | Needed? |
|---|---|---|---|
| 1 | [Optimizations](#1-optimizations) | Higher frame rate, shorter loading, bug fixes, shadows | Yes, the other two need it |
| 2 | [Better textures](#2-better-textures) | Sharper textures, light maps and the colours of each stage, from the PC version | Optional |
| 3 | [Better sound](#3-better-sound) | Clearer voices and effects, from the PC version | Optional |
| + | [New icon](#optional-new-icon) | A LiveArea icon that is not squished | Optional |

> **This is a beta.** The patches are unfinished and still change often. Only Episode 1 has been played to the end on a real
> Vita, and only small parts of the later episodes and Raid mode. Expect bugs, and possibly crashes. **Back up your save before
> you install anything.** What works so far is listed under [Status](#status), and the steps are under
> [Installing](#installing). If something breaks, please [report it](#reporting-a-problem).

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

The better textures and sounds are the PC version's own. They can't be shared here, so the scripts in `tools` make both patches on your
PC, from your copy. Patch 1 also needs a changed copy of the Vita game's program, made from yours in the same way. What the
scripts make is yours alone: never share it.

Other regions and versions of the Vita game are not supported. The patches rely on exact places in the program of this one.

## 1. Optimizations

**Speed.** The Vita version draws far more than you can see. This patch leaves that out:

- Walls, rooms, objects and enemies hidden behind other things are not drawn. What is visible from where was worked out in advance.
- Characters, enemies, objects and parts of the levels in the distance use fewer triangles.
- Lamps that don't reach a surface are no longer calculated for it.
- Work that one processor core did alone is shared with the others.
- Effects outside your view are updated less often, and distant ones are drawn more simply. Scoped weapons still show them in full.
- When the graphics chip can't keep up, the 3D picture gets slightly narrower for that moment, by up to 9 %.

**Loading.** Starting the game to the first level took 129 seconds. It now takes 54. The hitch at checkpoints is gone.

**Fixes and additions:**

- The game could freeze while loading. This is fixed.
- Characters have shadows. The Vita version had none.
- Blood no longer glows in dark rooms.
- Characters are lit by the lamps around them, and the flashlight has a softer edge.
- Pieces of broken boxes no longer hang in the air.
- New light in the levels, with darker corners and light that bounces off coloured surfaces (part of it comes with patch 2).
- Sounds start on time more often in busy scenes.
- The logo on the title screen is sharper.
- The security camera look in the opening cutscene is back.

The patch is meant to leave enemy behaviour, damage and difficulty exactly as they are.

The causes of these problems, and the others we found, are described under
[What was wrong with the game](#what-was-wrong-with-the-game-and-how-we-fixed-it).

## 2. Better textures

The Vita version's textures are 2 to 8 times smaller than the PC's.

- Sharper textures for rooms, objects, glass and clothes, as far as the Vita's memory allows.
- Bumps painted into many walls and floors, so they look less flat.
- Sharper light maps, with darker corners where walls and floors meet. The corners are stronger than on the PC, as a style
  choice.
- The colours of each stage. The PC version has them, the Vita version left them out, so dark areas looked grey. When you
  walk from one area to the next, the colours now change gradually.
- Better light on people in 42 cutscenes. On the PC, the artists placed extra lamps for each shot, such as a soft light on the
  face or a bright edge along the hair. Most of them were left out on the Vita, and the patch brings them back. The rest of the game
  keeps its normal light, and cutscenes that are finished videos don't change. Seen on a Vita in Episode 1 only.
- Repaired surfaces where a texture was stretched into stripes, such as door frames and pipes. The PC version has this fault
  too.

Faces, hair and hands stay as they are.

**Space:** about 1 GB on the memory card for all episodes and Raid mode at the moment.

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

It is separate from the three patches and changes nothing in the game (see
[how to install it](#installing-the-icon-optional)). A script makes it from your own copies of the Vita
and PC versions, because it consists of the game's art.

## What was wrong with the game, and how we fixed it

These are the problems we found in the Vita version, what causes them, and what the patches do. Unless noted, the fix is part of
patch 1. Most of the fixes have been played on a real Vita in Episode 1. For the later episodes and most of Raid mode, we have
only tested in the Vita3K emulator so far.

### Speed

Many places ran at only 15 to 20 frames per second, and the slowest rooms at 13 to 16. There was no single cause. In calm rooms
the graphics chip was the limit, in fights the processor.

| Problem | Cause | What we did |
|---|---|---|
| Rooms behind walls are drawn | 24 stages have lists for hiding them, but those never work: the game compares the name of the room part with the name of its type, so nothing ever matches | We calculated in advance what can be seen from every spot, and the game skips the rest. In one heavy spot, 58,765 of 75,046 triangles were not needed |
| Every lamp is calculated for every surface near it | The game only checks a rough distance | Lamps that don't reach a surface are left out, and the surface gets a shorter graphics program |
| Far characters are drawn in more detail than you can see | The game switches to its simpler models only from 8 to 10 metres | They are used from 6 metres, where the small screen hardly shows the difference |
| One processor core does most of the work while the others wait | Much of the work runs only on the main thread. When it does ask the others for help, it waits even for a helper that found nothing to do | More work is shared, and the main thread no longer waits for helpers that have nothing to do |
| The game goes through the same long lists again and again | Every kind of object has its own list, and most are empty. In every frame the game still asks each list several times whether it has something to move or to draw, and calls functions that do nothing | Each list is walked once and the empty calls are left out. The result was compared with the game's own, list by list, without a difference. Not measured on a Vita yet |
| Effects cost time even when nobody can see them | Sparks, dust and smoke are moved in every frame, in every direction | Unseen ones are updated less often |
| Things that don't move are recalculated in every frame | The game doesn't check whether anything has changed | Objects at rest take a much shorter step |
| Frame rate drops near machines with blades | They delete and rebuild their hit areas in every frame, near or far | Far away, this is done less often |
| The main menu runs at about 15 frames per second | TV noise and other effects are calculated for every point of the whole screen | The picture behind them is drawn smaller, with shorter graphics programs. It now runs at about 30, measured on a Vita |
| Walls between you and a sound are looked up again in every frame | The game does this for every sound that is playing, to muffle it | The answer is kept for a few frames while you and the sound hardly move. What enemies hear is not changed. Not measured on a Vita yet |

This brought most places in Episode 1 to 23 to 30 frames per second (measured on a Vita, details under [Status](#status)).

### Loading, freezes and crashes

| Problem | Cause | What we did |
|---|---|---|
| Very long loading: 129 seconds from the start to the first level | The game reads 4 KB at a time, with several file operations for each piece, and one thread does all the unpacking. The first level also unpacks 30,496 graphics programs, of which only a small part is ever used | Files stay open, larger pieces are read, more threads unpack, and many programs are only unpacked when they are first needed. Now 54 seconds, measured on a Vita |
| The game freezes while loading | Two threads signal each other. If the timing is unlucky, one deletes the other's "done" signal and then waits for it forever | The signal is no longer deleted. The fix is four bytes long |
| Stop of up to 3 seconds between two levels | To remove about 3,200 graphics programs from memory, the game goes through its whole list of programs again for each one | The list is read once. Not measured on a Vita yet |
| Short stop before some cutscenes | For every value a cutscene moves, the game builds the full list of an object's properties, takes one entry and throws the list away. The opening scene does this 214 times for 25 objects | The list is built once and used for all values in a row that belong to the same object, about 7 times fewer lists. Not measured on a Vita yet |
| Short freeze at checkpoints | The save is copied several times and checked with a slow calculation, all within one frame | The game makes one copy, and the rest happens in the background. The saved file is the same |
| The loading screen never ends at doors that need both characters, and enemies keep attacking behind it | If a character is hit or grabbed at the wrong moment, the door gives up but never removes the loading screen. We found this by reading the code; it fits what we saw on the Vita | The loading screen is removed in that case too. Where such a door leads to the next stage, the game also pauses until loading is done |
| Rare crash when changing areas | An effect that survives the change still uses the colours of an area that is already deleted | The link to the deleted area is removed |

### Picture

| Problem | Cause | What we did |
|---|---|---|
| Blurry textures | They are 2 to 8 times smaller than on the PC | Patch 2 brings back larger ones, as far as the memory allows |
| Blurry sky, and distant trees that look like blobs | The sky is stored at half size. The tree shapes were our own mistake: our repair for nets made their branches too thick | Patch 2 has the PC's sky, and trees with a soft edge. Not seen on a Vita yet |
| Stripes in dark skies and shadows | The screen has too few steps between dark colours | Fine noise, too weak to notice, breaks up the stripes. Some stay, because they are part of the textures. Not seen on a Vita yet |
| Nets and grates turn into dots from a distance | The wire is lost in the smaller copies of the texture | Patch 2 contains new small copies that keep the wire, also for branches, barbed wire and chains |
| Textures stretched into stripes on door frames, beams and pipes | These surfaces got a strip of the texture only a few pixels wide. The PC version has the same mistake | They get a proper piece of the texture (patch 2) |
| Grass or mud ends in a straight line | The upper ground layer is still fully visible where it stops | It fades out at its edge. Not checked by eye in the later stages yet |
| Dark areas look grey | The colour settings of each stage were left out | Patch 2 brings back the PC's |
| Characters have no shadows | They were removed for the Vita | We added simple ones that fall away from the lamps |
| Characters look flat, or black beside a bright lamp | An even light, 5 to 20 times stronger than on the PC, hides their shape, and most lamps light only the room | Less even light, and the light of the room now reaches the characters |
| Characters look flat in cutscenes | Most of the lamps the artists placed for each shot were left out | Patch 2 brings back the PC's lamps while such a scene runs, a little softer |
| The view through a security camera looks like any other shot | The scan lines over the picture were left out | They are back in the shots that have them on the PC. Not seen on a Vita yet |
| Blood glows in the dark | It ignores the light around it | It takes on the light of its surroundings |
| Hits look like a red cloud | About 30 small 3D pieces and red smoke at once | Smaller, thinner pieces. Not seen on a Vita yet |
| The flashlight has a hard edge | Its light doesn't fade out | A softer edge with faint rings, like a real flashlight |
| Pieces of broken boxes hang in the air | They collide as full rectangles, even where the wood is broken off, so one piece rests on another's empty corner | The collision shapes of the worst pieces now fit the wood |

### Sound

| Problem | Cause | What we did |
|---|---|---|
| Voices and effects sound muffled | They are stored at 12 kHz, so everything above 6 kHz is missing | Patch 3 replaces them with the PC's at 24 kHz. We had to write our own encoder for the Vita's sound format |
| Sounds start late or not at all in busy scenes | The sound thread gets its turn only when the graphics and game threads leave a gap | It gets its turn earlier. In a long session on a Vita, it had to wait longer than 10 milliseconds in 1.8 % of its turns instead of 9.4 %. Whether every late sound is gone, we can't say yet |

### Mistakes of our own

Changing this much also broke things. We found and fixed these on the way:

- **Better sound at 48 kHz was too much for the Vita.** It crackled, then went silent. That is why patch 3 uses 24 kHz.
- **Voice lines that stopped halfway.** Our sound encoder used options of the format that Sony's own files never use. The PC
  played them, but on the Vita the rest of the line was silent. We made all sounds again without those options, and some lines
  were still cut off. We then found another difference: at pauses inside a line, Sony's encoder fills leftover space in its own
  way, and ours did not. The encoder here does it like Sony's. We have not confirmed on a Vita yet that no line is cut off now.
- **Larger textures used up the memory needed for saving.** The patch now always keeps some free.
- **A freeze after loading a save.** It was probably caused by our code for doors, where two threads waited for each other. It
  was corrected and has not come back so far.
- **Enemies without an upper body.** One of our shortcuts skipped too much, so we removed it.
- **Burnt-out light with the PC's textures.** The PC's baked light is several times brighter in the lit spots than the Vita's.
  We soften it. Raid mode was forgotten at first and got the same fix later.
- **Missing pieces in two Raid stages.** Two of our lists of hidden rooms treated surfaces as walls that are never drawn. We found
  this by calculation before anyone played with them, and took both lists out until they are corrected.

What we have not solved yet is listed under [Known problems](#status).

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
| Episodes 2 to 4 and the extra episodes | Yes, except the open areas | Only the start of Episode 2 |
| Raid mode | In progress | Briefly |
| Co-op and online Raid | See below | No, we only have one Vita |

**Known problems:**

- A steady 30 frames per second is not reached yet, mostly in fights with many enemies.
- Large open areas are slower than the rest. In the fishing village at the start of Episode 2, we measured 24 frames per second in
  the middle of the range, and less in big fights.
- A partner or another friendly character may be invisible after loading a save, until you turn away and back again. We are looking
  into it.
- The Raid results screen was still slow (about 21 frames per second) when we last measured it.
- Edges look jagged: the game draws its 3D picture at 720x408 and enlarges it.
- Some sounds may still start late, or a voice line may end early.
- **Playing with another person has not been tested at all.** We only have one Vita, so nobody has tried co-op or online
  Raid with these patches yet. Changes that could make the two consoles disagree about enemies or objects are meant to
  switch themselves off during a network game, but we could not check that. If you play together, please
  [tell us how it went](#playing-with-another-person), even if everything worked.

## Installing

> **Beta:** these steps have not been tried by anyone but us yet. If a script stops or a step is unclear, please
> [open an issue](#reporting-a-problem) with the full message it shows.

There are two ways to install, plus the optional icon:

| Way | What it does | Tested on a real Vita |
|---|---|---|
| [A. With rePatch](#way-a-with-repatch-recommended) | Puts the patches next to the game. The game's own files stay untouched, and undoing it is easy | Yes, this is how we play |
| [B. Into the game](#way-b-into-the-game-to-save-space-experimental) | Way A, and then replaces the game's big data file with a smaller one. Saves about 0.8 GB | **No** |
| [Icon](#installing-the-icon-optional) | Changes only the picture on the home screen | Yes, installed on ours |

### Before you start

You need:

- a PS Vita on HENkaku/Ensō (PS TV is not tested), with [VitaShell](https://github.com/TheOfficialFloW/VitaShell);
- the [rePatch](https://github.com/SonicMastr/rePatch-reLoaded) plugin, installed as its own page describes;
- the game with update 1.04, and for patches 2 and 3 the PC version, as listed under
  [No game files included](#no-game-files-included);
- a PC to run the scripts, and a way to copy files to the Vita (VitaShell's USB or FTP connection);
- on that PC: Python 3.9 or newer, numpy for patch 2, and ffmpeg plus a C compiler (gcc or clang) for patch 3. About 1.7 GB of
  free space;
- up to about 1.5 GB of free space on `ux0:` for all three patches.

Then:

1. **Back up your save.**
2. **Turn VitaGrafix off for this game.** It was off in all our tests, and both change the picture size.
3. **Close the game completely.** Don't copy anything while it is running or suspended.

### Way A: with rePatch (recommended)

**1. Make the files on your PC.** Two parts of the patches can't be in this repository, because they consist of the game: the
changed game program (`eboot.bin`) and the better textures and sounds. The scripts make them from your own files. You need:

| File | What it is |
|---|---|
| `eboot.bin` | The **decrypted** program of PCSE00608 from update 1.04, not the one from the base game. As an `.elf` it is 28,320,948 bytes, as an uncompressed `eboot.bin` 28,325,044 bytes. Both work |
| The folder of the PC game | The one with `nativePCNext` in it. Only for patches 2 and 3 |

Then:

1. On this page, press **Code > Download ZIP** and unpack it.
2. Put your `eboot.bin` into the unpacked folder, next to `README.md`.
3. Open a terminal in that folder and run **one** of these commands:

All three patches (put in the path of your PC game):

```
python3 tools/make_all.py eboot.bin "C:/Games/Resident Evil Revelations 2" output
```

Only the optimizations, without the PC game:

```
python3 tools/make_all.py eboot.bin - output 1
```

On Windows, write `python` instead of `python3`. All three patches take about 15 to 45 minutes, patch 1 alone only a few seconds.
At the end, the script says `All files are there`. If your `eboot.bin` is still encrypted or from another version, it stops
and says so, and writes nothing.

The scripts only read your copies of the game. They make one folder for each patch, with the same layout as the Vita's `ux0:`:

```
1-optimizations/
  rePatch/PCSE00608/eboot.bin            your game program, changed
  rePatch/PCSE00608/rer2perf.suprx       the patch itself
  data/rer2perf/                         its tables and switch files
2-textures/
  data/rer2perf/tex/                     the better textures
  data/rer2perf/tex.txt                  switches them on
  data/rer2perf/scenes.bin               the lamps for the cutscenes
3-sound/
  data/rer2perf/snd.bin                  the better sounds
  data/rer2perf/sndpk.txt                switches them on
```

This shows the main files only. The folders contain a few more. The folders `1-optimizations`, `2-textures` and `3-sound` in this
repository are **not complete** by themselves: always install from `output`.

**2. Copy patch 1.** Copy the contents of `1-optimizations` to `ux0:`. If the Vita asks whether to merge folders, say yes. You
should now have:

- `ux0:rePatch/PCSE00608/eboot.bin`
- `ux0:rePatch/PCSE00608/rer2perf.suprx`
- `ux0:data/rer2perf/`

You don't need to add anything to the taiHEN `config.txt` apart from rePatch itself.

**3. Start the game once.** If it reaches the main menu, close it again and continue.

**4. Copy patch 2 and patch 3, if you want them.** Copy the contents of each folder to `ux0:` in the same way. Always copy the
whole `tex` folder: its files share textures with each other, so a missing file also affects other stages.

**To update,** close the game and copy the new files over the old ones. `eboot.bin` and `rer2perf.suprx` belong together, so
always replace both.

**To undo it,** close the game and delete:

| To remove | Delete |
|---|---|
| Better textures | `ux0:data/rer2perf/tex/` and `ux0:data/rer2perf/tex.txt` |
| Better light in cutscenes | `ux0:data/rer2perf/scenes.bin` |
| New light in the levels | `ux0:data/rer2perf/ptl.txt` |
| Simpler models in the distance (if you see holes in one) | `ux0:data/rer2perf/lean.txt` and `ux0:data/rer2perf/lev.txt` |
| Better sound | `ux0:data/rer2perf/snd.bin` and `ux0:data/rer2perf/sndpk.txt` |
| Everything | `ux0:rePatch/PCSE00608/` and `ux0:data/rer2perf/` |

If you use other rePatch mods for this game, delete only our two files from `ux0:rePatch/PCSE00608/`.

### Way B: into the game, to save space (experimental)

> **Not tested on a real Vita yet.** Use way A unless you are short of space and can reinstall the game.

The game's data file, `package.dat`, still holds 0.8 GB of old files that update 1.04 has replaced. A script makes a copy
without them: 1.62 GB instead of 2.45 GB. Nothing the updated game uses is left out.

The better textures and sounds still stay in `ux0:data/rer2perf/`. They are too big for the memory the game sets aside for its
own files, so our patch has to load them. The low-quality ones stay in the game, because it falls back on them when a better one
doesn't fit.

You can't simply copy the file into the game's folder: the Vita normally keeps installed games encrypted. The smaller file
therefore goes through rePatch too.

1. Install way A and check that the game runs.
2. Make sure you have 1.7 GB free. You only need it until step 6.
3. Make the smaller file on your PC. The script writes `package.dat` and `toc.dat`, which belong together.
4. Copy both to `ux0:rePatch/PCSE00608/nativePSVita/arc/`.
5. **Rename** the original `ux0:app/PCSE00608/nativePSVita/arc/package.dat` to `package.old`. Don't delete it yet.
6. Start the game and load a save. **Only if everything works,** delete `package.old`. This is what frees the space.

**To undo it before step 6,** give the original its name back and delete the two files from the rePatch folder. **After step 6,**
you have to reinstall the game and update 1.04. Your save is stored separately, but keep the backup.

### Installing the icon (optional)

The icon works with or without the patches.

1. Make `icon0.png` with the script on your PC.
2. In VitaShell, open `ur0:appmeta/PCSE00608/` and copy the old `icon0.png` somewhere safe.
3. Copy the new `icon0.png` into that folder, over the old one.
4. If the home screen still shows the old icon, restart the Vita.

**To undo it,** copy the old `icon0.png` back. Reinstalling the game may also bring the old icon back.

### If something goes wrong

- **The game doesn't start:** delete the two files from `ux0:rePatch/PCSE00608/`. The game then runs as it did before.
- **It runs, but nothing has changed:** check that rePatch is active, and that the folder name is exactly `PCSE00608`.
- **Only one thing is wrong:** remove patch 2 or 3 first, to see which patch causes it. Then
  [report it](#reporting-a-problem).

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

- which of the three patches you use, and whether you installed them the first or the second way (A or B);
- the date or version of the beta you downloaded;
- your Vita model, firmware, clock speeds and other plugins;
- the episode or Raid mission, and roughly where you were;
- what you did and what happened, with a screenshot if something looks wrong.

Please say if it also happens without the patches.

### Playing with another person

Please also include:

- whether both players had the patches, or only one, and which version each of you used;
- who started the game and who joined;
- what was different on the two Vitas: for example an enemy that was dead for one player and alive for the other, an item box or
  door that was open on only one side, a player standing in the wrong place, or different results at the end of a mission;
- whether the connection was lost, and what happened just before.

If you can, try the same mission once more with the patches removed from both Vitas. That shows whether the patches cause it.

## Credits

- Capcom, for the game.
- [VitaSDK](https://vitasdk.org), which the module is built with.
- [rePatch](https://github.com/SonicMastr/rePatch-reLoaded), which loads the changed files.
- [Vita3K](https://vita3k.org), used for most of the testing.
- [LibAtrac9](https://github.com/Thealexbarney/LibAtrac9) by Alex Barney, the basis of our sound encoder.

This is a fan project. It is not connected to or endorsed by Capcom or Sony. Resident Evil is a trademark of Capcom.
