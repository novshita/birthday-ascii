# Birthday in ASCII

A small, private birthday page drawn as glowing, coloured ASCII art that fills the browser window, in a "Midnight Cinema" style: deep night blue, warm ivory text, champagne, dusty rose and lilac. It plays six scenes in order:

1. **Butterfly curtain**: sweep the cursor, or scroll, to make it swing and part. It opens by itself after about 11 seconds.
2. **The 22**: the age opens under a soft halo, then fireworks and confetti.
3. **Fairy**: Tinker Bell appears out of sparkles, waves her wand and writes "Happy Birthday" in the air. It fades.
4. **Cake** with flickering candles that light the cake. Scroll, swipe or press the down arrow to blow them out, then keep going.
5. **A letter** to yourself, typed out beside a floating envelope, with highlighted phrases and a closing line in big block letters.
6. **A bouquet** that grows in a garden, with an affirmation typed beside it for each flower. A Replay button appears at the end.

Plain HTML, CSS and JavaScript. No install, no build step, no dependencies. It works offline.

## Run it

Open `index.html` in a browser. Or serve the folder:

```bash
python3 -m http.server 8080   # then open http://localhost:8080
```

(If port 8000 is already taken by another app, use a different port.)

## Controls

| Scene | Pointer / touch | Keyboard |
|---|---|---|
| Curtain | Sweep through it (click once for chimes) or scroll | Down arrow, Page Down or Space |
| Cake | Scroll or swipe to blow out the candles, then keep going for the letter | Down arrow, or the corner buttons "Blow out the candles" and "Open your letter" |
| Letter | Scroll or swipe to read faster, then to move on | Down arrow, or the corner button "Walk into the garden" |
| Garden | The Replay button | Tab to Replay, then Enter or Space |

Scenes 2 and 3 play by themselves.

## Make it yours

Everything personal is in `js/config.js`:

- `name`, `age`
- `letter`: the paragraphs, in order
- `highlight`: phrases inside the letter that glow rose once typed
- `finale`: the last line, in big block letters. Only the letters A D E I M N O R S U Y and spaces are available. To use others, add them to `BLOCK` in `js/main.js`
- `affirmations`: one per flower

Edit the text and refresh. The age scene shows a picture, "cheers to 22" (`art/numbers.txt`), so changing `age` in the config only changes the text for screen readers; replace the picture and run `python3 tools/build-sprites.py` to change it.

## Structure

```
birthday-ascii/
├── index.html           page shell: one full-window canvas, text layer, screen-reader regions
├── css/style.css        Midnight Cinema colours, text, buttons
├── js/config.js         your words (edit this)
├── js/art.js            maths helpers, palette (PAL), character set
├── js/main.js           renderer (cells -> characters -> glow), the six scenes, scene manager
├── js/pics.js           cake, envelope and bouquet as coloured cell grids (generated)
├── js/curtain.js        the butterfly curtain as a cell grid (generated)
├── js/sprites.js        fairy, "Happy Birthday", the name and the digits (generated)
├── art/                 source pictures (see below)
├── tools/draw_art.py    draws the cake, envelope and bouquet from shapes
├── tools/build-pics.py  turns those drawings into js/pics.js
├── tools/build-curtain.py  art/curtain.jpg -> js/curtain.js
├── tools/build-sprites.py  art/*.txt -> js/sprites.js
└── docs/spec.md         what the experience is and how it is checked
```

Do not edit the three generated files in `js/` by hand: change the source and rebuild.

## Change a picture

| Picture | Source | Rebuild |
|---|---|---|
| Cake, envelope, bouquet | shapes in `tools/draw_art.py` (colours, sizes, candles, flowers) | `python3 tools/build-pics.py` |
| Butterfly curtain | `art/curtain.jpg` | `python3 tools/build-curtain.py` |
| Fairy, "Happy Birthday", the name, digits | text pictures `art/fairy.txt`, `hbd.txt`, `name.txt`, `numbers.txt` | `python3 tools/build-sprites.py` |

The builders need Python with Pillow and numpy. Each one turns a picture into a grid of coloured cells, because the browser can't read image files straight from a folder.

The page also grades the colours of the cake, envelope, bouquet and curtain towards the palette when it draws them (`paintCell` and `drawCurtain` in `js/main.js`), so a new picture does not need exact colours.

**Legacy files, no longer used by any builder:** `art/cake.jpg`, `art/letter.jpg`, `art/bouquet.jpg`, `art/curtain.txt` and `tools/cutout.py` (it also needs scipy). They are from the earlier photo-based version and are kept for reference.

## Debugging a scene

Add query parameters to the address:

| Parameter | Effect |
|---|---|
| `?scene=N` | Jump to a scene: 0 curtain, 1 the 22, 2 fairy, 3 cake, 4 letter, 5 garden |
| `&t=18` | Start that many seconds into the scene |
| `&blown` | Cake: start with the candles out |
| `&prog=0.4` | Cake: start 40% of the way through blowing them out |
| `&open=2.4` | Curtain: open at that time |
| `&sweep` | Curtain: simulate a pointer sweep |
| `&reduce` | Force reduced motion (same as the OS setting) |
| `&perf` | Log average frame time and quality level to the console |

Example: `index.html?scene=5&t=18`.

## Accessibility and motion

- The canvas is hidden from screen readers. Each scene announces one short description, and the full letter and affirmations are in a hidden text block you can read on demand. The page title changes with the scene.
- Everything can be done from the keyboard (see Controls). Focus is shown with a lilac ring.
- With "Reduce motion" on (or `&reduce`): no flicker, drifting or sparks, scene changes are a plain fade, the letter appears at once, and the curtain and number scenes are much shorter. If you change the setting while the page is open, it reloads. The garden's flowers still take a few seconds to grow.
- Zoom by pinching is turned off, because swiping is used to move through the scenes.
- On a slow device the page lowers its glow, then its frame rate, once.

## Share or host

Drag the folder to Netlify Drop, or push it to GitHub and enable GitHub Pages. Keep the letter private if you host it publicly.
