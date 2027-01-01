# Software setup

Once per computer. Agent: run `python Kit/kit.py check`, look into your own tool list for the Blender and the Roblox Studio tools, and do only what is missing. Ask the user before you install something or change the settings of an app; clicks inside Studio and Blender are theirs.

After connecting a program, the app (Claude or Codex) has to be restarted, or the chat opened again, before the new tools appear. The user then opens a new chat in this folder and types the role.

## Roblox Studio with MCP

Built into Studio. Guide: https://create.roblox.com/docs/studio/mcp

1. The user opens Studio, then the Assistant, its "…" menu, "Manage MCP Servers", and turns on Studio as an MCP server.
2. In the MCP settings of the Assistant, "Quick connect" lists the apps on this computer, Claude Code and Codex included. Click the one you use. An app that is missing there: install it, restart Studio.
3. Restart the app.

Test: `list_roblox_studios` names the open Studio window. An empty list means that the connection works and no Studio is open.

Before the first work in Studio, the connector itself asks for `list_roblox_skills` and `get_best_practices`. Do that.

## Blender with MCP

One of the two is enough. Only one at a time: both wait on the same Blender.

**A. From the makers of Blender**, Blender 5.1 or newer. https://www.blender.org/lab/mcp-server/ and the steps at https://projects.blender.org/lab/blender_mcp/wiki/Setup

1. Drag the add-on from that page into Blender twice: the first time adds the source, the second time installs the add-on.
2. Install the server the way the page says for your app.
3. Restart the app.

**B. "MCP for Blender"**, also for older versions. https://github.com/ahujasid/mcp-for-blender

1. It needs `uv`. Windows: `winget install --id=astral-sh.uv -e`. Mac: `brew install uv`.
2. Claude: `claude mcp add blender uvx mcp-for-blender`. Codex: `codex mcp add blender -- uvx mcp-for-blender`.
3. `uvx mcp-for-blender install-addon`, then in Blender: Edit, Preferences, Add-ons, turn on "Interface: MCP for Blender".
4. In the 3D view press N, open the tab "MCP for Blender" and connect.
5. If Windows blocks it (error 4551): `py -m pip install mcp-for-blender`, then use `py -m blender_mcp` as the command.

Test: Claude `get_objects_summary`, or `get_scene_info` with B, names the objects of the open scene.

Both run code that the agent writes, inside Blender, without a guard. Save the file before every larger step.

## Node.js and three.js

Node.js from https://nodejs.org, version 20 or newer. three.js already lies in the fight engine of the Animator. For anything new: `npm install three` in your own work folder.

## Python

Version 3.10 or newer. `python -m pip install numpy scipy pillow imageio-ffmpeg`. The last one brings ffmpeg along, so ffmpeg itself does not need to be installed.

PyTorch only if a tool needs it: https://pytorch.org shows the right command for the graphics card. It is several gigabytes, so ask first.
