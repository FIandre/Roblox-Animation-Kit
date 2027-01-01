# Roblox Animation Kit

One zip for every new Roblox film. It gives a new agent the same understanding every time: who does what, in which order, how you like it, and everything learned in earlier films.

## Start a film

1. Unzip it into a new, empty folder. `CLAUDE.md`, `AGENTS.md` and `Kit` must lie directly in that folder.
2. Open that folder in Claude Code or Codex. For two agents, use the same folder in both apps. Keep one copy of the film.
3. Type `start`.
4. Click **Performance** (every role has its own chat) or **Basic** (everything in one chat).
5. Click which agents you have: **Opus 5.6**, **Astra 6.3** or **Both**.

With both, they work side by side: Opus directs and animates in Claude, Astra does world, characters, effects, sound and render in Codex. With one, it does every role.

In Performance mode, selecting World Building and Character Design together starts them from one handoff. Both use the same plan, progress file and approvals.

## The buttons

After every result the agent asks "Any changes?".

| You | What happens |
|---|---|
| type what should change | it makes the next version and asks again |
| click **Next scene** | the same chat goes on with the next scene |
| click **Continue with Animator** (or any other role) | the kit sends the assignment to the right app. A waiting chat can receive it directly. If a draft opens, check the project folder and press Enter. Claude may also ask you to confirm the folder |
| click **Film is finished** | the agent joins the scenes, asks what you would do differently next time, and packs the kit for the next film |

In Basic everything stays in the one chat.

The app may ask whether it may run `python Kit/kit.py` and `python Kit/learn.py`, or open a chat. If you allow these for good, the buttons work without a stop.

**Checking the connection.** Ask either agent for status. It shows the project folder and which assignments are waiting or received. If the app picks another folder, open the original one and ask the agent to reconnect the pending role. The same handoff can be retried without copying work or starting a second film.

**Claude or Codex is out of tokens?** Say "only Opus from now on" (or Astra), and "both again" later. Open this folder in the other app and type the role. Or say "go on in Codex": the app opens with the message filled in, and you press Enter.

## Make it smarter

- Drop pictures, clips or links into a chat and say what you like about them. Or put files into the inbox of the role: `Library/Inbox` in its folder under `Kit/Roles` (Render: `inbox`, Sound: `battle-sound-design/inbox`), and tell that chat "look in the inbox".
- Say what you like and what you don't. Your words are stored as rules, and every later film starts with them.
- At the end say **"pack the kit"**. You get a new zip with everything learned. The film and `Studio/` stay out; only the example pictures and short clips that a lesson refers to go along. Use that zip for the next folder.
- Two films at the same time? Say "learn from" and name the other folder or its zip. Then pack.

## Good to know

- First time on a computer: say "check the software". `Kit/Software setup.md` has the steps for Blender, Roblox Studio, Node.js and Python.
- The folder already has a `CLAUDE.md` or `AGENTS.md`? Keep it and add the text of this kit's `AGENTS.md` below it.
- Your film lives in `Studio/`. `Studio/Progress.md` shows what is done and approved.
- Films with characters from games are for yourself. Think about the rights before you publish one.
