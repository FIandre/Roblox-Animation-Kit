-- FightTest: LocalScript, 16 s fight with the approved animations and walls that break (test for FightCamera.luau).
-- Needs ReplicatedStorage: FightCamera, FightPoses (module returning the text at the end of this file),
-- FightAssets with BreakableWall (asset 46678958) and RockPack (asset 117310420635531);
-- workspace: CamTest_Naoya and CamTest_Maki (R15, root anchored). Start: workspace attribute Play = true, Aspect = 16/9 or 9/16.
local Run = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local FC = require(RS:WaitForChild("FightCamera"))
local RAW = require(RS:WaitForChild("FightPoses"))
local assets = RS:WaitForChild("FightAssets")
local N, M = workspace:WaitForChild("CamTest_Naoya"), workspace:WaitForChild("CamTest_Maki")
local V = Vector3.new
local sword = M:FindFirstChild("Accessory (Maki Sword)") if sword then sword:Destroy() end

-- 1. the saved fight animations -------------------------------------------------
local JOINTS = ("LowerTorso,UpperTorso,Head,LeftUpperArm,LeftLowerArm,RightUpperArm,RightLowerArm,LeftUpperLeg,LeftLowerLeg,LeftFoot,RightUpperLeg,RightLowerLeg,RightFoot"):split(",")
local CLIPS = {}
do
	local clip, prev, root
	for line in RAW:gmatch("[^\n]+") do
		if line:sub(1, 1) == "@" then
			clip, prev, root = {}, nil, nil
			CLIPS[line:sub(2)] = clip
		else
			local f = line:split(";")
			local key = { f = tonumber(f[1]) }
			if #f == 1 then
				key.pose = clip[#clip].pose
			else
				local c = f[3]:split("|")
				if f[2] ~= "=" then local r = f[2]:split(",") root = CFrame.new(tonumber(r[1]), tonumber(r[2]), tonumber(r[3])) end
				local pose = {}
				for i, j in JOINTS do
					local q = c[i]
					if q == nil or q == "=" then
						pose[j] = prev[j .. "q"]
					elseif q == "" then
						pose[j] = CFrame.identity
					else
						local v = q:split(",")
						local x, y, z = v[1] / 100, v[2] / 100, v[3] / 100
						pose[j] = CFrame.new(0, 0, 0, x, y, z, math.sqrt(math.max(0, 1 - x * x - y * y - z * z)))
					end
				end
				local keep = {}
				for _, j in JOINTS do keep[j .. "q"] = pose[j] end
				prev = keep
				pose.LowerTorso = root * pose.LowerTorso
				key.pose = pose
			end
			table.insert(clip, key)
		end
	end
end
local function sample(clip, f)
	local k = CLIPS[clip]
	local i = 1
	while i < #k and k[i + 1].f <= f do i += 1 end
	local a, b = k[i], k[math.min(i + 1, #k)]
	if a == b or a.pose == b.pose then return a.pose end
	local u, o = math.clamp((f - a.f) / (b.f - a.f), 0, 1), {}
	for j, cf in a.pose do o[j] = cf:Lerp(b.pose[j], u) end
	return o
end

-- 2. the fight: positions, clips and camera shots by phase ------------------------
-- { time, position } reached at this time
local PATH = {
	[N] = { { 0, V(-34, 3, 0) }, { 1.6, V(-2, 3, -31) }, { 1.9, V(0, 3, -33.5) }, { 3.9, V(0, 3, -35.5) }, { 4.3, V(0, 3, -28) }, { 6.3, V(0, 3, -28) },
		{ 6.45, V(0, 4, -40) }, { 7.6, V(0, 3, -41) }, { 12.35, V(0, 3, -41) }, { 12.75, V(0, 6, -16) }, { 13.2, V(0, 5, 4) }, { 13.7, V(0, 2.8, 12) }, { 14.3, V(0, 3, 14) }, { 16, V(0, 3, 14) } },
	[M] = { { 0, V(0, 2.3, -37) }, { 1.9, V(0, 3, -37) }, { 3.9, V(0, 3, -39) }, { 4.3, V(0, 3, -43.5) }, { 6.45, V(0, 3, -43.5) }, { 6.75, V(0, 5.5, -58) },
		{ 7.4, V(0, 6, -87) }, { 8.5, V(0, 6, -87.2) }, { 8.8, V(0, 2.4, -83) }, { 9.4, V(0, 2.4, -73) }, { 10.7, V(0, 2.4, -73) }, { 11.2, V(0, 2.8, -50) }, { 12.2, V(0, 2.9, -46.5) }, { 12.35, V(0, 2.9, -44) }, { 16, V(0, 2.9, -42) } },
}
local STRAIGHT = { [6.45] = true, [6.75] = true, [7.4] = true, [12.75] = true, [13.2] = true, [12.35] = true }
-- { start, clip, first frame, last frame, frames per second, loop }
local ANIM = {
	[N] = { { 0, "34N", 0, 8, 24, true }, { 1.75, "04N", 0, 27, 24, true }, { 3.95, "06N", 0, 3, 3 / 2.2 }, { 6.3, "06N", 3, 42, 18 }, { 8.2, "04N", 0, 0, 24 }, { 12.35, "18N", 0, 8, 6 }, { 13.7, "06N", 0, 0, 24 } },
	[M] = { { 0, "37M", 0, 0, 24 }, { 1.7, "04M", 0, 27, 24, true }, { 3.95, "37M", 0, 0, 24 }, { 6.45, "19M", 0, 19, 20 }, { 7.4, "20M", 0, 27, 24 }, { 8.6, "31M", 0, 13, 13 / 2 },
		{ 11.1, "38M", 0, 32, 27 }, { 12.27, "38M", 32, 47, 20 } },
}
-- { start, camera shot, followed fighter, name }
local PHASE = {
	{ 0, "follow", N, "1 run in" }, { 1.8, "follow", N, "2 close exchange" }, { 4.1, "charge", N, "3 Naoya charges" }, { 6.42, "wide", N, "4 release, wall 1+2" },
	{ 8.2, "follow", M, "5 change to Maki" }, { 9.6, "charge", M, "6 Maki charges" }, { 12.33, "wide", M, "7 release, wall 3" }, { 14.6, "follow", M, "8 end" },
}
local END = 16
local GROUNDED = { ["34N"] = true, ["04N"] = true, ["04M"] = true, ["06N"] = true, ["37M"] = true, ["31M"] = true, ["38M"] = true }

local function along(m, t)
	local k = PATH[m]
	local i = 1
	while i < #k - 1 and t >= k[i + 1][1] do i += 1 end
	local a, b = k[i], k[i + 1]
	local u = math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
	if not STRAIGHT[b[1]] then u = u * u * (3 - 2 * u) end
	return a[2]:Lerp(b[2], u)
end
local function pick(list, t)
	local r = list[1]
	for _, e in list do if t >= e[1] then r = e end end
	return r
end

-- 3. walls: every stone of the asset is its own part -----------------------------
local standing = Instance.new("Folder") standing.Name = "WallsStanding" standing.Parent = workspace
local rubble = Instance.new("Folder") rubble.Name = "WallsRubble" rubble.Parent = workspace
local pebbles = Instance.new("Folder") pebbles.Name = "WallsPebbles" pebbles.Parent = workspace
local rng = Random.new(7)
local function build(z, x0, columns, rows, turn)
	for c = 1, columns do
		for r = 1, rows do
			local w = assets.BreakableWall:Clone()
			local base = CFrame.new(x0 + (c - (columns + 1) / 2) * 23, (r - 1) * 9.6 - 0.4, z) * CFrame.Angles(0, math.rad(90 + (r % 2) * 180), 0)
			for _, p in w:GetDescendants() do
				if p:IsA("BasePart") then
					local cf = base * (CFrame.new(-8.5, 0, 26.5) * p.CFrame)
					local size = p.Size
					local long = size.X > size.Z and "X" or "Z"
					local n = math.max(1, math.floor(size[long] / 4.5 + 0.5))
					local ax = long == "X" and V(1, 0, 0) or V(0, 0, 1)
					for i = 1, n do
						local b = p:Clone()
						b:ClearAllChildren()
						b.Size = size - ax * (size[long] * (1 - 1 / n))
						b.CFrame = cf * CFrame.new(ax * (size[long] * ((i - 0.5) / n - 0.5)))
						b.Anchored = true b.CanCollide = true
						b:SetAttribute("Home", b.CFrame) b:SetAttribute("Z", z)
						b.Parent = standing
					end
				end
			end
			w:Destroy()
		end
	end
end
local rocks = {}
for _, p in assets.RockPack:GetDescendants() do if p:IsA("BasePart") then table.insert(rocks, p) end end
table.sort(rocks, function(a, b) return a.Size.Magnitude < b.Size.Magnitude end)
local function rebuild()
	standing:ClearAllChildren() rubble:ClearAllChildren() pebbles:ClearAllChildren()
	build(-62, 0, 2, 2) build(-90, 0, 3, 2) build(-6, 2, 2, 2)
end
local pending = {}
local function burst(z, at, dir, power, hole, fall)
	for _, b in standing:GetChildren() do
		if b:GetAttribute("Z") == z then
			local off = (b.Position - at) * V(1, 1, 0)
			local d = off.Magnitude
			if d < hole then
				local k = 1 - d / hole
				b.Anchored = false b.Parent = rubble
				b.AssemblyLinearVelocity = dir * power * (0.35 + k * 0.9) * rng:NextNumber(0.7, 1.2) + (d > 0.1 and off.Unit or V(0, 1, 0)) * rng:NextNumber(10, 28) + V(0, rng:NextNumber(4, 22), 0)
				b.AssemblyAngularVelocity = rng:NextUnitVector() * rng:NextNumber(3, 14)
			elseif d < fall then
				table.insert(pending, { t = 0.05 + (d - hole) * 0.05, b = b, dir = dir })
			end
		end
	end
	for i = 1, 26 do
		local src = rocks[rng:NextInteger(1, #rocks)]
		local r = src:Clone()
		r.Size = src.Size * (rng:NextNumber(0.5, 1.5) / math.max(src.Size.X, src.Size.Y, src.Size.Z))
		r.CFrame = CFrame.new(at + V(rng:NextNumber(-4, 4), rng:NextNumber(-3, 4), 0) + dir * 2) * CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0)
		r.Color = Color3.new(0.388, 0.373, 0.384) r.Material = Enum.Material.Slate if r:IsA("MeshPart") then r.TextureID = "" end
		for _, k in r:GetChildren() do if k:IsA("SurfaceAppearance") or k:IsA("Decal") then k:Destroy() end end
		r.Anchored = false r.CanCollide = true r.Parent = pebbles
		r.AssemblyLinearVelocity = dir * power * rng:NextNumber(0.3, 1.3) + V(rng:NextNumber(-30, 30), rng:NextNumber(5, 40), 0)
	end
end
-- the charge pushes loose stones away from the fighter
local function push(at, radius, speed)
	for _, folder in { rubble, pebbles } do
		for _, b in folder:GetChildren() do
			local off = (b.Position - at) * V(1, 0, 0.5)
			local d = off.Magnitude
			if d < radius and b.Position.Y < 9 then
				b.AssemblyLinearVelocity = (d > 0.3 and off.Unit or V(1, 0, 0)) * speed * (1.2 - 0.5 * d / radius) + V(0, speed * 0.45, 0)
				b.AssemblyAngularVelocity = rng:NextUnitVector() * 6
			end
		end
	end
end
local shoves = {}
local function settle(dt)
	for i = #pending, 1, -1 do
		local e = pending[i]
		e.t -= dt
		if e.t <= 0 then
			table.remove(pending, i)
			if e.b.Parent == standing then
				e.b.Anchored = false e.b.Parent = rubble
				e.b.AssemblyLinearVelocity = e.dir * rng:NextNumber(3, 12)
				e.b.AssemblyAngularVelocity = rng:NextUnitVector() * 2
			end
		end
	end
end
-- each wall breaks when the fighter really reaches it
local HITS = {
	{ who = M, from = 6.45, test = function(p) return p.Z < -59 end, z = -62, dir = V(0, 0, -1), power = 90, hole = 11, fall = 25 },
	{ who = M, from = 7.2, test = function(p) return p.Z < -86.4 end, z = -90, dir = V(0, 0, 1), power = 14, hole = 5, fall = 0 },
	{ who = M, from = 8.45, test = function() return true end, z = -90, dir = V(0, 0, 1), power = 16, hole = 9, fall = 16 },
	{ who = N, from = 12.35, test = function(p) return p.Z > -9 end, z = -6, dir = V(0, 0, 1), power = 90, hole = 10, fall = 21 },
}

-- 4. bodies ------------------------------------------------------------------------
local joints, lift, snap, was = {}, {}, {}, {}
for _, m in { N, M } do
	joints[m], lift[m] = {}, 0
	for _, d in m:GetDescendants() do
		if d:IsA("AnimationConstraint") then joints[m][d.Attachment1.Parent.Name] = d end
		if d:IsA("BasePart") then d.CanCollide = false end
	end
	for _, t in m.Humanoid:FindFirstChildOfClass("Animator") and m.Humanoid.Animator:GetPlayingAnimationTracks() or {} do t:Stop(0) end
end
local T, playing = 0, false
local nowPose = { [N] = {}, [M] = {} }
local function pose(dt)
	for _, m in { N, M } do
		local e = pick(ANIM[m], T)
		if was[m] ~= e then was[m] = e snap[m] = { t = 0, pose = table.clone(nowPose[m]) } end
		local span = e[4] - e[3]
		local f = (T - e[1]) * e[5]
		f = e[3] + (e[6] and f % (span + 0.001) or math.clamp(f, 0, span))
		local p = sample(e[2], f)
		local s = snap[m]
		s.t += dt
		local w = math.clamp(s.t / 0.14, 0, 1)
		for j, cf in p do
			local v = s.pose[j] and w < 1 and s.pose[j]:Lerp(cf, w) or cf
			nowPose[m][j] = v
			if joints[m][j] then joints[m][j].Transform = v end
		end
	end
end
Run.PreSimulation:Connect(pose)
local function low(m)
	local y = 99
	for _, n in { "LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg" } do
		local p = m:FindFirstChild(n)
		if p then
			local r, h = p.CFrame, p.Size / 2
			y = math.min(y, r.Y - math.abs(r.RightVector.Y) * h.X - math.abs(r.UpVector.Y) * h.Y - math.abs(r.LookVector.Y) * h.Z)
		end
	end
	return y
end
local function put(m, p, q, dt)
	local d = (q - p) * V(1, 0, 1)
	local g = GROUNDED[pick(ANIM[m], T)[2]] and p.Y < 3.3
	if g then lift[m] = math.clamp(lift[m] - low(m) * math.min(1, dt * 18), -2, 2) else lift[m] *= math.exp(-dt * 10) end
	m:PivotTo(CFrame.lookAt(p, p + d) + V(0, lift[m], 0))
end

-- 5. camera and measuring -----------------------------------------------------------
local cam = workspace.CurrentCamera
local tV = math.tan(math.rad(FC.FOV / 2))
local rig, hist, prev, lead, order
local inWall = OverlapParams.new() inWall.FilterType = Enum.RaycastFilterType.Include inWall.FilterDescendantsInstances = { standing, rubble }
local wallRay = RaycastParams.new() wallRay.FilterType = Enum.RaycastFilterType.Include wallRay.FilterDescendantsInstances = { standing }
local allRay = RaycastParams.new() allRay.FilterType = Enum.RaycastFilterType.Include allRay.FilterDescendantsInstances = { standing, rubble }
local bitRay = RaycastParams.new() bitRay.FilterType = Enum.RaycastFilterType.Include bitRay.FilterDescendantsInstances = { rubble }
local function box(c, m)
	local x0, x1, y0, y1, ok, seen = 9, -9, 9, -9, true, 0
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			seen += 1
			for sx = -1, 1, 2 do for sy = -1, 1, 2 do for sz = -1, 1, 2 do
				local q = c:PointToObjectSpace(p.CFrame * (p.Size / 2 * V(sx, sy, sz)))
				if q.Z >= -0.1 then ok = false else
					local x, y = q.X / -q.Z / tV, q.Y / -q.Z / tV
					x0, x1, y0, y1 = math.min(x0, x), math.max(x1, x), math.min(y0, y), math.max(y1, y)
				end
			end end end
		end
	end
	assert(seen > 10, m.Name .. " has no visible parts")
	return x0, x1, y0, y1, ok
end
local function aspect() return workspace:GetAttribute("Aspect") or 16 / 9 end
local function reset()
	T, prev, lead, hist, order, pending, shoves = 0, nil, N, {}, {}, {}, {}
	for _, h in HITS do h.done = false end
	rebuild()
	lift[N], lift[M] = 0, 0
	rig = FC.new(along(N, 0), along(M, 0), 5.6, aspect())
	rig.walls = allRay
end
local function clear(c, m, params)
	local d = m.UpperTorso.Position - c.Position
	return workspace:Raycast(c.Position, d, params) == nil
end
-- a jolt whenever a fist or foot reaches the other body (closest moment of the blow)
local reachOld, reachDown, rest, blowsAt = 99, false, 0, {}
local function blows(dt)
	if dt == 0 then return end
	rest -= dt
	local ph = pick(PHASE, T)
	local a = ph[3]
	local b = a == N and M or N
	local d = 99
	for _, n in { "LeftLowerArm", "RightLowerArm", "LeftFoot", "RightFoot" } do
		d = math.min(d, (a[n].Position - b.UpperTorso.Position).Magnitude)
	end
	if d < reachOld - 0.02 then reachDown = true
	elseif d > reachOld + 0.02 then
		if reachDown and reachOld < 3.4 and rest <= 0 then
			local big = T > 6.3 and T < 6.8 or T > 12.2 and T < 12.6
			rig:hit(big and 1 or 0.4) rest = 0.35
			table.insert(blowsAt, string.format("%.2f", T))
		end
		reachDown = false
	end
	reachOld = d
end
local function step(dt)
	T = math.min(T + dt, END)
	local n, k = along(N, T), along(M, T)
	put(N, n, k, dt) put(M, k, n, dt)
	for _, h in HITS do
		local p = h.who == N and n or k
		if not h.done and T >= h.from and h.test(p) then
			h.done = T
			rig:hit(1)
			burst(h.z, V(p.X, p.Y, h.z), h.dir, h.power, h.hole, h.fall)
		end
	end
	blows(dt)
	settle(dt)
	for i, w in { 8.85, 9.45, 10.1 } do
		if T >= w and not shoves[i] then shoves[i] = true push(k, i == 1 and 9 or 12, 30 + i * 5) end
	end
	if T > 10.6 and T < 12.3 then push(k, 6, 32) end
	local ph = pick(PHASE, T)
	local a, b = ph[3] == N and n or k, ph[3] == N and k or n
	if ph[3] ~= lead then lead = ph[3] rig:swap(a, b) end
	local c, fov = rig:step(dt, a, b, rig.shots[ph[2]])
	tV = math.tan(math.rad(fov / 2))
	cam.CameraType = Enum.CameraType.Scriptable
	local vs = cam.ViewportSize
	cam.FieldOfView = math.deg(2 * math.atan(tV * math.max(1, (vs.Y / vs.X) * aspect())))
	cam.CFrame = c
	return c, ph
end
local function log(c, ph)
	local h, e = ph[3], ph[3] == N and M or N
	local x0, x1, y0, y1, ok = box(c, h)
	local a0, a1, b0, b1, ok2 = box(c, e)
	local W = aspect()
	local r = hist[ph[4]]
	if not r then
		r = { n = 0, first = (y1 - y0) / 2, max = 0, foeMax = 0, cut = 0, foe = 0, over = 0, wallH = 0, wallF = 0, inside = 0, bits = 0, mv = 0, tn = 0, low = 99, d0 = (c.Position - h.HumanoidRootPart.Position).Magnitude }
		hist[ph[4]] = r table.insert(order, ph[4])
	end
	r.n += 1
	if prev then
		r.mv = math.max(r.mv, (c.Position - prev.Position).Magnitude)
		r.tn = math.max(r.tn, math.deg(math.acos(math.clamp(c.LookVector:Dot(prev.LookVector), -1, 1))))
	end
	prev = c
	r.last = (y1 - y0) / 2 r.max = math.max(r.max, r.last)
	r.d1 = (c.Position - h.HumanoidRootPart.Position).Magnitude
	if ok2 then r.foeMax = math.max(r.foeMax, (b1 - b0) / 2) end
	if not ok or x0 < -W or x1 > W or y0 < -1 or y1 > 1 then r.cut += 1 end
	if ok2 and a0 >= -W and a1 <= W and b0 >= -1 and b1 <= 1 then r.foe += 1 end
	local ox = math.max(0, math.min(x1, a1) - math.max(x0, a0)) * math.max(0, math.min(y1, b1) - math.max(y0, b0))
	if ox / math.max(1e-4, (a1 - a0) * (b1 - b0)) > 0.5 then r.over += 1 end
	if not clear(c, h, wallRay) then r.wallH += 1 end
	if not clear(c, e, wallRay) then r.wallF += 1 end
	if not clear(c, h, bitRay) then r.bits += 1 end
	if #workspace:GetPartBoundsInRadius(c.Position, 0.5, inWall) > 0 then r.inside += 1 end
	r.low = math.min(r.low, c.Position.Y)
	local l = rig.fov
	r.l0, r.l1, r.lo, r.hi = r.l0 or l, l, math.min(r.lo or l, l), math.max(r.hi or l, l)
	r.small = math.min(r.small or 9, r.last) r.far = math.max(r.far or 0, r.d1)
end
reset()
local ended = 0
Run:BindToRenderStep("FightTest", Enum.RenderPriority.Camera.Value + 5, function(dt)
	if not workspace:GetAttribute("Play") then
		if playing then playing = false reset() end
		step(0) return
	end
	if not playing then playing = true ended = 0 reset() end
	if T < END then
		local c, ph = step(math.min(dt, 1 / 20))
		log(c, ph)
		workspace:SetAttribute("T", T)
	elseif ended == 0 then
		ended = 1
		local o = {}
		for _, k in order do
			local r = hist[k]
			table.insert(o, string.format("%-20s n%3d body %.2f -> %.2f (max %.2f, foe max %.2f) dist %.0f -> %.0f | hero cut %d | foe whole %d%% | foe covered %d%% | standing wall before hero %d foe %d | camera in wall %d | rubble before hero %d | lowest %.1f | max/frame %.1f st %.1f deg | lens %.0f -> %.0f (%.0f-%.0f) | smallest %.2f | farthest %.0f", k, r.n, r.first, r.last, r.max, r.foeMax, r.d0, r.d1, r.cut, r.foe / r.n * 100, r.over / r.n * 100, r.wallH, r.wallF, r.inside, r.bits, r.low, r.mv, r.tn, r.l0, r.l1, r.lo, r.hi, r.small, r.far))
		end
		for _, h in HITS do table.insert(o, "wall " .. h.z .. " hit at " .. tostring(h.done)) end
		table.insert(o, "blows at " .. table.concat(blowsAt, " ")) blowsAt = {}
		workspace:SetAttribute("Report", table.concat(o, "\n"))
	end
end)

--[==[ FightPoses
@34N
0;-0.1,0.1,0;-14,4,0|-18,-8,2|27,4,-1|-62,-47,22|31,0,1|-63,55,-17|31,0,-1|22,1,-14|-13,0,5||17,0,17|-9,0,-6|
1;0,-0.1,0;-14,-7,1|-18,17,-3|27,-9,3|-63,-58,14|=|-61,44,-25|=|29,7,-44|-56,0,0|=|21,18,51|-35,0,0|=
2;0.1,-0.2,-0;-14,-9,1|-18,20,-4|27,-10,3|-63,-59,14|=|-61,42,-26|=|45,17,-14|-52,0,0|=|-2,32,22|-49,0,0|=
3;0.1,0,-0;-14,7,-1|-18,-17,3|27,9,-3|-61,-44,25|=|-63,58,-14|=|-2,-31,-22|-44,0,0|=|36,-27,14|-33,0,0|=
4;=;-14,4,0|-18,-8,2|27,4,-1|-62,-47,22|=|-63,55,-17|=|18,0,9|-9,0,-6|=|-2,-7,-5|-52,0,0|=
5;0,0,-0;-14,0,0|-18,0,0|27,0,0|-62,-51,20|=|-62,51,-20|=|17,0,-30|-15,0,-1|=|31,-9,34|-21,0,-4|=
6;-0.1,0.1,0;-14,7,-1|-18,-17,3|27,9,-3|-61,-44,25|=|-63,58,-14|=|20,0,-2|-10,0,-1|=|13,-1,71|-16,0,-1|=
7;-0.2,0,0;-14,9,-1|-18,-20,4|27,10,-3|-61,-42,26|=|-63,59,-14|=|20,0,-4|-10,0,1|=|-15,28,30|-56,0,0|=
8;-0.1,0.1,0;-14,4,0|-18,-8,2|27,4,-1|-62,-47,22|=|-63,55,-17|=|22,1,-14|-13,0,5|=|17,0,17|-9,0,-6|=
@04N
0;0,0,0;-5,0,0|-5,0,0|20,0,0|28,-9,-26|64,0,0|36,3,27|68,0,0|7,30,-16|-50,0,0|41,6,21|38,-7,-1|-22,0,-3|-12,1,6
1
2;=;-5,4,0|-5,5,-1|20,-8,2|42,-21,-20|38,0,0|55,-7,34|50,0,0|9,26,-16|-52,0,0|41,7,20|40,-14,0|-27,0,-2|-9,4,6
3;=;-6,0,0|-6,0,0|21,0,0|77,0,-19|3,0,3|84,0,14|3,0,-3|8,30,-16|-50,0,0|41,6,21|39,-7,-1|-22,0,-3|-12,1,6
5
6;=;-5,8,0|-5,9,-1|19,-17,3|58,0,7|=|41,14,24|51,0,0|12,22,-15|-53,0,0|41,8,20|40,-20,1|-31,0,-1|-6,7,6
7
8;=;-5,-12,1|-4,-14,2|19,25,-5|51,-16,-51|51,0,0|53,29,12|34,0,0|-2,42,-17|-45,0,0|39,4,23|31,0,-8|-4,0,0|-23,6,6
9
10;=;-5,4,0|-5,5,-1|20,-8,2|53,0,21|2,0,4|34,13,49|69,0,0|9,26,-16|-52,0,0|41,7,20|40,-14,0|-27,0,-2|-9,4,6
11;=;=|=|=|50,0,5|3,0,3|48,7,52|36,0,0|=
13
14;=;-5,-4,0|-5,-5,1|20,8,-2|46,-8,-50|29,0,1|64,0,-5|4,0,-3|4,34,-17|-49,0,0|40,6,22|36,-2,-2|-16,0,-3|-16,0,5
15
16;=;-5,14,-1|-4,16,-2|19,-29,6|69,0,13|2,0,4|43,4,58|58,0,0|16,15,-14|-55,0,0|40,8,19|41,-26,4|-35,0,0|-2,8,6
17
18;=;-5,0,0|-5,0,0|20,0,0|55,0,19|3,0,4|75,0,12|3,0,-3|7,30,-16|-50,0,0|41,6,21|38,-7,-1|-22,0,-3|-12,1,6
19
20;=;-5,-4,0|-5,-5,1|20,8,-2|54,0,33|1,0,4|78,0,11|=|4,34,-17|-49,0,0|40,6,22|36,-2,-2|-16,0,-3|-16,0,5
22
23;=;-4,-8,3|-3,-9,4|17,2,-8|-16,-33,-41|85,0,0|8,18,63|71,0,0|2,38,-21|-50,0,0|41,4,23|29,0,-8|-4,0,-1|-22,2,4
24;=;-4,6,0|-4,7,-1|14,-13,2|2,-44,-53|77,0,0|29,31,28|67,0,0|10,24,-16|-53,0,0|41,7,20|39,-16,1|-28,0,-2|-7,5,6
25
26;0,-0.1,0.2;0,0,-2|0,0,-2|14,1,2|2,-27,-57|70,0,0|20,15,74|74,0,0|16,27,-16|-67,0,0|46,7,19|46,-14,-1|-32,0,0|-14,8,9
27;0,0,0;-5,-8,-2|-5,-10,-1|15,18,-1|18,-13,-41|79,0,0|57,0,-5|0,0,-4|0,38,-15|-45,0,0|39,5,22|36,-1,-3|-14,0,-2|-18,3,6
@04M
0;0,0,0.1;-6,0,0|-6,0,0|24,0,0|-36,-13,-49|51,-25,4|-40,23,43|51,27,-4|39,14,-1|-34,0,0|1,-9,-3|-4,-28,13|-29,0,-2|31,-12,-20
1
2;=;-7,-2,0|-7,-2,0|18,0,-2|-37,-3,-50|56,-28,5|-10,39,41|54,28,-4|40,16,-2|-36,0,0|2,-9,-3|-2,-27,12|=|31,-11,-20
3;=;-6,6,0|-6,7,-1|24,-12,3|1,6,-54|58,-30,6|26,5,-1|50,26,-3|38,8,2|-30,0,0|-2,-8,-3|-8,-28,12|-25,0,-6|31,-18,-18
5
6;=;-5,-4,-2|-5,-5,-1|23,10,0|7,-28,-39|66,-35,10|-23,-37,34|63,35,-8|36,18,-1|-33,0,0|1,-9,-3|-2,-28,15|-33,0,0|32,-8,-20
7
8;=;-1,4,0|-1,5,0|15,0,2|29,17,-27|50,-25,3|-4,13,46|56,30,-6|34,9,0|-30,0,1|-3,-8,-3|-10,-30,14|-28,0,-3|31,-13,-19
9
10;=;-5,10,2|-5,12,1|23,-22,3|2,44,-41|69,-37,12|41,45,31|44,23,-2|38,4,1|-30,0,0|-4,-8,-3|-13,-17,7|-17,0,-10|30,-32,-14
11;=;-5,8,0|-5,9,-1|18,-17,3|-38,52,-30|72,-40,14|31,20,22|42,22,-1|37,6,2|-28,0,1|=|-10,-28,12|-24,0,-6|31,-20,-18
13
14;=;-4,0,0|-4,0,0|18,0,0|-16,10,-55|55,-28,5|-45,-4,56|60,32,-7|36,14,-1|-33,0,0|0,-9,-3|-6,-29,14|-29,0,-2|31,-11,-20
15
16;=;-2,14,3|-2,17,2|18,-4,9|4,-42,-56|57,-29,6|1,-43,21|56,30,-5|35,0,1|-27,0,0|-7,-9,-3|-18,-9,3|-12,0,-11|29,-43,-12
17
18;=;-3,10,-4|-2,11,-5|19,2,12|6,-41,-42|49,-24,3|-58,-28,52|69,39,-12|33,3,5|-21,0,1|-9,-6,-2|-9,-38,17|-29,0,-3|32,-11,-20
19
20;=;-4,8,-3|-3,9,-4|20,2,10|-1,-38,-44|53,-27,4|-55,-16,51|68,38,-10|34,5,4|-24,0,1|-7,-6,-2|-8,-36,16|-29,0,-2|=
22
23;=;-5,-8,0|-5,-9,1|23,16,-4|46,-14,-31|22,-9,-4|54,37,-15|-14,-9,4|37,21,-4|-37,0,0|4,-9,-3|-1,-24,13|-32,0,0|31,-8,-20
24;=;-5,4,0|-5,5,-1|23,-8,2|48,-40,-44|-13,10,-11|45,18,27|20,9,3|37,10,1|-31,0,0|-2,-8,-3|-7,-29,13|-27,0,-4|31,-15,-19
25
26;=;-5,14,-1|-4,16,-2|22,-29,7|23,-40,-48|49,-24,3|25,33,47|38,19,0|36,1,4|-24,0,0|-8,-8,-3|-14,-23,9|-19,0,-10|31,-31,-15
27;=;-5,0,0|-5,0,0|23,0,0|56,-27,-28|9,-2,-7|40,35,50|-13,-10,10|37,14,-1|-33,0,0|0,-9,-3|-5,-28,13|-29,0,-2|31,-12,-20
@06N
0;-0.1,-0.6,0.1;-14,-15,2|-15,-20,8|14,34,-5|15,-2,-58|53,0,0|10,0,75|-24,0,-3|33,33,-27|-50,0,0||-9,-3,22|-17,0,-3|
1;-0.5,-0.5,0.1;=|=|=|48,-15,-41|22,0,7|3,0,85|-25,0,8|=
3;-0.6,-0.7,0.1;-12,-7,4|-13,-6,6|11,14,-5|66,-44,-21|24,0,10|-29,1,81|44,0,0|34,24,-27|=|=|-15,-5,18|-17,0,-5|=
5;-0.7,0.3,0;-4,23,7|-9,15,6|10,-41,-10|3,-46,-68|89,0,0|17,0,15|3,0,-3|33,-6,-23|=|=|-30,-11,3|-14,0,-11|=
7;-0.4,0.4,0;=|=|=|3,-37,-72|88,0,0|18,2,10|9,0,-10|=
9;-0.1,0.3,0;=|=|=|10,-20,-72|=|15,23,23|22,0,-7|=
42;0.4,0,-0.1;=|=|=|6,-8,-73|89,0,0|37,21,20|22,0,-8|=
@18N
0;0,0.1,0;-6,-24,1|-18,-3,10|5,-11,12|62,8,-58|21,0,-6|96,0,16|9,0,2|40,0,-31|-3,0,8|0,35,0|28,20,0|-22,0,7|
3;0,0,0;-5,-24,1|-17,-3,9|7,-11,10|62,10,-50|23,0,-5|96,0,4|8,0,-2|34,0,-27|-2,0,7|0,33,0|26,26,3|-28,0,3|=
8;0,-0.1,0;-2,-24,1|-15,-2,8|9,-11,6|59,14,-38|26,0,-4|91,0,-8|5,0,-5|24,0,-21|0,0,6|0,31,0|24,31,4|-35,0,0|=
@19M
0;0,-1,0;13,57,-9|||30,-30,-79|-3,5,-10|17,22,87|-14,-13,17|72,31,3|-28,0,4||48,0,12|-12,0,-2|
1;0,-2.2,0;8,59,-6|=|=|4,-13,-91|-4,6,-12|6,14,90|-5,-7,13|83,18,-5|-34,0,0|=|71,21,26|-86,0,0|=
3;0,-0.4,0;34,35,-53|=|=|-12,4,-76|14,-5,-5|16,69,57|9,4,2|-8,0,-7||=|2,0,6|-6,0,-3|=
4;0,0.2,0;65,0,7|=|=|-78,-1,21|2,-2,2|44,56,48|-5,-1,-5|-24,0,-59|0,0,-6|=|9,0,60|-6,0,6|=
5;0,0.6,0;-20,3,76|=|=|24,-24,-58|-22,17,-18|-51,32,31|14,6,4|39,-14,-64|-42,0,0|=|9,0,18|-8,0,-7|=
7;0,0.7,0;-19,7,73|=|=|21,-23,-66|-19,16,-18|-5,0,35|-14,-6,-2|13,0,0|-4,0,-4|=|-21,37,15|-25,0,7|=
8;0,0.8,0;-16,-1,81|=|=|78,-2,-40|51,-25,4|-1,3,26|-19,-11,5|6,28,9|-20,0,11|=|2,58,-13|-59,0,0|=
11;0,0.3,0;-56,-12,-10|=|=|-72,14,-20|-24,8,10|74,-15,-51|4,-5,18|-14,0,-31|-6,0,6|=|0,0,-18|0,0,0|=
12;0,-0.1,0;0,10,-50|=|=|-52,-23,-63|34,-16,-1|5,14,5|-14,-5,-6|1,0,-6|-2,0,11|=|0,0,2|=
15;0,0.3,0;22,-3,-52|=|=|-56,-46,-55|47,-23,2|-52,49,7|21,9,3|14,3,-8|-19,0,2|=|11,1,2|-17,0,1|=
17;0,0.4,0;32,10,-30|=|=|-2,-72,-42|-5,0,7|-15,49,12|3,2,-2|33,7,-7|-12,0,10|=|22,0,2|-11,0,3|=
19;=;6,7,-15|=|=|27,-29,-43|1,1,-5|-1,47,32|20,9,3|42,0,-19|-3,0,12|=|47,0,12|-11,0,-7|=
@20M
0;0,0,0;2,0,0|-2,0,0|27,0,0|2,-7,-46|-20,13,-11|2,7,46|-20,-13,10|4,0,-29|-6,0,-7|0,35,0|4,0,33|-6,0,3|0,-35,0
6;=;=|-3,0,0|7,-32,-2|=|-20,13,-10|=|-19,-13,9|=
14;0,0,-0;=|-8,-3,2|-22,-15,-16|-4,-2,-47|-17,11,-8|1,6,48|-16,-10,4|=
27;=;=|-11,-4,3|-44,-10,-9|-7,0,-48|-15,10,-8|0,6,48|-15,-8,3|=
@31M
0;-0.1,0.2,1.3;-53,0,0|-17,0,0|64,-2,-2|-19,9,-39|-16,11,-10|-21,-11,38|-16,-11,9|69,42,-27|-51,0,0|0,-4,0|69,-42,27|-51,0,0|0,4,0
11;-0.1,-0.1,-0.3;=|=|64,2,-6|-21,11,-38|=|-24,-12,38|=
13;0,-0.2,-1;=|=|64,0,-3|=
@37M
0;0,0,0;-6,0,0|-18,0,0|18,0,0|15,-14,-26|-13,10,-12|15,14,26|-13,-10,11|60,38,-41|-72,0,0|0,-29,0|60,-38,41|-72,0,0|0,28,0
@38M
0;-0.7,0,-0.1;-3,0,0|-3,0,0|2,0,0|4,-6,-28|-17,11,-8|4,6,28|-17,-11,7|24,15,-20|-53,0,0|28,-1,17|22,3,16|-54,0,0|31,-19,-24
5;-0.7,0,-0.2;-4,-7,0|-4,-10,-1|3,9,1|-22,-8,-10|-7,2,4|14,12,14|-19,-9,-1|26,15,-20|-54,0,0|30,-1,17|24,3,16|-56,0,0|32,-18,-24
6;-0.7,0,-0.3;-4,-12,0|-4,-16,-2|3,15,2|-36,-14,-8|-4,0,4|-34,54,33|4,3,-2|=
7;-0.6,0,-0.4;-4,-17,-1|-4,-22,-2|3,22,3|-18,12,-7|-19,13,-12|-33,54,44|6,3,0|25,15,-20|-53,0,0|28,-1,17|23,2,16|-54,0,0|31,-19,-24
8;-0.5,0,-0.6;-1,-34,0|-1,-28,-1|1,10,0|-18,20,-11|62,-32,8|-24,12,74|39,20,-1|26,14,-20|-60,0,0|34,-2,16|20,3,15|-50,0,0|28,-20,-23
9;-0.4,0,-0.7;-1,-41,0|=|1,17,1|-19,27,-9|=|-18,16,76|=
11;-0.2,0.1,-0.9;-1,-54,-1|-1,-30,-1|1,-13,0|-30,2,27|57,-29,6|-74,-6,5|12,4,4|28,14,-18|-70,0,0|43,-2,14|19,2,15|-48,0,0|27,-20,-22
12;0.3,0.1,-0.9;-1,-77,-1|-1,-32,-1|0,-10,2|-67,-69,18|41,-20,1|-15,-6,35|-17,-7,-4|30,14,-19|-72,0,0|46,-3,14|=
16;0.6,0.1,-0.8;-1,-86,-1|-1,-24,-1|0,-8,2|-71,-66,20|=|-11,-4,36|-16,-7,-1|=
18;0.8,0,-0.6;-1,-94,-3|-3,-24,-2|0,-2,12|-12,8,-58|14,-5,-5|3,8,46|-14,-10,8|31,14,-19|-74,0,0|47,-3,15|21,2,15|-50,0,0|28,-19,-23
19;1,0,-0.3;0,-99,-4|-4,-23,-3|6,-11,8|-11,0,-66|-8,8,-12|19,18,41|-25,-15,8|32,14,-19|=|=|22,2,15|=
21;1,0,-0.1;0,-100,-4|-4,-24,-3|6,-16,2|-8,-3,-68|-17,13,-13|30,26,38|-25,-16,9|35,14,-18|-73,0,0|44,-2,14|=
22;1,0,0.1;0,99,4|=|3,-17,-2|-16,4,-64|-19,13,-12|40,32,32|-24,-16,11|38,14,-17|=|40,-1,12|=
24;0.8,0,0.5;-2,93,5|-5,-26,-4|4,-9,-1|-25,16,-18|-23,13,-6|51,38,13|-13,-11,12|42,14,-16|-72,0,0|37,0,11|23,2,15|=|29,-19,-23
28;0.3,0,0.7;-4,78,5|-6,-25,-5|5,3,0|-40,30,10|-27,16,-9|49,33,-17|-10,-6,4|47,15,-12|-73,0,0|36,2,7|24,2,16|-52,0,0|30,-19,-23
30;0.2,0,0.8;-4,71,4|-5,-27,-4|4,3,1|11,80,-51|18,-7,-4|37,25,-14|-14,-7,0|47,16,-11|-69,0,0|29,3,5|23,2,15|=
32;-0.3,0,0.6;-4,50,2|-5,-19,-3|4,6,1|-30,66,-59|65,-34,9|-9,-16,-8|-20,-18,20|49,19,-4|-55,0,0|12,5,-3|24,2,16|-54,0,0|31,-18,-24
34;-0.5,0,0.5;-6,36,2|-6,-17,-3|5,7,1|-38,46,-71|61,-32,8|-12,-7,8|-14,-14,19|48,20,0|-41,0,0|0,4,-7|26,2,16|-56,0,0|33,-18,-24
36;-0.6,-0.1,0.3;-6,21,1|=|5,9,2|5,-10,-54|-17,10,-6|-5,-2,8|-16,-8,1|47,21,2|-37,0,0|-4,4,-9|27,2,16|-59,0,0|35,-17,-25
40;-0.6,-0.1,0.2;-8,15,1|-7,-19,-5|6,14,3|3,-8,-50|=|2,3,11|-17,-9,1|49,21,2|-40,0,0|-2,4,-9|28,2,16|-60,0,0|36,-17,-26
47;-0.7,-0.1,0.1;-11,9,1|-10,-23,-8|8,27,9|6,-10,-43|-22,13,-7|13,12,24|-17,-8,-2|53,21,3|=|-3,4,-10|31,2,17|-62,0,0|38,-16,-26
]==]
