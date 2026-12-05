# Building a robot's SD card

How one robot's microSD card is assembled from the files made so far. Audio
files are never in this repo (no rights to publish them); they live on the
builder's computer. Folder meanings: [audio.md](audio.md),
[themes.md](themes.md), [conversations.md](conversations.md).

## 1. Put the files in one folder (DFPlayer layout)
```
<robot>_sd/
  01/001.mp3 ..        default tunes (until whistled tunes exist: test tones
                       from tests/sd_test_tones.py)
  02/001.mp3 ..        default phrases           (tools/level_phrases.py)
  11/101.mp3 ..        theme 11 phrases          (level_phrases.py --theme 11)
  ADVERT/0001.mp3 ..   default phrases again (4 digits)
  ADVERT/1101.mp3 ..   theme 11 phrases again
  MP3/0101.mp3 ..      conversation lines (only once they exist)
```
Every file -12.5 LUFS (the level tools do this). Each robot gets only its own
voice. A theme without tunes simply uses `/01`.

## 2. Format the card (macOS)
Disk Utility > View > Show All Devices > select the card device > Erase:
Format **MS-DOS (FAT)** (= FAT32), Scheme **Master Boot Record**. One
partition. Cards up to 32 GB.

## 3. Copy (macOS Terminal)
```
bash tools/copy_sd_card.sh <robot>_sd <CARD_NAME>
```
It refuses a card that is not FAT32 or not removable, asks before deleting the
card's contents, turns Spotlight off for the card, copies folder by folder in
sorted order without extended attributes, deletes `._*`, `.DS_Store`,
`.fseventsd`, `.Spotlight-V100`, compares file counts per folder and ejects.

Why: the DFPlayer counts macOS `._*` files as tracks, and some commands use
the order files were written to the FAT, not their names. Sorted copy keeps
both the same.

## 4. Device YAML
`tune_count` = files in `/01`, `phrase_count` = files in `/02`. Theme counts
are sent at run time with `esphome.<name>_set_theme` (themes.md), e.g. theme
11 with 8 phrases and no theme tunes:
`folder: 11, tunes: 0, phrases: 8, mix: 70`.

## Status per card (2026-12-05)
| | /01 tunes | /02 phrases | theme phrases | conversations |
|---|---|---|---|---|
| vacuum1 | 4 test tones | 16 | 11: 8 of 8 (Christmas) | none |
| vacuum2 | 4 test tones | 16 | none | none |
