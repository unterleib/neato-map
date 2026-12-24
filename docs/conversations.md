# Conversations between the two robots

While both robots clean, they talk to each other: a short scripted dialogue
(5-7 lines) about coffee after work, the socks under the sofa, the
telenovela ... Home Assistant knows who says which line, so it plays them in
turn on the two MP3 players. Status 2026-12-24: **all 62 lines generated and
leveled**, waiting for the owner to listen. Nothing flashed, nothing created
in HA.

## Dialogues
Texts: `phrases/conversations.txt` (`{name1}` / `{name2}` = the robots'
spoken names). Same characters and voices as the phrases
([voice-phrases.md](voice-phrases.md)): vacuum1 grumpy and deadpan (voice
v2), vacuum2 cheerful and feisty.

| No. | Topic | Lines |
|---|---|---|
| 10 | Coffee after work | 7 |
| 11 | The socks under the sofa | 6 |
| 12 | Who cleans better | 6 |
| 13 | The telenovela tonight | 7 |
| 14 | Battery check | 6 |
| 15 | One little dance | 7 |
| 60 | Birthday (theme 10) | 6 |
| 61 | Christmas (theme 11) | 6 |
| 62 | New Year (theme 12) | 5 |
| 66 | Halloween / Día de Muertos (theme 16) | 6 |

62 lines: 33 for vacuum1, 29 for vacuum2.

## SD card
Each robot's card holds only its OWN lines, twice:

```
/ADVERT/0DDL.mp3   line L of dialogue DD, said over the running tune
/MP3/0DDL.mp3      same file, used when no tune is playing
```

Example: dialogue 10 line 3 = `0103.mp3`. Numbers 0101-0999 are free: the
default phrases use `/ADVERT/0001`-`0099`, themes `1000`-`2999`
([themes.md](themes.md)). Dialogue numbers: 10-59 everyday, 60-79 themed
(50 + theme folder). Up to 9 lines per dialogue.

## Robot (ESPHome)
New action `esphome.<name>_say_line` with `n` = dialogue*10 + line.
Over a tune it plays `/ADVERT/0nnn.mp3` (the tune pauses and resumes), with
nothing playing `/MP3/0nnn.mp3`. The `talk_<name>` switch mutes it like the
phrases. No new pins.

## Home Assistant (`homeassistant/conversations.yaml`)
- **Helper** `input_boolean.neatos_conversation`: on while they talk. The
  random phrase automation skips its phrase while it is on (or ignores it
  after 5 min, in case HA restarted mid-dialogue).
- **Script** `script.neatos_conversation`: holds the dialogue table
  (`[robot, line, seconds]` per line). Picks a dialogue (on a theme day with
  a themed dialogue: that one at 60 %, else a random everyday one), turns the
  helper on, waits 8 s so a random phrase that is playing ends, then sends
  each line to the right robot and waits the line's length + 0.7 s before
  the next. Before every line it checks that both robots still clean; if one
  docks, pauses or fails, the rest is dropped and the helper goes off.
- **Automation** "Neatos - Conversation while cleaning" (create disabled):
  when both robots clean (1 min after the second one starts), first
  dialogue after 3-8 min, a second one 15-25 min later if both still clean.
  Never more than 2 per run.

### Why line lengths instead of the BUSY pin
BUSY stays low during an advert, because the tune resumes right after it,
so it cannot tell when a line over a tune ends. The script waits each line's
real length instead. The table holds the measured lengths of the 2026-12-24
files; after re-making any line run

```
python3 tools/line_lengths.py <card_vacuum1>/MP3 <card_vacuum2>/MP3
```

(any computer with Python 3 and ffmpeg) and paste its output over the
`dialogues:` table.

## Making the audio (after the texts are approved)
Higgsfield `qwen_audio_tts`, same recipes as the phrases, about 0.03 credits
per line: 62 lines = about 2 credits. Order: 1 test line per robot, owner
approves, then one dialogue at a time. Level with `tools/level_phrases.py`
(-13 LUFS), then rename to `0DDL.mp3` and copy to `/ADVERT` and `/MP3`.
Open point: ADVERT (phrase over a running tune) is not yet confirmed on the
bench.
