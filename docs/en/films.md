[Cloud Nests](../../README.md) · **English** · [Español](../es/films.md) · [Português (Brasil)](../pt/films.md)

# Videos and trailer

The tutorial and the vertical short put the words on screen. The soundtrack contains only original sound effects, no speech or music. Read the transcripts without a player. The VTT files include the effects and can duplicate the on-screen words.

<a name="first-move"></a>

## First move · 01:00

Use the Frog and Cat mission. Start at the top left in the upper garden. B plants Wind; A follows the line straight to Leaf. Either person can point out Sun straight ahead or Drop diagonally below. Only A may plant Sun; only B may plant Drop. At 02:12 A takes Sun back. A couldn’t take Leaf instead: it was in the middle.

[Play along](play.md#first-move) · [Manual and pieces](release.md) · [Transcript](../../media/text/en/cloud-nests-en-tutorial.txt)

The two optional films are supplied as editable sources with posters and accessible text. The manual takes precedence.

## Whose seed is it? · 00:25

The vertical short zooms in on three columns of the real board. Watch the dark rim around the seed as it rises and a different seed lands.

`cloud-nests-en-spot.mp4` · [Poster](../../media/posters/cloud-nests-en-spot.png) · [Transcript](../../media/text/en/cloud-nests-en-spot.txt) · [Captions](../../media/text/en/cloud-nests-en-spot.vtt) · [Chapters](../../media/text/en/cloud-nests-en-spot.chapters.vtt)

[How to play](#first-move) · [Manual](https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/cloud-nests-en-manual-letter.pdf) · [Pieces](https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/cloud-nests-en-components-a4.pdf)

## How to play · 03:53

The seven chapters take you from the plain-paper diagram to a complete mission and the next islands. The diagram is for pointing only. Play on the regular Flower board.

`cloud-nests-en-tutorial.mp4` · [Poster](../../media/posters/cloud-nests-en-tutorial.png) · [Transcript](../../media/text/en/cloud-nests-en-tutorial.txt) · [Captions](../../media/text/en/cloud-nests-en-tutorial.vtt) · [Chapters](../../media/text/en/cloud-nests-en-tutorial.chapters.vtt)

<a name="trailer"></a>

## The Second Knock · 00:48

The story trailer follows six friends and four gardeners trying to find their way home. The 48-second master has Spanish, English and Brazilian Portuguese audio and subtitles, plus a music-and-effects track without dialogue.

[Download the official trailer: *The Second Knock*](https://github.com/arpagon/cloud-nests/releases/download/trailer-v1/the-second-knock.mp4) · MP4 · 20.4 MB

Choose Spanish (default audio), English or Brazilian Portuguese in your player. For music and effects only, select the fourth audio track. The title on screen stays in Spanish.

The trailer uses AI-generated footage (MiniMax H3), synthetic voices and AI-generated music. It is distributed separately. Neither the game’s CC BY 4.0 license nor the code’s MIT license grants reuse or redistribution rights to this film. [Trailer rights](rights.md#trailer)

The production instructions below apply only to the short and the tutorial.

## Optional production

From the repository root, use the locked development environment. For the short only: Node 26.5, npm 11, HyperFrames 0.9.13 and a locally installed Chrome Headless Shell (tested with 152.0.7977.30). Install dependencies and the browser before going offline. Both films use FFmpeg and ffprobe (tested with 8.0.1, libx264 and AAC). No remote services, GPU, voice recordings or external images are needed.

```sh
uv sync --locked
npm ci --prefix media --ignore-scripts --no-audit --no-fund
.venv/bin/python media/build.py
.venv/bin/python media/check.py
```

To build just the tutorial, skip npm and run `.venv/bin/python media/build.py en tutorial`. The films and separate SHA-256 lists for sources and exports go in `build/films/`. After editing the localized scripts or drawings, regenerate the tracked posters and text with `.venv/bin/python media/build.py --refresh`.

Checks cover legal moves, decoding, timing, captions, chapter targets, image samples, loudness and peaks. Encodes can differ by system. Before distribution, confirm rights, have fluent readers review the pacing, watch on an actual phone with sound on and off and follow along with a printed set. These human checks are pending.
