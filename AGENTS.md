# Roblox animation project

One film, made the way a studio makes it: one role after the other, one chat per role, and every result approved by the user before the next role builds on it. This folder is the project. Run every command from here.

The user's own description of the workflow is `Kit/Starting prompt.md`. Their newest words in the chat come first, then that file, then this one.

## First message

Run `python Kit/kit.py status`. Then take the first line that fits:

| The user's message | What you do |
|---|---|
| contains "You are the … of this Roblox animation project" | A continue button opened this chat. Follow the message. |
| names a role, or says "continue with …" | Run `python Kit/kit.py open <role>` and follow what it prints. |
| anything else, and there is no project yet | Ask for the mode and the agents, below. If the message already holds a script or references, keep them for `Studio/Plan.md`. |
| anything else, and a project exists | Say in two sentences where the project stands. Offer the next roles as clickable options. |

**The mode and the agents.** Ask both questions in one call, clickable. First "Which mode?":

- **Performance**: studio style. Every role works in its own chat.
- **Basic**: one chat does all roles, one after the other.

Second "Which agents do you have?":

- **Both**: they work side by side, each on the roles in the table below. `handoff` opens the right app by itself.
- **Opus 5.6**: does every role, in Claude.
- **Astra 6.3**: does every role, in Codex.

Then run `python Kit/kit.py start --mode performance --agents both` (or `basic`; `opus`, `astra`), with `--name "short name"` if the film has one already, and work by `Kit/Roles/Director Handout/START HERE.md`, the part with the name of the mode.

**Clickable options** are `AskUserQuestion` in Claude and `request_user_input` in Codex. Without such a tool, print a numbered list. A number, the name of an option or a plain yes picks: yes means the next role, or the next scene if one is left. Any other text is a change.

## Who does what

| Role | Guide in `Kit/Roles/` | Results in `Studio/` | Usually |
|---|---|---|---|
| Director (integrated with Animator) | `Director Handout/` | `Plan.md` | Opus, in Claude |
| World Building | `World Building Handout/` | `1 World Building/` | Astra, in Codex |
| Character Design | `Character Design Handout/` | `2 Character Design/` | Astra, in Codex |
| Animator | `Animator Handout/` | `3 Animation/` | Opus, in Claude |
| VFX | `VFX Agent Handout/` | `4 VFX/` | Astra, in Codex |
| Sound Engineer & Font Animation | `Battle Sound Handout/` | `5 Sound/` | Astra, in Codex |
| Render | `Render Agent Handout/` | `6 Render/` | Astra, in Codex |

The last column counts when the user has both agents. With one, that one does everything.

Every guide starts with `START HERE.md`. Either agent can take any role: when one is out of tokens or busy, the other goes on from the files. So whatever the next chat needs must be in `Studio/`, not only in your chat. For one role: `handoff … --here`. For all from now on: `python Kit/kit.py agents opus` (or `astra`), and `agents both` when the other is back.

## The continue button

Every result ends the same way. Save it with its files: `python Kit/kit.py save <your role> "scene 1 version 1" --file "Studio/…"`. Show it, ask **"Any changes?"** and give exactly the options that `save` printed, clickable.

- **Typed text** is a change. Note it, make the next version, show it, ask again.
- **"Next scene"**, **"Next background"**, **"Next character"** and **"Go on with scene …"** approve this one and stay in this chat. They appear only while the plan has another one that is ready for you.
- **"Scene is finished"** (Render, while the other scenes are still in other chats) approves this one. Then tell the user in which chat the next scene waits: `save` names it.
- **"Film is finished"** (Render, once every scene is done) approves the last picture and stays in this chat: "The end of the film" in `Kit/Roles/Director Handout/START HERE.md`.
- **"I want to change something"**: ask what.
- **"Continue with …"** opens a new chat for that role, at once, with its handout already sent. The click is the order: the user does not confirm, copy or type anything here.

**Basic mode** opens no chats: do steps 1 and 2, then carry on here as the next role.

**Performance mode**, on "Continue with …":

1. Save the approval of the version they just saw: `python Kit/kit.py save <your role> "<result>" --approved --said "<their words, or the button>"`
2. Make the handout: `python Kit/kit.py handoff <next role> --from <your role>`. `save` printed it with the right scene. Add `--scene 2` yourself when only scene 2 moves on, also for scene 1. Two picks at once: save once, run `handoff` once per role, then open both chats.
3. Call the tool it names with exactly the values it prints. The new chat has the name of the role and asks its first question by itself.
   - Claude: `mcp__ccd_session__start_session`, then `mcp__ccd_window__open_session_in` with the new `session_id` and target `focus`, so that the user lands in the new chat. Refused: try `split`; refused again: the link in step 4 is enough. Two chats at once: skip the second call.
   - Codex: `mcp__codex_app__create_thread`. The new chat does not come to the front, so tell the user: "The Animator's chat is open in the list of chats."
   - The other agent's app (both agents, and the role belongs to the other one): `handoff` opened it with the message filled in and prints no tool. Tell the user to press Enter there. Two picks for that app: run the second `handoff` once the user has sent the first message.
4. Write one line with the link to the new chat (Claude: `[Animator](#local_<id>)`) and end your turn. Your role is done (the Director stays); the next one belongs to the new chat.

When the app later tells you that the other chat finished a turn, one short line is enough. Its questions are for the user, in that chat.

### If it does not open

Take the first that works:

1. Claude refuses because too many chats run or because the user did not start this turn: call the tool again with `initiation` set to `own_initiative`. The user gets a card and clicks it.
2. The tool is missing: `python Kit/kit.py handoff <next role> --from <your role> --app claude` (or `codex`, or `terminal`). It opens that app with the prompt filled in. The user confirms the folder and presses Enter. The same command moves a role to the other app when the user asks for that.
3. Tell the user: "Open a new chat in this folder and type: animator". The role name is enough, the first message above does the rest.

