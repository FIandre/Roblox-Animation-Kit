# Frame analysis

Goal: a numbered list of everything in the reference and a plan of where it stands, so that every later choice can point at a frame.

## 1. Get pictures you can really see

A file (video, picture or folder of pictures):

```
python Kit/learn.py world study "Studio/References/clip.mp4" --name "Harbour town" --why "layout and houses" --tag city
```

This makes `Library/Studies/harbour-town/` with `overview.jpg` (frames with their times) and `note.md`. Look at the overview, then go closer:

```
python Kit/learn.py world frames harbour-town --at 12.4 --count 3 --step 0.5
python Kit/learn.py world frames harbour-town --at 12.4 --crop 0.5 0.2 0.4 0.5
```

`--crop` is x, y, width and height as shares of the picture.

A link: open it in the app's browser, pause at the important moments and look at the frames. If the frames cannot be seen (login, blocked, no browser), say so and ask the user for the file or for screenshots of the views you name. Keep the finding with `python Kit/learn.py world note --name "..." --why "..." --source "https://..." --tag city`.

**Never claim to know what is in a video from its title, thumbnail, description or transcript.**

## 2. Read the layout first

- Walk through the frames in order and note the landmarks: gate, tower, bridge, big tree, river bend.
- Draw a rough plan in words: what lies left, right, behind and above what. Use the landmarks, not the picture edges, because the camera moves.
- Look at ground heights, water level, slopes and the far background. They decide more of the likeness than small props.
- Note where the camera stands in the most important views, how high, and how wide the lens is.

## 3. Give every piece a number

`board.py new` makes the list. One row per design:

| Column | What to write |
|---|---|
| ID | `I01`, `I02` ... never reused |
| Reference picture | the closer frame, path from the list's folder or from the project folder |
| Reference time or link | the clearest moment, for example `12.4 s` |
| Landmark and position | "right of the gate, facing the river, stands on the quay wall" |
| Visible | outline, distinctive parts, proportions, surface, colours |
| Unknown | sides and parts never seen |
| How many | repeated placements of the same design |
| Size and how estimated | "about 14 studs, from the door" |

- Find a second angle for each important piece. One view hides the depth.
- The same design placed ten times is one row with "How many: 10". A house with another roof is a new row.
- Begin with the pieces that make the place recognisable. Do not list every pebble.

## 4. Keep what you see apart from what you think

- **Colour of the material is not colour of the light.** A white wall is orange at sunset. Compare it in light and in shadow, and beside something whose colour is known. Write both: "white plaster, warm evening light".
- **Hidden sides stay "unknown".** Do not fill them in.
- **Sizes** come from a door, a step or a figure at about the same distance from the camera. Something farther away looks smaller. A Roblox avatar is about 5.6 studs tall. Write "estimated" and from what.
- Dust, smoke and glow are effects and can look like rocks or walls. Look at the frames before and after.
- Darkness, blur and colour filters hide detail. Say so instead of guessing.

## 5. Finish the note

Replace every TODO in `note.md`. `python Kit/learn.py world check` lists what is still open.

If the list is long, or the user only wants parts of the place, show a short numbered set of pictures by area and ask which numbers matter most.
