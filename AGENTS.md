# One folder per film

Keep the production process consistent. The people making the shot choose how to tell it. Follow the owner’s latest direction, locked material and decisions in `Studio/Plan.md` and `Studio/Progress.md`. `Kit/Starting prompt.md` preserves the original brief. Earlier films, example questions and style recipes are optional starting points. A choice for one scene stays local unless the owner wants it carried forward.

## Start or resume

- Use the exact folder the owner or handoff assigned. Resolve a resumed session’s folder before working. Set that directory for commands, edits, exports and previews in both apps. Never work in a similarly named folder, a parent workspace, a new worktree or another copy of an existing film.
- For a handoff run its exact `python Kit/kit.py open … --handoff …` there first. On failure, recover the original assignment in that folder. Otherwise check `python Kit/kit.py status` and the two live files above. Use current decisions and approvals even when the archived handout is older. Recheck before saving or transferring work.
- If a role was requested without a ticket, run `python Kit/kit.py open <role>` there. Use `--scene 2` when needed. Continue from the latest usable version. Ask only for a missing decision that actually prevents progress. Treat a problem with a tool as something to investigate. Say what remains blocked and ask before changing the requested result.
- **New film only** — collect missing choices together. Performance uses separate chats. Basic keeps the same sequence in one chat. Agents can be both, Opus in Claude or Astra in Codex. Example setup is `python Kit/kit.py start --mode performance --agents both --name "Film"`. Retain the script, references and decisions already supplied. Start with Director.

## Who does what

Open the role’s `START HERE.md` under `Kit/Roles/`. Work in the assigned part of `Studio/`. **In the two-app workflow, Claude / Opus directs and animates. It owns the script breakdown, keyframes, choreography, performance, camera and timing. ChatGPT / Astra owns World Building, Character Design, 3D VFX, Sound Design and Font Animation, and Render.** This includes lighting, materials, atmosphere and final image quality.

Stay in the assigned role during testing, training, reference analysis and persistent work. A reference, a request for higher quality or permission to keep working does not transfer another department’s job. In particular, ChatGPT uses Claude’s supplied poses, camera and timeline. If an input is missing, continue independent work in your department and leave one specific note in this film for Claude. Never invent a replacement performance to test a look. A role switch requires an explicit owner request. In the owner’s single-agent mode, follow the roles they assigned.


| Role | App | Guide folder | Results under Studio |
|---|---|---|---|
| director | Claude | Director Handout | Plan.md |
| world | Codex | World Building Handout | 1 World Building |
| character | Codex | Character Design Handout | 2 Character Design |
| animator | Claude | Animator Handout | 3 Animation |
| vfx | Codex | VFX Agent Handout | 4 VFX |
| sound | Codex | Battle Sound Handout | 5 Sound |
| render | Codex | Render Agent Handout | 6 Render |

World and Character can work simultaneously. Keep versions, inputs and open questions in this same film. Work one layer at a time. Claude owns the separate A, B and prop tracks, camera pass and animation pass. Share a clean silent viewport for the scene before effects, audio or final light. Skills and spells use **3D effects**. Reuse one cue sheet across roles. See [Craft](Kit/Craft.md) for useful checks and the [frame studies](Kit/Studies/Frame%20analysis.html) for ideas within the owner’s selected scope.

## The continue button

1. Record decisions as they arrive. For example, `python Kit/kit.py note animator "The owner chose the earlier entrance"`. Keep their wording when relevant. Pass open work with `--open` and resolve it with `--answers "earlier text"`. Update the plan for story or timing changes. Preserve approved files and number new versions.
2. Test and correct your layer. Show the actual picture, clip or other result. For example, `python Kit/kit.py save animator "scene 1 version 2" --file "Studio/3 Animation/scene_1_v02.mp4"`. Repeat `--file` for sources and the cue sheet. If a newer input is flagged, check it against the result. Offer the printed choices with the review. Reuse an answer already given.
3. Only the owner approves. Record the exact result with `save … --approved --said "their words"` when they approve or choose to continue. A question alone changes nothing. Revise the affected layer for requested changes. Keep internal experiments internal, with no extra approval gates.
4. **Next** stays in the current chat. **Continue** uses the handoff printed by `save`, including its scene when specified. In Basic, follow the next role here. In Performance, use the receiving chat. For two design roles use one command, `python Kit/kit.py handoff world --also character --from director`. Follow the companion request once after verified pickup. **Scene is finished** leaves the other scenes with their current chats. **Film is finished** leads to the Director’s closing steps.

## Stay connected

- A receiving chat expecting a transfer can run `python Kit/kit.py wait animator --seconds 90` in this folder, with the relevant role and optionally `--scene 2`. It takes one assignment and exits. A receipt means the receiving chat verified the folder. A draft is still pending. Never report a draft as started or open another copy to retry it.
- For a requested native chat use the printed values. Claude uses `mcp__ccd_session__start_session` with the exact `cwd` and `use_worktree=false`. In Codex match the full local path in `mcp__codex_app__list_projects`, then use that ID and a local environment with `mcp__codex_app__create_thread`. Verify the returned working folder.
- If the app picked another folder, use `status` in the correct one. Retry the printed pickup or `python Kit/kit.py reconnect 2 --app codex` using the actual number and destination. Add `--take-over` only for an intentional transfer of received work. The owner may still have to accept an app prompt or press Enter. Use `agents opus`, `agents astra` or `agents both` for later assignments as directed.

## One chat at a time in each live window

Reserve the shared app before editing there with `python Kit/kit.py use blender animator` or `use studio world` for your role. Release it with `python Kit/kit.py free blender` or `free studio` afterward. When busy, use your own offline copy or a separate place. Keep previews short. One render at a time. Ask before a heavy GPU job or a render longer than ten minutes.

## Production and learning

- Default to 9:16 at 1080 × 1920 and 30 fps, with 540 × 960 previews, unless the brief specifies otherwise. Protect locked narration, subtitles, music, footage, framing and timing. Correct only the layer that caused the problem.
- Use the owner’s UGC sourcing rules for characters, props and sets. Preserve sources, makers, permissions and scale. Use approved alternatives only. Build skill effects as spatial geometry on the approved scene. Keep private details out of searches and film files out of shared kits.
- Check the tools your role needs. Use Blender MCP, Roblox Studio MCP with the intended window, Three.js and Node, and PyTorch where applicable. See `Kit/Software setup.md` or `python Kit/kit.py check`.
- Use `python Kit/kit.py lessons <role>` for earlier decisions and `python Kit/kit.py study <role> --find "subject" --frames` for observations. Save only owner-endorsed general preferences as approved lessons. Keep evidence, failed experiments and tested ideas distinct. Use `Kit/learn.py` or the Sound and Render guides for their libraries.
- At the end, `python Kit/kit.py pack` carries the reusable kit forward. Check the archive for private material. For simultaneous projects use `learn-from` and review conflicts before packing. Keep public sharing separate from local work.
