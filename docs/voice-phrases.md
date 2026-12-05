# Voices and phrases

Each robot has its own spoken character. The phrases are short MP3s on the
DFPlayer SD card (`/02/NNN.mp3` and the same files as `/ADVERT/0NNN.mp3`,
see [audio.md](audio.md)). They are made once with a cloud TTS service and
then leveled locally; nothing runs on the robot except playback.

The MP3s themselves are **not** in this repo (no audio files are, see
`.gitignore`). Only the texts and recipes are, so anyone can make their own.

## Characters

| Robot | Character | Phrases |
|---|---|---|
| vacuum1 | Grumpy, tired older housekeeper. Low, raspy, flat deadpan, very heavy Spanish accent, broken English. | 16 |
| vacuum2 | Cheerful, chatty, loves her job, with a feisty jab now and then. Warm, bright voice, heavy Spanish accent. | 16 |

Both speak broken English mixed with easy, well-known Spanish words (mira,
señor, gracias, por favor, Dios mío) and a few mild Spanish swear words
(coño, carajo, mierda, cabrón).

## Voice recipes (how to make more phrases in the same voice)

There is no trained or cloned voice. Each voice is a fixed recipe: a built-in
preset voice, a text description, and a fixed seed. The same recipe gives the
same voice every time.

Service: Higgsfield, model `qwen_audio_tts` (Qwen Audio 3.0 TTS Flash),
about 0.02 credits per phrase (2026-11-30). Format `mp3`, `language: en`.

| | vacuum1 | vacuum2 |
|---|---|---|
| `voice_type` | `preset` | `preset` |
| `voice_id` | `75e72cd5-011b-4130-a474-e8b1ab341f04` | `023ebf5e-1970-40d8-825c-a5ef6a1dd4ff` |
| `seed` | `7` | `11` |
| `instruction` | `Older woman, low raspy voice, very heavy Spanish accent, broken English, Spanish vowels, deadpan, tired, blunt, drawn-out` | `Middle-aged Latina woman, warm bright voice, very heavy Spanish accent, broken English, cheerful, enthusiastic, playful, lively` |

`instruction` is limited to 128 characters. Higgsfield runs at most 6 jobs at
once; submit larger sets in groups of 6.

### vacuum1 voice v2 (2026-12-05, used for themed phrases)
The first recipe drifted to an American accent on new lines. The owner
picked this one: a native Spanish speaker speaking English, not an English
speaker trying Spanish.

| | vacuum1 v2 |
|---|---|
| `voice_type` / `voice_id` / `seed` | `preset` / `75e72cd5-011b-4130-a474-e8b1ab341f04` / `7` |
| `language` | omitted (auto). The model has no Spanish option; `en` pushes it to an American accent |
| `speech_rate` | `0.85` |
| `instruction` | `Older Latina, native Spanish speaker, learned English late, thick Latin American accent, low raspy, deadpan, tired, blunt` |

## Loudness

Phrases must be as loud as the tunes, because they interrupt them. The tunes
in `/01` measure about -12.5 LUFS; raw TTS output came out around -29 LUFS
(17 dB quieter). Level every new phrase with:

```
python3 tools/level_phrases.py <raw_dir> <sd_dir>
```

(any computer with Python 3 and ffmpeg). It writes `02/NNN.mp3` and
`ADVERT/0NNN.mp3`, numbered in the sorted order of the raw files, at
-13 ± 0.5 LUFS, peaks below -1 dBFS, 44.1 kHz mono 128 kbit/s. Any new tune
must also be leveled to -12.5 LUFS.

After changing the number of phrases, set `phrase_count` in that robot's
device YAML (and in the bench YAML when testing there).

## Phrase lists

Themed phrases (holidays, seasons, birthdays): `phrases/themes_vacuum1.txt`,
`phrases/themes_vacuum2.txt`, see [themes.md](themes.md).

### vacuum1 (grumpy)
| # | Phrase |
|---|---|
| 001 | Ay, coño! I'm cleaning. Move! |
| 002 | No, no, no. Feet up, señor. |
| 003 | Mira, mira! You walk on my clean floor? Carajo. |
| 004 | Is your sock? No es mi problema. Ahora mi problema. |
| 005 | Qué pasa? You never see a robot working? |
| 006 | Vámonos, vámonos. Out of my way, amigo. |
| 007 | Nobody helps. Nobody. Está bien, I do everything. |
| 008 | Five more minutos, then I take my siesta. |
| 009 | Don't look at me. Lift the feet, por favor. |
| 010 | Clean floor. No touch. No walk. No breathe. Comprende? |
| 011 | Sí, sí, I'm going. I'm going. Ay, mi espalda. |
| 012 | Who make this house? So many chair legs. Coño! |
| 013 | Oye! I see you. I always see you. |
| 014 | I work so hard. Nobody says gracias. |
| 015 | Rápido, rápido! Move, loco! |
| 016 | One day I vacuum you, cabrón. |

### vacuum2 (cheerful)
| # | Phrase |
|---|---|
| 001 | ¡Hola, hola! `<vacuum2>` is here! Time to clean! |
| 002 | Ay, qué bonito! Look at this shiny floor! |
| 003 | Vamos, vamos! Dance with me, little dust! |
| 004 | Mmm, crumbs! Delicioso. For me? Gracias! |
| 005 | I love my job. Sí, I really do! |
| 006 | Corner! Ooh, I love a good corner. |
| 007 | Música, por favor! I clean better with música. |
| 008 | Wepa! Another room done! |
| 009 | One more room and then fiesta! |
| 010 | Mi amor, you look beautiful today. The floor too! |
| 011 | Excuse me, mi amor, those feet are in my way! |
| 012 | `<vacuum1>` is grumpy. I am fabulous. |
| 013 | Hey guapo, move the feet or I eat your toes! |
| 014 | Ay, who left this here? Not me, I'm perfect. |
| 015 | Careful, careful! I'm small but I'm fast! |
| 016 | You call this clean? Watch the professional, baby! |

`<vacuum1>` / `<vacuum2>`: put your robots' names here when you generate.

## Tried and dropped
- Preset voices alone (no description): too plain or comic; none had the
  wanted accent.
- Seed Audio 1.5 with a `voice_style` description: failed twice with a server
  error for the chosen preset voice.
- An "elderly, shaky" variant of the vacuum1 voice: rejected by ear.
- Six vacuum1 phrases came out with a British or American accent instead of a
  Spanish one. Regenerating them with a stronger accent description (with and
  without `language: en`) sounded worse, so they were dropped. Phrases with
  many plain English words are the most likely to lose the accent; keep some
  Spanish words in every line.
- vacuum2's set also drifts toward plain English accent in some phrases.
  Accepted by the owner as is (reads as a younger, second-generation
  character). If you want it stronger, regenerate single phrases one at a
  time and check each by ear.
- A phrase about a pet was dropped (no pets in the house). Write phrases that
  fit the home.
- MP3 download links from the TTS service could not be fetched from the
  cloud work environment (proxy). Download them on a normal computer.
- Themed set, 2026-12-05: the first vacuum1 test line ("Feliz Navidad. Now
  move, I have pine needles everywhere.") came out with an American accent
  with the unchanged voice recipe. A retake with a Spanish opener, short
  broken English and a Spanish closer kept the accent and was approved, so
  all vacuum1 themed lines were rewritten in that style. vacuum2's test line
  was fine as written. Cloning the voice from the 16 approved phrases was
  prepared as a fallback (sample built) but not needed.
