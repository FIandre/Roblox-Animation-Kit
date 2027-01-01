-- BlitzTest: 14 s test fight for ActionFX, ActionPoses and the 0.5x shots of FightCamera.
-- femme flies and throws, Frieren casts. Start: workspace attribute Play = true, Aspect = 16/9 or 9/16.
-- Walls: workspace attribute Walls = name of the folder with the buildings, the camera then stays out of them.
-- Place it anywhere: workspace attribute Origin = CFrame on the ground, the fight runs along its Z axis (z 120 to -110).
local Run = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local FC = require(RS:WaitForChild("FightCamera"))
local FX = require(RS:WaitForChild("ActionFX"))
local Poses = require(RS:WaitForChild("ActionPoses"))
local assets = RS:WaitForChild("ActionAssets")
local F, M = workspace:WaitForChild("femme"), workspace:WaitForChild("Frieren")
local V = Vector3.new
local ORIGIN = workspace:GetAttribute("Origin") or CFrame.identity
local FLOOR = ORIGIN.Y
local function W(x, y, z) return ORIGIN * V(x, y, z) end -- place in the fight -> place in the world
local function D(x, y, z) return ORIGIN:VectorToWorldSpace(V(x, y, z)) end -- the same for directions

local rocks = {}
for _, p in RS:WaitForChild("FightAssets"):WaitForChild("RockPack"):GetDescendants() do
	if p:IsA("BasePart") then table.insert(rocks, p) end
end
local folder = Instance.new("Folder")
folder.Name = "ActionEffects"
folder.Parent = workspace
local fx = FX.new(assets, rocks, folder)
fx.ground = FX.rays({ F, M, folder }, FLOOR)
for _, m in { F, M } do
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then d.CanCollide = false d.CanQuery = false end
	end
end

-- 1. ways ---------------------------------------------------------------------------
-- { start, end, place at the end, kind, bow of the curve }
local O = Vector3.zero
local WAY = {
	[F] = { { 0, 0, V(-16, 56, 96) }, { 0, 0.3, V(0, 3, 60), "fall" }, { 0.3, 0.7, V(5, 3, 49), "launch" },
		{ 0.95, 1.4, V(-30, 10, 26), "launch", V(0, 3, 0) }, { 1.4, 1.85, V(30, 22, 12), "launch", V(0, -4, 0) }, { 1.85, 2.28, V(-20, 32, -2), "launch", V(0, 4, 0) },
		{ 2.3, 2.48, V(-1, 20, -33), "ram" }, { 2.5, 3, V(6, 26, 8), "launch", V(0, 5, 0) }, { 3, 4.2, V(12, 27, 6), "soft" },
		{ 4.2, 4.5, V(5, 25, -12), "launch" }, { 4.55, 5.4, V(36, 24, 4), "launch", V(4, 0, -12) }, { 5.42, 5.85, V(16, 8, 36), "launch", V(6, -2, 0) },
		{ 5.9, 6.35, V(-30, 17, 28), "launch", V(0, 4, 6) }, { 6.4, 6.85, V(-12, 6, 50), "launch", V(-8, 0, 4) }, { 7.72, 8.06, V(-14, 3, 84), "even", V(0, 7, 0) },
		{ 8.06, 9.1, V(-18, 3, 120), "launch" }, { 9.6, 9.95, V(-46, 16, 72), "launch", V(0, -4, 0) }, { 9.95, 10.3, V(36, 34, 30), "launch", V(0, 0, 8) },
		{ 10.3, 10.68, V(-14, 58, -26), "launch", V(6, 4, 0) }, { 10.7, 10.86, V(-1, 37, -60.5), "ram" }, { 10.92, 11.5, V(-8, 32, -46), "launch", V(0, 4, 0) }, { 11.6, 13, V(-6, 3, -66), "soft" } },
	[M] = { { 0, 0, V(0, 19, -46) }, { 4.68, 5.15, V(2, 24, -84), "launch", V(0, 3, 0) }, { 5.3, 6.3, V(0, 34, -64), "soft" },
		{ 10.9, 11.12, V(5, 3, -92), "fall" }, { 11.12, 11.8, V(8, 3, -110), "launch" } },
}
local CURVE = {
	launch = function(u) return 1 - (1 - u) ^ 2.6 end, -- away at once, then glide
	fall = function(u) return u ^ 1.4 end,
	ram = function(u) return u ^ 1.6 end,
	even = function(u) return u end,
	soft = function(u) return u * u * (3 - 2 * u) end,
}
local function where(m, t)
	local list, i = WAY[m], 1
	while i < #list and t >= list[i + 1][1] do i += 1 end
	local leg = list[i]
	if i == 1 then return ORIGIN * leg[3] end
	local from = list[i - 1][3]
	local u = math.clamp((t - leg[1]) / (leg[2] - leg[1]), 0, 1)
	local k = CURVE[leg[4]](u)
	local p = from:Lerp(leg[3], k) + (leg[5] or O) * 4 * k * (1 - k)
	if p.Y > 4 then p += V(0, math.sin(t * 2.6) * 0.35, 0) end
	return ORIGIN * p, u < 1 and leg[4] or nil
