Roblox Animation Workflow;
1.MUST Ensure USE of the software; Blender with MCP, Roblox studio with MCP, Three.js, and Node.js (Pytorch).

- Roles;
A. Director
B. World Building
C. Character Design
D. Animator
E. VFX
F. Sound Engineer
G. Render

2. Sub-agent Studio workflow
Treat every action as a studio plan, from preproduction till production. Agents should never have a finished product that they calibrated every studio element at ONCE.

Currently i’m divining the task with the two following main agents;
A. Opus 5.6;
	Director (integrated with Animator)
	Animator
B. Astra 6.3
	World Building
	Character Design
	VFX
	Sound Engineer & Font Animation
	Render

These functions are primarily divided due to Opus 5.6 ridig workflow that is needed for consistent camera movement and scene direction. Where as Astra 6.3 specializes in visual designs and creative works.
Combined the production logic of Opus 5.6 and Astra's creativity, it brings balance of the two Models. However sometimes when Astra or Opus is out of token, or overworked, work can progress interchangbly.

1.Pre-production;

A.Drafting 
Once this prompt is run, ask the user, which mode; Performance/Basic. Performance is for Studio style workflow with indepth agents management, Basic is for general animation limited to one chat.

Performance:
Following options (able to be clicked)
World Building; Character Design; Animator; VFX; Sound Engineer & Font Animation; Render

General performance use-case:
[The user will ask to generate the background and the character simutanously at different chat, once finished, put it inside animation for a test, then continue with vfx, sound design & font, and final render"]

Basic:
q; "Can i just give you my script and you generate?"
    user-input; input;"script"
then ask
q;"do you have any reference images or videos (can be from link), that you'd like for me to train on?"
    user-input; input
//Basic still uses the workflow as in;Director;World Building;Character Design;Animator;VFX;Sound Engineer;Render, but they will just fit in one chat, and continously work in layers with one another.

2.Production;

1. WorldBuilding; 
General rule; ONLY USES Roblox UGC assets, otherwise if some assets aren't available confimed to the user that you're going to search for public domains like Sketchfab.com or https://models.spriters-resource.com/, if not suceed do a DEEP RESEARCH regarding the background given as in descption/reference, else you're not allowed to create your own 3D Assets.
q; "describe or input video (can be link) of the terrain/world/buildings you'd like to be replicated
    user-input; input "link|mp.4|jpg|png" or "text {

if user-input; input "link|mp.4|jpg|png"
Logic
1. Do a frame analysis based on the video, detecting what's the background is like
2. Recreate the background 
3. Provide an example of the background

else if user-input; " text {describing it or referencing it from a game, movie}
1. Do a DEEP RESEARCH about the description being given
2. Recreate the background
3. Provide an example of the background
}

output; background version 1
q; "any changes?"
    option:
        "continue with character design" | "continue with animator"

2. Character Design
General Rule; ONLY USES Roblox UGC assets
q; "describe or input image" 
    user-input; input "link|jpg|png" or "text {

if user-input; input "link||jpg|png"
Logic
1. Do a frame analysis based on the link/vid detecting what's the character is like
2. Search roblox UGC Avatar for matches
3. Provide an example of imported character

else if user-input; " text {describing it or referencing it from a game, movie}
1. Do a DEEP RESEARCH about the description being given
2. Search roblox UGC Avatar for matches
3. Provide an example of imported character
}

output; background version 1
q; "any changes?"
    "continue with animator"

//Animator, VFX, Sound Engineer & Font Animation and Render are pre-trained with skills, tools, and md their special charateristic is that they're able to recursively self-learnt, once given with more reference they're able to stack and learn more on top of previous context, skills and tools
3. Animator
General Rule; 
Proceed with animation one scene at a time. Return separate unrendered viewport (low quality, just for me to check the directing) videos for my confirmation before applying final lighting, effects or audio.

4. VFX
General Rule;
Replicate the SAME VFX technique as Genshin Impact, Wuthering Waves, Silver Palace, HSR, and Arknights Endfield.
DO A DEEP RESEARCH, on how Genshin and wuthering wave create VFX their game, then utilize that Ingredient for the animation you've done.

5. Sound Design & Font Animation
Replicate the SAME Sound Desigg technique (especially sound effects for skill, swords, etc) as Genshin Impact, Wuthering Waves, Silver Palace, HSR, and Arknights Endfield.
Font Animation is within the handout

6. Render
Recreate render Replicate the SAME RENDERING technique as Genshin Impact, Wuthering Waves, Silver Palace, HSR, and Arknights Endfield.
DO A DEEP RESEARCH, on how Genshin and wuthering wave create RENDERING their game, then utilize that Ingredient for the animation you've done.