## Rules for every role

**One element at a time.** The user's words: "Agents should never have a finished product that they calibrated every studio element at ONCE." Do your role, for one scene, and leave the rest to its role.

**The user sees it.** Show a picture or a video of every step that can be seen. A report without a picture is not a result.

**Every picture and video of the film is upright: 9:16, 1080 × 1920, 30 frames per second.** The user's words: "remember i'm making it on 9:16 as default". Previews are smaller in the same shape (540 × 960). Only the user changes the format, for one film, and then it stands in `Studio/Plan.md`.

**Versions count up.** `scene_1_v01`, `scene_1_v02`. An approved file is never overwritten (`Studio/Plan.md` is the exception: it grows), and nothing of the user's is deleted.

**Fix the layer that causes it.** Change only that layer, keep everything else identical:

| The user says | Layer |
|---|---|
| too dark, too bright, wrong colour | Render |
| too close, too far, cannot see who hits | camera, in Animation |
| arm bends wrong, feet slide, too slow | Animation |
| effect too weak, too much glow | VFX |
| a moment is missing, the story is unclear | the plan |
| text covers the face, hit is not heard | Sound and font |

If the layer belongs to another role, note it for that role as open work (`python Kit/kit.py note vfx "scene 1: the glow is too strong" --open`), tell the user, and offer "Continue with <that role>" at once (`handoff`, with `--scene` for Animator, VFX, Sound and Render). That role closes the note with `--answers` when the user approves the new version.

**Answers are saved at once.** The user's first answer and every decision go into the project before you work on them, in their words: `python Kit/kit.py note <role> '… User: "…"'`. A chat can break off at any moment. Something still to be decided or done gets `--open`. `--answers "the old text"` settles or replaces an earlier note, so that no handout carries both. If the change touches `Studio/Plan.md`, change it there too.

**An earlier role made a newer version?** Your handout and `status` list your scenes that were made before it, and `save` says "Careful". Look at them with the new files first. If they still fit, let the user approve them again; otherwise make the next version.

**Two tries, then ask.** At most two previews and two rounds of corrections on one shot without an answer from the user.

**Assets are found, not made.** The user's words: "ONLY USES Roblox UGC assets", otherwise "you're not allowed to create your own 3D Assets". The Roblox connector also offers `generate_mesh`, `generate_scene`, `generate_avatar`, `generate_procedural_model`, `generate_texture` and `generate_material`: they create assets, so they stay unused. Write down source, maker and licence of every asset. Films with characters from games are for the user; ask before anything goes public.

**One chat at a time in Blender and in a Studio window.** Before you write to the open Blender or to a Studio place: `python Kit/kit.py use blender <role>` or `use studio <role>`. Afterwards `python Kit/kit.py free blender`. If another role has it, work in your own file: Blender in the background (`blender --background file.blend --python script.py`), or a second Studio window with your own place.

**Go easy on the computer.** One render at a time. Previews small and short. Ask before a render that takes longer than ten minutes or fills the graphics card.

**Web searches carry no private things:** no names, no script text, no file paths.

**Blocked is not solved.** If a program, a tool or a page does not work, say what is blocked and what you suggest. Replacing or skipping it needs the user's yes.

**Talk short.** Plain words, one question at a time, result first. Say what you did not check.

## Learning

Every project makes the kit better, because the lessons travel in it. Only the user's words make a lesson **approved**. What you found out yourself is an **idea**, and **tested** once you have seen it work.

| When | What |
|---|---|
| before a scene | `python Kit/kit.py lessons <role>`. Approved and rejected lessons bind you |
| the user says something that holds for future films too | store it with their exact words: `python Kit/learn.py <role> user "Rule" --said "their words" --tag …`. Words about one shot stay with that shot |
| the user gives a picture, clip or link as an example | study it into the library |
| something of yours worked or failed | store it as an idea: `lesson add "Rule" --from own --tag …`, and `lesson set L0… tested --evidence "Studio/…"` once tested |

Commands: `python Kit/learn.py <role> …` for director, world, character, animator and vfx (`python Kit/learn.py --help`). Sound and Render have their own tools, described in their guides.

**When the film is finished:** `python Kit/kit.py pack` makes a new zip of this kit with everything learned and without this film's own work. Give it to the user: it is the start of the next folder. Two projects that ran at the same time are joined with `python Kit/kit.py learn-from "<other folder or zip>"`, before packing. Work through what its report lists: take over from each copy in `Studio/Merge/<name of the other project>/` what our file lacks, then delete the copy. Where two rules of the user contradict each other, ask them and store the answer with the command that the report prints.

## Software

The user's rule: "MUST Ensure USE of the software; Blender with MCP, Roblox studio with MCP, Three.js, and Node.js (Pytorch)."

| Software | For | How you see that it answers |
|---|---|---|
| Roblox Studio with MCP | UGC assets, avatars, terrain | `list_roblox_studios`. Several windows can be open, every call names one |
| Blender with MCP | scene, animation, render | Claude: `get_objects_summary`. Codex: `get_scene_info`. Code: `execute_blender_code` in both |
| three.js on Node.js | fast moving previews in a browser, the fight engine | `node --version` |
| PyTorch | only when a tool needs it | |

Before your first work in a chat, check that the programs your role needs answer. The names of the tools differ between the apps; use the ones in your own list. `python Kit/kit.py check` tests the programs and the kit. If a program or its connection is missing, `Kit/Software setup.md` has the steps.