end

-- 2. poses ------------------------------------------------------------------------------
local ACT = {
	[F] = { { 0, "dive" }, { 0.28, "crouch" }, { 0.95, "fly" }, { 2.3, "dive" }, { 2.5, "flung" }, { 2.75, "hover" }, { 3.05, "grab" }, { 4.2, "ram" }, { 4.45, "throw" }, { 4.72, "fly" },
		{ 6.8, "hover" }, { 7.15, "brace" }, { 7.6, "flung" }, { 8.05, "skid" }, { 8.9, "kneel" }, { 9.6, "fly" }, { 10.66, "dive" }, { 10.95, "fly" }, { 11.35, "hover" }, { 12.85, "stand" } },
	[M] = { { 0, "hover" }, { 0.9, "cast" }, { 2.2, "brace" }, { 2.75, "hover" }, { 4.2, "brace" }, { 4.66, "flung" }, { 5.2, "hover" }, { 5.45, "charge" }, { 7.18, "cast" }, { 7.7, "hover" },
		{ 9.7, "cast" }, { 10.66, "brace" }, { 10.88, "flung" }, { 11.14, "down" }, { 12.5, "kneel" }, { 13.4, "stand" } },
}
-- 3. camera ------------------------------------------------------------------------------
local VIEW = { { 0, "follow" }, { 0.9, "fight" }, { 2.95, "follow" }, { 4.15, "fight" }, { 6.75, "follow" }, { 7.78, "catch" }, { 8.1, "far" }, { 8.4, "grow" }, { 9.55, "fight" }, { 11.2, "grow" } }
local END = 14.2
local function pick(list, t)
	local r = list[1]
	for _, e in list do if t >= e[1] then r = e end end
	return r
end

local cam = workspace.CurrentCamera
local T, freeze, playing, rig, prev = 0, 0, false, nil, {}
local look, lift, body = {}, {}, { [F] = Poses.rig(F, 0.55), [M] = Poses.rig(M) }
local trail = fx:trail(F.HumanoidRootPart, 1.35, 0.8)
local keep = {} -- things that live between events
local function pos(m) return m.HumanoidRootPart.Position end
local function tip() return M.Staff.Handle.CFrame * V(-1.35, 1.95, 0) end
local function face(from, to) return CFrame.lookAt(from, to) end

-- 4. events ---------------------------------------------------------------------------------
local function launch(t, size)
	return { t, function()
		local a, b = where(F, t), where(F, t + 0.06)
		fx:disc(a, (b - a).Magnitude > 0.1 and b - a or V(0, 1, 0), size or 24)
		rig:kick(10)
		if a.Y < FLOOR + 5 then fx:puffs(V(a.X, FLOOR + 1, a.Z), 8, 5, 6, 2, 0.8) fx:debris(V(a.X, FLOOR + 1, a.Z), V(0, 1, 0), 8, 34, 1, 0.8) end
	end }
end
local function shoot(t, offset, aimTime, width) -- ring first, 0.22 s later the beam to the place she just left
	return { t, function()
		local from = pos(M) + ORIGIN:VectorToWorldSpace(offset)
		local to = where(F, aimTime)
		local d = (to - from).Unit
		local hit = to + d * 40
		if d.Y < -0.05 then hit = from + d * math.min((from.Y - FLOOR - 0.5) / -d.Y, 170) end
		fx:ring(face(from, to), 9, 0.75)
		task.delay(0.22, function()
			if playing then
				fx:beam(from + d, hit, width or 2, 0.3)
				if hit.Y < FLOOR + 1 then fx:puffs(hit, 7, 6, 6, 4, 0.9) fx:debris(hit, V(0, 1, 0), 8, 40, 1.2, 0.8) end
			end
		end)
	end }
