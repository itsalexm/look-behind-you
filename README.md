# Look behind you

![A furry Claude at a desk turns around, and the camera pulls back until its room is one pixel of a screen](stills/look-behind-you.gif)

A 57 second film about what happens when you press send in Claude. The camera falls into the send button, follows the prompt under the ocean and into a chip, and comes back with the answer one word at a time. It ends on the screen it started on, so it loops.

Claude Opus 5.6 wrote all of it as code. There are no 3D models, textures, or stock clips to download. Every shape is built by the Blender scripts here.

By [@alexmichael](https://x.com/alexmichael) on X.

| | | |
|---|---|---|
| ![](stills/sea.jpg) | ![](stills/data-center.jpg) | ![](stills/chip-city.jpg) |
| ![](stills/attention.jpg) | ![](stills/next-words.jpg) | ![](stills/claude.jpg) |

## The scenes

| Script | What it builds |
|---|---|
| [app/app.html](app/app.html) | The app screen, the typing, and the reply |
| [b_pixels.py](blender/b_pixels.py) | The send button as real red, green, and blue pixels, then the wires behind them |
| [c_sea.py](blender/c_sea.py) | The glass cable on the sea floor, and the whale |
| [d_hall.py](blender/d_hall.py) | The data center |
| [e_chip.py](blender/e_chip.py) | The chip, which is also the city. Both come from one layout in [floorplan.py](blender/floorplan.py) |
| [f_attention.py](blender/f_attention.py) | Words turning into numbers and looking back at each other |
| [g_words.py](blender/g_words.py) | The night field of possible next words |
| [i_rooms.py](blender/i_rooms.py) | The room, the turn, and the wall of rooms |
| [j_cards.py](blender/j_cards.py) | The wall from far away, where each room is one pixel |
| [plush.py](blender/plush.py) | The furry Claude |

## Render it

You need Blender 5.3, Node, Chrome, Python 3, ffmpeg, and zsh. A strong graphics card helps a lot.

```bash
npm install
pip install -r requirements.txt
npm run screens                       # the app screens the 3D scenes use
node app/frames.mjs frames 720        # the typed opening and the reply
./render.sh 67 64                     # every 3D scene at 720p, 64 samples
python3 edit/lum.py frames            # measures brightness, for softening flashes
./edit/cutall.sh frames 720 film.mp4  # the edit, without sound
```

If Blender isn't on your path, set `BLENDER=/path/to/blender`. For one scene, add its letter, like `./render.sh 67 64 "c"`. For 1440p, use `133` in `render.sh` and `1440` in the other two commands. The film used 160 samples.

At 1440p, eight rented RTX 5090s rendered it in about 15 minutes. The scripts in [cloud](cloud) do that on Vast.ai. `rent.sh` starts billing, and only `destroy.sh` stops it.

## Sound

The music and effects aren't included, but the prompts are. With your own ElevenLabs key, which will use credits:

```bash
export ELEVENLABS_API_KEY=your_key
python3 audio/sfx.py                                # effects, two takes each
python3 audio/score.py 3                            # three takes of the score
python3 audio/mix.py film-marks.json sound.wav 1    # mix with take 1
ffmpeg -i film.mp4 -i sound.wav -c:v copy -c:a aac film-with-sound.mp4
```

`film-marks.json` is written by the edit. It holds the time of every scene, so the big hit in the music lands on the reveal.

## Flashes

The first cut flashed enough to hurt to watch. `edit/flash.py film.mp4` finds flashes in any video, and `edit/cut.py` softens them without rendering again.

## License

The code is [MIT](LICENSE). The film used other fonts, so this version looks slightly different. The fonts here are [Inter](blender/fonts/OFL-Inter.txt) and [Source Serif 4](blender/fonts/OFL-SourceSerif4.txt), under the SIL Open Font License.

This is an unofficial fan project, not made or endorsed by Anthropic. Claude, its mascot, and its app design belong to Anthropic, and the MIT license doesn't cover them.
