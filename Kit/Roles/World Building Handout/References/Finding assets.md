# Finding assets

Go through the sources in this order. Go on to the next only for the pieces that are still missing.

1. Roblox: Creator Store and UGC
2. **After the user has agreed:** Sketchfab and The Models Resource
3. Deep research
4. One specific question to the user

Never fill a gap with something you modelled or generated. In Studio these tools are therefore off limits here: `generate_mesh`, `generate_procedural_model`, `generate_scene`, `generate_texture`, `generate_material`.

## 1. Roblox

Search with `search_asset` (Studio must be open):

- `scope` `creator_store`, `assetType` `Model` first, then `Mesh` or `MeshPart`, `maxResults` up to 20.
- `priceFilter` `free`. If only a paid asset fits, show the price and ask. The user buys it, not you.
- **Search whole places first** ("medieval town", "harbour map"), then packs, then single pieces. A good pack gives pieces that match each other.
- Try several words for each piece: what it is, style, material, period, name of the game. Three empty searches with one word prove nothing.

**Look at the picture of every candidate.** Titles are often wrong. `thumbnailUrl` gives a JSON answer; the picture is at `data[0].imageUrl`. Save it for the board as `Studio/1 World Building/candidates/I01.png`. If the picture is not clear, insert the asset into a separate test folder far from the set and look with `screen_capture`.

Check before it goes into the set:

| Check | How | Why |
|---|---|---|
| Scripts inside | `search_game_tree`, `script_grep`, `script_read` on the inserted model | strange scripts can run or change things: delete them from your copy, or use only the visual parts |
| Size | `inspect_instance`, compare with a 5.6 stud avatar | store models come in any scale |
| Weight | number of parts; triangle count, if Studio or the store page shows it | thousands of parts slow Studio and the handover |
| Textures | look close and from the side | missing pictures, blur, painted flat fronts |
| Permission | inserting works, the page says it is free to use; ask before using something from another owner's inventory | some assets cannot be used elsewhere |
| Pieces | is it one mesh or separate parts? | what must break or move has to be separate |

If an insert fails, try the next result; the store may restrict an asset.

One merged mesh that must break: `segment_mesh` can split an existing mesh into up to five named parts. Check the result closely.

## 2. Sketchfab and The Models Resource

Ask once, with the pieces named: "Roblox has no good match for the clock tower (I04) and the bridge (I07). May I search Sketchfab and The Models Resource for them?"

These sites are **not** public domain as a whole. Only some files are.

- **Sketchfab:** each model has its own licence, and many cannot be downloaded at all. Read on the model's page: download allowed or not, licence, maker, formats, triangles, textures. Check this before you plan with the model.
- **The Models Resource** (https://models.spriters-resource.com/): models taken out of games. They belong to the game's owner; the person who uploaded them is not the maker. The site restricts commercial use, including videos and games that earn money: https://models.spriters-resource.com/page/tou/. A web search with `site:models.spriters-resource.com` and the game's name plus the piece finds more than browsing.

"Free to download" does not mean "may be published". Download only what the user agreed to; name file, source and size when you ask. If a login is needed, the user logs in.

Bring a file in: open it in Blender, check textures, scale and that nothing else is inside, then import it into Studio with the 3D importer. The user may have to click there. Keep the downloaded original unchanged.

## 3. Deep research

For what is still missing: other names for the piece, the game's own files and fan sites, makers who built the same place, asset packs of the same style. Read the pages, not only the search results. Offer the closest real option and say what differs.

## 4. Ask

For each piece that stays open, show the closest option you have and ask one specific question. Not "What should I do about the bridge?" but "The only stone bridge has 3 arches, the reference has 6. Use it twice in a row, or leave the bridge out?"

Never put in something different without saying so.

## The list and the board

Fill these columns of `background_1_items.csv` for every piece:

- **Candidate, Asset ID or link, Candidate picture**
- **Match:** one telling detail, for example "same stepped roof with a round window"
- **Difference:** one honest difference, or what you could not check
- **Maker, Licence:** as written on the page. If you find none, write "not stated"
- **Public use:** `yes`, `no` or `unknown`
- **Breaks:** `yes` if it must break in a fight
- **Decision:** `use`, `open` or `no`
- **Question:** the one open question for the user

Up to two alternatives per piece go in rows of their own: `I04b`, `I04c`.

`board.py make` writes the board and prints what is missing. Tell the user about every piece in use whose public use is `no` or `unknown`, in plain words: "The clock tower comes from a game. Fine for a private test, not for a public video."

Looks right, may be used, and works in Studio are three different checks. Say which one you have done.