end
local function volley(t, n)
	return { t, function()
		for i = 1, n do
			task.delay((i - 1) * 0.045, function()
				if not playing then return end
				local to = where(F, T + 0.1) + V(math.sin(i * 2.1) * 9, math.cos(i * 1.7) * 6, math.sin(i) * 6)
				fx:drop(tip(), to, 0.22, 0.6, function() fx:burst(to, V(0, 1, 0), 7, 3.4, 0.14) end)
			end)
		end
	end }
end
local EVENTS = {
	{ 0.3, function() fx:crater(where(F, 0.3), 9) rig:hit(1) end },
	launch(0.95), shoot(1.05, V(-13, 6, 3), 1.38), volley(1.2, 5), launch(1.4), shoot(1.5, V(12, 9, 2), 1.82), launch(1.86), shoot(1.92, V(-4, 12, 4), 2.2), volley(1.75, 6),
	{ 2.24, function() keep.shield = fx:shield(W(0, 20, -36.5), D(0, 0, 1), 3, 2.3, 9) end },
	launch(2.3, 20),
	{ 2.48, function() keep.shield:hit(W(-1, 20, -36)) rig:hit(0.8) freeze = 0.07 end },
	{ 3.08, function()
		fx:gather(function() return CFrame.new(pos(F) + F.HumanoidRootPart.CFrame:VectorToWorldSpace(V(9, 6, -3))) * (cam.CFrame - cam.CFrame.Position) end, 5.6)
		keep.rock = fx:grab(F.HumanoidRootPart, V(10, 7, -2), 7)
	end },
	launch(4.2, 26),
	{ 4.45, function()
		keep.rock:throw(function() return W(0, 20, -36) end, 0.2)
	end },
	{ 4.65, function()
		keep.shield:shatter(W(0, 20, -36), D(0, 4, -26))
		fx:debris(W(0, 20, -37), D(0, 0.3, -1), 22, 60, 2.2, 0.9)
		fx:puffs(W(0, 20, -38), 16, 9, 11, 3, 1.3)
		fx:impact(W(0, 20, -37), cam, keep.fov) freeze = 0.29
	end },
	{ 4.67, function() rig:nod(6) rig:hit(0.7) end },
	launch(5.42),
	{ 5.5, function() keep.orb = fx:orb(9) keep.orbAt = 5.5 end },
	{ 5.55, function() fx:ring(face(pos(M) + D(0, 4, -5), pos(F)), 26, 1.75) end },
	shoot(5.62, V(-20, 2, 4), 5.88), launch(5.9), shoot(6.12, V(20, -2, 4), 6.36), launch(6.4), shoot(6.5, V(-15, 14, 2), 6.8),
	{ 7.42, function()
		keep.orb.gone = true keep.orb = nil
		fx:explode(pos(F) + D(1, 2, -5), 11, cam, true) rig:kick(16, 0.4, 0.6)
	end },
	{ 7.78, function() rig:catch(W(-14, 3, 84), pos(M)) end }, -- thrown at the lens
	{ 8.06, function()
		fx:impact(pos(F), cam, keep.fov) fx:crater(pos(F), 10, 3.2) freeze = 0.29
	end },
	{ 8.065, function() fx:skid(F.HumanoidRootPart, true) end },
	{ 8.1, function() rig:snap(pos(F), pos(M), rig.shots.far) end },
	{ 9.05, function() fx:skid(F.HumanoidRootPart, false) end },
	launch(9.6, 28), shoot(9.72, V(14, 4, 3), 9.93), launch(9.95), volley(9.85, 7), shoot(10.06, V(-14, 6, 3), 10.28), launch(10.3),
	{ 10.66, function() keep.shield = fx:shield(W(-1, 37.5, -57.5), D(-0.2, 0.5, 1), 2, 2, 3) end },
	launch(10.7, 22),
	{ 10.86, function()
		keep.shield:shatter(W(-1, 37, -58), D(4, -14, -16))
		fx:impact(W(-0.5, 36.5, -62), cam, keep.fov) freeze = 0.29
	end },
	{ 10.89, function() rig:nod(5) rig:hit(1) end },
	{ 11.12, function() fx:crater(pos(M), 11, 3) fx:skid(M.HumanoidRootPart, true) rig:hit(1) end },
	{ 11.75, function() fx:skid(M.HumanoidRootPart, false) end },
}
table.sort(EVENTS, function(a, b) return a[1] < b[1] end)

