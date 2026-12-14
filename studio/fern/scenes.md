# Scene library

Every shot in `shotlist.json` has `scene`, `dur` (seconds) and `vo` (its line of the script).
Options any shot can use:

- `tags`: `[{ "text": "NAME", "at": [x, y, z], "t": 0.5, "dx": 0, "dy": 0 }]` a paper label pinned to a 3D point, appearing at second `t`
- `counter`: `{ "from": 0, "to": 160, "label": "SAFE DEPOSIT BOXES", "prefix": "", "suffix": "" }`
- `fadeIn`, `fadeOut`: seconds of fade from or to black
- `redWords`: `["DNA"]` caption words shown in red
- `words`: exact caption timing `[["word", 0.4], ...]` (normally `fit_vo.mjs` handles timing)

| Scene | What you see | Options |
|---|---|---|
| `city` | a night street of old gabled buildings, wet road, street lamps, a man in a hat walking away | `stamp: ["LINE 1", "LINE 2"]` (second line is red) |
| `vault` | an underground concrete corridor with ceiling lights and a round steel vault door at the end | `man` (false hides the walker), `hat`, `guards` (two uniformed guards), `door` (false hides it), `manZ`, `cam0`, `cam1` (camera start and end `[x,y,z]`) |
| `boxes` | a wall of 160 steel safe deposit boxes | `open` (how many swing open), `counter: "open"` or `"total"`, `cam0`, `cam1` |
| `pen` | a macro shot of a pen in a suit pocket with a blinking red camera light, pulling back to the faceless man, with a REC viewfinder | none |
| `suspects` | black silhouettes with a red glow on a black stage, appearing one by one | `positions` (list of `[x,0,z]`), `revealStart`, `revealGap`; name them with `tags` |
| `diamonds` | diamonds raining onto black velvet next to gold bars, sparkling | `counter: true` (counts to $100,000,000, edit in fern.js for other amounts), `variant: "single"` (one diamond turning in the dark, fading out) |
| `map` | a dark street map, a red route drawn from city A to city B, a pulsing circle and a trash bag at the drop point | `tag`; edit the city names and route points at the top of the scene in fern.js |
| `board` | a black evidence board with pinned photo cards and red string; the camera travels from card to card | `cards: [["sandwich", [x,y,0.02], rot], ...]` (kinds: sandwich, dna, bag, vault, tape), `path: [[x,y], ...]` |
| `cell` | a grey cell, the man seated on a bench, seen through bars, one light from above | `stamp` |

New scene: copy a scene function in `engine/fern.js`, give it a new name in `SCENES`, keep the same `{ sc, cam, update(lt, p), overlay(lt, p) }` shape. `lt` is seconds into the shot, `p` is 0 to 1.
