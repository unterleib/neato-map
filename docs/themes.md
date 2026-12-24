# Themes: holidays, seasons and birthdays

Over the year the robots switch to themed music and themed phrases. Each
robot keeps its own character (vacuum1 grumpy, vacuum2 cheerful); only the
topic changes. Status 2026-12-24: **all themed phrases generated and leveled
for both robots**, waiting for the owner to listen. Nothing is flashed yet.

## Priority
**Birthday today > holiday (by date) > season > default.**

| Folder | Theme | When | Tunes | Phrases per robot | Theme phrase share |
|---|---|---|---|---|---|
| 01 / 02 | Default | any other day | default tunes | 16 (`/02`) | - |
| 10 | Birthday | a calendar event today with "birthday" / "cumple" / "geburtstag" | 1 | 8 | 80 % |
| 11 | Christmas (Navidad, Reyes) | Dec 1-30 and Jan 2-6 | 4 | 8 | 70 % |
| 12 | New Year | Dec 31 - Jan 1 | 1 | 8 | 70 % |
| 13 | Valentine's Day | Feb 13-14 | 2 | 8 | 70 % |
| 14 | Fiesta Mexicana | May 5, Sep 15-16 | 3 | 8 | 70 % |
| 15 | Fourth of July | Jul 3-4 | 3 | 8 | 70 % |
| 16 | Halloween + Día de Muertos | Oct 25 - Nov 2 | 4 | 8 | 70 % |
| 17 | Thanksgiving | 4th Thursday of Nov + Friday | 2 | 8 | 70 % |
| 20 | Hurricane season (summer) | Jun 1 - Nov 30 | default tunes | 6 | 30 % |
| 21 | Snowbird season (mild winter) | Jan 7 - Apr 15 | default tunes | 6 | 30 % |

"Theme phrase share": a random phrase is themed this often; the rest are the
robot's default phrases, so the character never disappears and small theme
sets do not repeat too much. Seasons only add phrases and keep the default
tunes. Folders 18-19 and 22-29 are free for more themes (Easter, carnival,
Hispanic Heritage Month ...).

Phrase texts: `phrases/themes_vacuum1.txt`, `phrases/themes_vacuum2.txt`
(76 per robot). Same folder and phrase numbers on both robots; each robot's
SD card has its own voice.

## SD card layout
The DFPlayer allows folders 01-99 with files 001-255, and one `/ADVERT`
folder (4-digit names, used to say a phrase over a running tune).

```
/01/001.mp3 ..          default tunes
/02/001.mp3 ..          default phrases
/NN/001.mp3 .. 099.mp3  theme NN tunes
/NN/101.mp3 .. 199.mp3  theme NN phrases (phrase 1 = 101.mp3)
/ADVERT/0001.mp3 ..     default phrases (same as /02)
/ADVERT/NNPP.mp3        theme NN phrase PP (same as /NN/1PP.mp3)
```

Example: Christmas (11) phrase 3 = `/11/103.mp3` and `/ADVERT/1103.mp3`.
That is why theme folders are 10-29 and a theme has at most 99 phrases: the
ADVERT number `NN*100 + PP` must stay below 3000.

Make the files with the tools (any computer with Python 3 and ffmpeg):

```
# phrases: raw TTS mp3s of ONE theme, sorted 001.mp3 ..
python3 tools/level_phrases.py <raw_dir> <sd_dir> --theme 11
# tunes: music files of ONE theme
python3 tools/level_tunes.py <raw_dir> <sd_dir> --folder 11 --min-seconds 180
```

Both level to -12.5 LUFS like the rest of the card. `level_tunes.py` repeats
short pieces (Happy Birthday is ~20 s) until they last at least
`--min-seconds`. On a Mac run `dot_clean -m /Volumes/<CARD>` after copying.

## Music (public domain only)
First version: existing recordings, not whistled. Whistled versions
(local `whistle.py`) replace them later, same folder and numbers.

Both the **composition** and the **recording** must be free to use. Good
sources: Musopen (CC0 / public-domain recordings), Wikimedia Commons (check
each file's licence), Internet Archive 78 rpm recordings from 1925 or earlier
(public domain in the US). Or render a public-domain score/MIDI yourself.
Modern recordings of old songs are usually **not** free.

| Folder | Tunes |
|---|---|
| 10 | Happy Birthday to You (US public domain since the 2015 court ruling), Las Mañanitas (traditional) |
| 11 | Noche de Paz (Silent Night, 1818), Campana sobre campana, Los peces en el río (traditional villancicos). Not "Feliz Navidad" (copyrighted) |
| 12 | Auld Lang Syne (traditional) |
| 13 | La Paloma (Yradier, 1863), Cielito Lindo (1882) |
| 14 | Jarabe Tapatío, La Bamba (traditional son jarocho melody), La Cucaracha (traditional) |
| 15 | The Stars and Stripes Forever (Sousa 1896), The Washington Post (Sousa 1889), Yankee Doodle |
| 16 | La Llorona (traditional), Danse Macabre (Saint-Saëns 1874), In the Hall of the Mountain King (Grieg 1875), Funeral March of a Marionette (Gounod 1872) |
| 17 | Over the River and Through the Wood (1844), We Gather Together (hymn, 1597 tune) |

## Home Assistant
File: `homeassistant/audio_themes.yaml` (all made in the HA UI).

1. Helper toggle `input_boolean.neatos_birthday_today`.
2. Automation **Birthday check**: every hour and at HA start it reads today's
   events from your calendars (`calendar.get_events`). An event whose title,
   description or location contains "birthday", "cumple" or "geburtstag"
   turns the toggle on for the day. Timed and all-day events both work.
   Birthdays without one of those words are not seen: rename them or add the
   word to the description.
3. Template sensor helper `sensor.neatos_audio_theme`: today's theme name from
   the toggle and the date table above (Thanksgiving is computed).
4. Script `script.neatos_set_audio_theme` (field `robot`): holds the **theme
   table** (folder, tunes, phrases, share) and calls
   `esphome.<robot>_set_theme`. Update the counts here after adding files.
5. Automation **Send audio theme**: on every theme change, runs the script for
   both robots. The whistle automation (`audio_automations.yaml`) also runs it
   at every clean start, so a robot that was offline catches up.

## Robot (ESPHome, `esphome/neato_audio.yaml`)
New action `esphome.<name>_set_theme` with `folder`, `tunes`, `phrases`,
`mix`. The values survive reboots. New diagnostic sensor
`audio_theme_<name>` shows the active folder (0 = default).
- Tune loop: random tune from `/folder/` when the theme has tunes, else `/01`.
- Random phrase (`say_phrase` with `n: 0`): with `mix` % probability a themed
  phrase (`/ADVERT/NNPP` over a tune, `/NN/1PP` without), else a default one.
- `say_phrase` with `n` > 0 still plays default phrase `n`.
- Invalid folder (not 10-29) = default. No new pins or parts.

## Phrase audio (cost)
Same voice recipes as the default phrases ([voice-phrases.md](voice-phrases.md)),
Higgsfield `qwen_audio_tts`, about 0.02 credits per phrase: 152 phrases
(76 per robot) = about 3 credits. Order: 1 test phrase per robot, owner
approves, then the full set in groups of 6. Downloads must run on a normal
computer (the cloud environment can't fetch the result links).