-- 5. bodies ------------------------------------------------------------------------------------
local function low(m)
	local y = 99
	for _, n in { "LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg", "LeftUpperLeg", "RightUpperLeg", "LowerTorso", "UpperTorso" } do
		local p = m:FindFirstChild(n)
		local r, h = p.CFrame, p.Size / 2
		y = math.min(y, r.Y - math.abs(r.RightVector.Y) * h.X - math.abs(r.UpVector.Y) * h.Y - math.abs(r.LookVector.Y) * h.Z)
	end
	return y
end
local function place(m, other, dt)
	local p, kind = where(m, T)
	local ahead = where(m, T + 0.02) - where(m, math.max(T - 0.02, 0))
	local name = pick(ACT[m], T)[2]
	local dir = pos(other) - p
	if (name == "fly" or name == "ram" or name == "dive") and ahead.Magnitude > 0.25 then dir = ahead
	elseif name == "skid" or name == "flung" or name == "down" then dir = -(ahead.Magnitude > 0.05 and ahead or -dir) end
	local flat = V(dir.X, 0, dir.Z)
	if flat.Magnitude < 0.05 then flat = look[m] and look[m].LookVector * V(1, 0, 1) or D(0, 0, -1) end
	local climb = (name == "fly" or name == "ram") and math.clamp(math.atan2(dir.Y, flat.Magnitude), -1.1, 1.1) or 0
	local want = CFrame.lookAt(O, flat) * CFrame.Angles(climb, 0, 0)
	look[m] = look[m] and look[m]:Lerp(want, 1 - math.exp(-dt * 22)) or want
	if body[m]:grounded() and p.Y < FLOOR + 4 then
		lift[m] = math.clamp((lift[m] or 0) - (low(m) - fx:floor(p) - 0.02) * math.min(1, dt * 25), -2.6, 1.5)
	else
		lift[m] = (lift[m] or 0) * math.exp(-dt * 12)
	end
	m:PivotTo(look[m] + p + V(0, lift[m], 0))
	return p, ahead / 0.04, kind
end
Run.PreSimulation:Connect(function(dt)
	for _, m in { F, M } do
		body[m]:set(pick(ACT[m], T)[2])
		body[m]:step(freeze > 0 and dt * 0.05 or dt, T)
	end
end)

-- 6. measuring -----------------------------------------------------------------------------------
local hist, order
local function box(m, W, tanV)
	local x0, x1, y0, y1, ok = 9, -9, 9, -9, true
	for _, n in { "Head", "UpperTorso", "LowerTorso", "LeftFoot", "RightFoot", "LeftHand", "RightHand" } do
		local q = cam.CFrame:PointToObjectSpace(m[n].Position)
		if q.Z > -0.5 then ok = false else
			local x, y = q.X / -q.Z / tanV / W, q.Y / -q.Z / tanV
			x0, x1, y0, y1 = math.min(x0, x), math.max(x1, x), math.min(y0, y), math.max(y1, y)
		end
	end
	return ok and x0 > -1 and x1 < 1 and y0 > -1 and y1 < 1
end
local function clear(m) -- nothing of the buildings between camera and body
	if not rig.walls then return true end
	local from = cam.CFrame.Position
	for _, n in { "Head", "UpperTorso", "LowerTorso" } do
		if not workspace:Raycast(from, m[n].Position - from, rig.walls) then return true end
	end
	return false
end
local function log(W, tanV, dt)
	local e = pick(VIEW, T)
	local key = string.format("%5.2f %s", e[1], e[2])
	local r = hist[key]
	if not r then r = { n = 0, hero = 0, foe = 0, heroFree = 0, foeFree = 0, min = 9, max = 0, slow = 0 } hist[key] = r table.insert(order, key) end
	r.n += 1
	if box(F, W, tanV) then r.hero += 1 end
	if box(M, W, tanV) then r.foe += 1 end
	if clear(F) then r.heroFree += 1 end
	if clear(M) then r.foeFree += 1 end
	local size = 5.6 / ((pos(F) - cam.CFrame.Position).Magnitude * 2 * tanV)
	r.min, r.max, r.last, r.slow = math.min(r.min, size), math.max(r.max, size), size, math.max(r.slow, dt)
