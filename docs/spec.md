# Spec: Birthday in ASCII

## Purpose
A short, personal, self-addressed birthday experience (about 3 minutes) that feels warm, celebratory and quietly cinematic. The ASCII artwork is always the centrepiece.

## Audience
One person: the owner of the birthday. Used once a year on desktop or phone.

## Flow
| # | Scene | What happens | Advances |
|---|-------|--------------|----------|
| 0 | Butterfly curtain | A curtain of beads and butterflies drops in. Sweeping the pointer ripples it and plays chimes | Opens and moves on when swept or scrolled enough, or by itself after about 11 s |
| 1 | The age | A beat of dark, then `CONFIG.age` opens under a soft halo, then fireworks and confetti | Automatic, about 10 s |
| 2 | Fairy | Tinker Bell appears from sparkles, waves a wand, writes "Happy Birthday"; it dissolves and flowers grow in from the sides | Automatic, about 22 s |
| 3 | Cake | Candles flicker and light the cake. "Make a wish." Candles go out one by one | Scroll, swipe or Down arrow to blow them out and on to the letter; or the buttons "Blow out the candles" and "Open your letter" |
| 4 | Letter | An envelope settles, the letter unfolds and types `CONFIG.letter` with `CONFIG.highlight` phrases glowing, then `CONFIG.finale` in block letters | Scroll or Down arrow; or the button "Walk into the garden" |
| 5 | Garden | A bouquet grows in a garden; each `CONFIG.affirmations` entry is typed in turn | Button: "Replay" (returns to scene 0) |

Scene changes dissolve cell by cell (a plain fade with reduced motion).

## Requirements
- Works offline, from a folder or a server, with no dependencies, framework or build step
- All personal text lives in `js/config.js`; generated art in `js/pics.js`, `js/curtain.js`, `js/sprites.js` (rebuilt by `tools/`, never edited by hand)
- One canvas renderer, one scene manager and one animation loop; every effect is a function of scene time, so replay and the debug parameters stay exact
- Responsive from 320 px up: art scales with the window, text wraps, nothing overflows horizontally
- Performance: about 6 ms of work per frame on a desktop; on slow devices the page steps down once (less glow, then 24 fps)
- Replay resets everything: no duplicate listeners, timers or loops

## Accessibility
- The canvas is `aria-hidden`. Each scene sets one short live announcement; the full letter and affirmations are in a hidden static block (`#sr-full`), and the document title names the scene
- Every interaction has a keyboard route (Down arrow, Page Down, Space, or a real button). Space on a focused button presses it. Visible focus ring
- `prefers-reduced-motion` (and `?reduce`): no flicker, drift or sparks; fades instead of dissolves; the letter appears at once; shorter curtain and number scenes. Changing the setting while open reloads the page
- Pinch zoom is disabled because swiping moves between scenes (a known trade-off)
- `<noscript>` explains why the page is blank

## Design tokens: Midnight Cinema
| Token | Value | Use |
|-------|-------|-----|
| Night | #070813 | Background |
| Ivory | #f3ead3 | Text, stars |
| Champagne | #d9c08a | Title, gold highlights, sparks |
| Dusty rose | #c98a9c | Accents, letter highlights, halo |
| Lilac | #a99bd1 | Stars, trails, focus ring |

The same values are `--night` etc. in `css/style.css` and `ART.PAL` in `js/art.js`. Picture colours are pulled towards this palette when drawn. Type: system monospace stack. Text sits on the canvas with one dark halo, not a coloured glow. Avoid neon, hacker-terminal styling, clutter and replacing the ASCII with ordinary images.

## Debugging
`?scene=N&t=SECONDS`, plus `&blown`, `&prog=`, `&open=`, `&sweep`, `&reduce`, `&perf` (see README).

## Acceptance checks
1. The six scenes play in order, and the titles change: curtain, 22, fairy, cake, letter, garden
2. The curtain opens by sweep, scroll, Down arrow, or on its own
3. The age is the largest element in scene 1 and never wider than the screen
4. Candle flames flicker, light the cake, and go out with a puff; the button route blows them all out
5. The letter types fully; highlighted phrases and the finale appear; the "Walk into the garden" button appears when typing ends
6. Every affirmation in config appears in the garden
7. Replay restarts at scene 0 with the same behaviour, one animation loop and no extra listeners
8. No network requests; works with the network off
9. Works with reduced motion and at 320 px width, with no console errors
10. Keyboard only: every scene can be completed

## Out of scope
Accounts, saving, multi-user, backend. Sound is limited to the curtain chimes, which start only after the first click or key press.
