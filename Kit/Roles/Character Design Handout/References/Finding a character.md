# Finding a character

Paths start at the project folder. Tools: `Kit/Roles/Character Design Handout/Tools/`.

## 1. Describe before you search

Write down what the reference shows, in this order. The first points decide whether a small figure in a wide shot is recognised, so match them first.

| Point | What to note |
|---|---|
| Silhouette | height, broad or narrow, the two or three shapes that stand out in black: tail of hair, cape, hat, weapon |
| Hair | length front and back, parting, fringe, buns or tails, colour at root and tip |
| Clothes in layers | from inside to outside: skin, shirt, vest, jacket, coat, belt, trousers or skirt, shoes. Long parts that hang free separately |
| Accessories | ears, glasses, jewellery, bag, weapon and the hand that holds it |
| Face | eye shape and colour, brows, mouth, marks |
| Colours | three main colours and one accent, as RGB values from the picture, away from shadow and coloured light |
| Not visible | back, shoes, other side. Look for a second picture or tell the user it is a guess |

From a video, take still pictures first:

```
python Kit/learn.py character frames "Studio/References/clip.mp4" --at 4.5
python Kit/learn.py character study "Studio/References/clip.mp4" --name "Short name" --why "what the user likes" --tag clothes
```

## 2. Search

Three ways. Start with the first: a finished avatar that somebody put together with care is often closer than one built from single items.

**A. A whole avatar of a Roblox user**

```
python "Kit/Roles/Character Design Handout/Tools/find_roblox.py" people "name" --out "Studio/2 Character Design/search"
python "Kit/Roles/Character Design Handout/Tools/find_roblox.py" user NAME_OR_ID --out "Studio/2 Character Design/search"
```

- `people` finds accounts by name, not by looks. A short, common word brings mostly ordinary players. Try the full character name, the name without spaces, and the name with the title of the game or series.
- `user` writes the dated look: every worn item with ID, version and maker, the body colours and the body scales. People change their avatars, so this file is your proof of what was there on that day.
- A profile address contains the ID: `roblox.com/users/ID/profile`.

**B. A bundle or single items**

```
python "Kit/Roles/Character Design Handout/Tools/find_roblox.py" items "white hair long side parting" --out "Studio/2 Character Design/search"
python "Kit/Roles/Character Design Handout/Tools/find_roblox.py" item 123456 --out "Studio/2 Character Design/search"
```

- Add `--bundle` to `item` when the ID is a bundle. The address shows it: `/catalog/ID` is an item, `/bundles/ID` a bundle.
- Search one point at a time: hair, then coat, then ears. Use plain words that a shop would use, in English. Try three or four wordings before you say there is nothing.
- `--limit` over 30 asks Roblox more than once. Roblox slows down fast searches; the tool then waits by itself, up to about a minute and a half. Do not start the same search twice.

**C. In Studio**

`AvatarEditorService:SearchCatalogAsync(CatalogSearchParams)` searches the same catalog with filters for item type, bundle type and maker. The Studio tool `search_asset` does not find avatar items; it searches the Creator Store (models, meshes, pictures). Use it for a weapon that does not exist as an avatar item.

`generate_avatar`, `generate_mesh` and `generate_texture` make new things. The general rule forbids them.

## 3. Check that it is there and what it really looks like

1. **The preview.** Look at the picture the tool wrote, not at the name. Item names are full of search words that have nothing to do with the item.
2. **The item itself.** Load it in Studio (`References/Import and rig.md`, step 1) and look from front, side and back. Previews hide the back and the thickness.
3. **Available.** `item` shows `forSale`. An item that is no longer sold can still be worn by an avatar and can still load in Studio. What counts is that it loads there; write down that it is off sale.
4. **Together.** Check the items on one body: hair through the hat, coat through the arms, layers that cut into each other.
5. **Moving.** Long coats, wide sleeves and hair to the knees stay stiff in Blender with this rig (see `References/Import and rig.md`). For a fighter, prefer clothes that follow the arms and legs.

Nothing has to be bought to look at it in Studio. Never buy anything. If something can only be had with Robux, tell the user the price and let them decide.

## 4. Show the candidates

Show two to four real candidates as pictures, numbered. For each: what matches, what does not, user name or maker. Put the reference beside them:

```
python "Kit/Roles/Character Design Handout/Tools/find_roblox.py" sheet --out "Studio/2 Character Design/hero_candidates.png" "Reference=Studio/References/hero.png" "1=first.png" "2=second.png"
```

Then ask one question: which one comes closest? The user chooses; do not choose for them.

If nothing is close, say so. Offer the nearest avatar with single items exchanged. Do not close the gap by drawing, sculpting or generating a part.

## 5. Record makers and rights

Save `Studio/2 Character Design/<name>_sources.json` or a table with:

- user name and user ID of the avatar, date of the snapshot
- per item: ID, version, name, type, maker, page
- weapon or prop: asset ID, maker, page
- every change you made: item left out, colour changed, size changed

Avatars and items of other people stay theirs. That something can be loaded does not mean it may be used in a published film. So:

- Keep user name and maker in the record, also when the user does not ask.
- Ask the user before anything with these characters is published, and name the makers in that question.
- A character from a game or series belongs to its owner too, even if a Roblox user rebuilt it.
- You cannot give legal permission. Say what is known and what is open.