end

-- 7. run --------------------------------------------------------------------------------------------
local nextEvent, sinceLine = 1, 0
local function aspect() return workspace:GetAttribute("Aspect") or 16 / 9 end
local function reset()
	fx:clear()
	trail(false)
	T, freeze, nextEvent, keep, look, lift, hist, order = 0, 0, 1, {}, {}, {}, {}, {}
	rig = FC.new(where(F, 0), where(M, 0), 5.6, aspect())
	local world = workspace:FindFirstChild(workspace:GetAttribute("Walls") or "")
	if world then
		rig.walls = RaycastParams.new()
		rig.walls.FilterType = Enum.RaycastFilterType.Include
		rig.walls.FilterDescendantsInstances = { world }
	end
	rig:snap(where(F, 0.3) + V(0, 6, 0), where(M, 0), rig.shots.follow)
end
local function step(real)
	local dt = real
	if freeze > 0 then
		freeze -= real
		dt = real * 0.05
	end
	T = math.min(T + dt, END)
	local f, speed, kind = place(F, M, dt)
	local m = place(M, F, dt)
	trail(playing and (speed.Magnitude > 22 or kind ~= nil) and T < 13)
	while playing and nextEvent <= #EVENTS and T >= EVENTS[nextEvent][1] do
		nextEvent += 1
		EVENTS[nextEvent - 1][2]()
	end
	if keep.orb then
		local grow = math.clamp((T - 5.5) / 1.6, 0, 1)
		keep.orb.size = 0.6 + 8.5 * grow ^ 1.5
		local hang = tip() + V(0, keep.orb.size * 0.6 + 0.6, 0)
		if T > 7.2 then
			local u = math.clamp((T - 7.2) / 0.22, 0, 1)
			hang = hang:Lerp(f + D(0, 1, -4), u ^ 1.3)
			keep.orb.size = 9.1 + 3 * u
		end
		keep.orb.pos = hang
	end
	fx:step(real)
	local shot = rig.shots[pick(VIEW, T)[2]] or rig.shots.fight
	local c, fov = rig:step(dt, f, m, shot)
	if T < 0.3 then c, fov = rig:step(0, W(0, 9, 60), m, shot) end
	local wide, tanV = aspect(), math.tan(math.rad(fov / 2))
	cam.CameraType = Enum.CameraType.Scriptable
	local vs = cam.ViewportSize
	keep.fov = fov
	cam.FieldOfView = math.deg(2 * math.atan(tanV * math.max(1, vs.Y / vs.X * wide)))
	cam.CFrame = c
	sinceLine += real
	if playing and speed.Magnitude > 70 and sinceLine > 0.05 and freeze <= 0 then
		sinceLine = 0
		fx:lines(c, speed.Unit, 2)
	end
	if playing then log(wide, tanV, real) end
end
reset()
local done = false
Run:BindToRenderStep("BlitzTest", Enum.RenderPriority.Camera.Value + 5, function(dt)
	if not workspace:GetAttribute("Play") then
		if playing then playing = false reset() end
		step(0)
		return
	end
	if not playing then reset() playing, done = true, false end
	local still = workspace:GetAttribute("Still") -- stop at this time for a picture
	if still and T >= still then return end
	step(math.min(dt, 1 / 20))
	workspace:SetAttribute("T", T)
	if T >= END and not done then
		done = true
		local o = {}
		for _, k in order do
			local r = hist[k]
			table.insert(o, string.format("%-14s n%3d hero size %.3f-%.3f last %.3f | hero whole %d%% free %d%% | foe whole %d%% free %d%% | slowest picture %.0f ms", k, r.n, r.min, r.max, r.last, r.hero / r.n * 100, r.heroFree / r.n * 100, r.foe / r.n * 100, r.foeFree / r.n * 100, r.slow * 1000))
		end
		workspace:SetAttribute("Report", table.concat(o, "\n"))
	end
end)
