# Learning from an example

An example is worth studying when it answers a question: *how does the fire light the ground? why does this hit feel heavy?* Write that question down first. It goes into `--why`.

Paths below start at the skill folder.

## 1. Bring it in

| Example | How |
|---|---|
| Video or picture file | `python scripts/learn.py study "<file>" --name "Fire slash" --why "<question>" --tag fire impact` |
| One moment of a long video | the same, with `--from 12 --to 16` |
| Folder with pictures or a sprite sequence | `study "<folder>"` |
| Reel or video that plays only on its page | Open it in the browser pane, paste `scripts/reel_sheet.js`, take sheets with `RS.sheet(from, step, columns, rows)` and numbers with `RS.series()`. Then `learn.py note --name … --source <address> --why … --tag …` |
| Effect pack or archive | Read its list of contents first. Unpack only the item you need, into a new empty folder. Look at previews and project files; run nothing from it. |
| After Effects project without After Effects | Study the preview video. The plugin names in the project are clues for the layers. Replacements are in `references/technique.md`. |

Files dropped into `Library/Inbox` are waiting to be studied; `learn.py check` lists them. The tool keeps boards, numbers and a small copy of clips up to 20 seconds. For a long video, study the few seconds that answer the question.

## 2. Look

`study` makes `overview.jpg` (the whole clip), `moments-*.jpg` (frame by frame around each flash) and `frames.csv`. Open all boards. Then go closer:

```
python scripts/learn.py frames fire-slash --at 2.40 --count 12
python scripts/learn.py frames fire-slash --at 2.40 --count 4 --crop 0.3 0.2 0.4 0.4
```

Follow one hit from the first glow to the last dust, frame by frame. The tool finds short flashes and cuts. Slow build-ups, thin rings and debris are found only by eye.

## 3. Write the note

Fill every field of `note.md`. What makes a note useful later:

- **Times and sizes.** "Ring reaches full size in 4 frames, a third of the frame wide", so that someone can rebuild it.
- **The world, too.** Which wall turned orange, when the lamps faded, how far the dust ran.
- **Seen and assumed kept apart.** A picture shows a soft edge; it does not show which plugin made it.
- **Our way to build it.** Spell Kit piece, mesh, volume, shader function, start values.

*Done when* `learn.py check` reports no open field for this study.

## 4. Take lessons

One lesson is one thing to do in our shots, in one sentence with a number:

```
python scripts/learn.py lesson add "Darken the surroundings to about 0.7 for 5 frames before the release" --from fire-slash --tag buildup light
```

It starts as an **idea**. Try it on a short section of our own film and compare:

```
python scripts/learn.py compare fire-slash "<our clip>" --ref-at 2.4 --mine-at 7.1 --seconds 1
python scripts/learn.py lesson set L012 tested --evidence "<our clip or the comparison>"
```

Show the user the result. Their answer makes it **approved** or **rejected**, with their words in `--said`. An approved lesson that holds for every future shot also goes into `Library/Rules.md`. Rejected lessons stay in the list, so nobody tries them twice.

When an example contradicts a rule, the rule stays. Tell the user about the contradiction and ask.

## 5. Use it as inspiration

Take timing, layering, light behaviour and proportions. Rebuild them with our own characters, world and assets. Footage, logos and textures of others stay out of the film unless the user has the right to use them.
