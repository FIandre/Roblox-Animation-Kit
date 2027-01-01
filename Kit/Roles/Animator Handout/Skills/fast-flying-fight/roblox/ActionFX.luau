-- ActionFX: very fast flying action, learned from four @thalazydog reels (study notes: ../STUDY.md).
-- Everything is a 3D part or a public free mesh from ReplicatedStorage.ActionAssets. No painted pictures.
--
-- local fx = ActionFX.new(assets, rockList, folder)
-- every rendered frame: fx:step(dt)
-- fx:disc(point, dir, size)          launch disc, stays where the fighter took off
-- fx:trail(root, width, seconds)     long ribbon behind a flying fighter
-- fx:ring(cf, size, life)            magic ring, opens before every beam (0.2-0.3 s)
-- fx:beam(from, to, width, hold)     thin first, then thick
-- fx:drop(from, to, time, size)      small energy drop
-- fx:shield(point, normal, n, tile)  honeycomb shield; shield:hit(point), shield:shatter(point)
-- fx:grab(rootPart, offset, size)    lifts a rock that hangs beside the fighter; rock:throw(target, time)
-- fx:explode(point, radius)          cartoon explosion in blue
-- fx:impact(point, camera, fov)      two-tone impact frames: white, black, inverted, fade
-- fx:skid(root, on)                  rocks and dust along the ground
-- fx:gather(where, h)                ring and dark lens ball that close in, start of a gravity grab
-- fx:crater(point, radius), fx:puffs(...), fx:lines(cf, dir, n)
-- fx.ground = height of the ground: a number (default 0) or a function(point) -> height.
--   On uneven ground: fx.ground = ActionFX.rays({ hero, foe, folder })   (rays down, these models are ignored)

local Lighting = game:GetService("Lighting")
local FX = {}
FX.__index = FX

local V = Vector3.new
local rad = math.rad
local FRAME = 1 / 27.6 -- one picture of the reels; the impact frames change in these steps
FX.FRAME = FRAME
FX.GLOW = 0.55 -- how strongly light parts shine; the reels are plain white without glow (night: about 0.45)

FX.COLOUR = {
	white = Color3.fromRGB(255, 255, 255),
	pale = Color3.fromRGB(190, 228, 255),
	blue = Color3.fromRGB(70, 150, 255),
	deep = Color3.fromRGB(24, 62, 170),
	navy = Color3.fromRGB(10, 20, 58),
	smoke = Color3.fromRGB(150, 160, 182),
	dust = Color3.fromRGB(196, 188, 184),
	rock = Color3.fromRGB(98, 94, 102),
}
local C = FX.COLOUR

-- Colour grade of the impact frames. EXPOSURE lifts the ground over the black/white border:
-- 1.4 tested in the Moonrise night light and by day. Ground black in the white pictures: raise it. Buildings white: lower it.
FX.EXPOSURE = 1.4
FX.GRADES = {
	white = { contrast = 24, bright = 0.12 }, -- ground white, buildings black
	black = { contrast = -24, bright = 0.12 }, -- the same picture inverted
}

local function out(u) return 1 - (1 - u) ^ 3 end
local function pop(u) -- quick growth with a small overshoot
	if u >= 1 then return 1 end
	local w = u - 1
	return 1 + 2.7 * w * w * w + 1.7 * w * w
end
local function clamp01(u) return math.clamp(u, 0, 1) end
local function basis(point, dir) -- Y axis along dir
	local up = math.abs(dir.Unit.Y) > 0.98 and V(1, 0, 0) or V(0, 1, 0)
	return CFrame.lookAt(point, point + dir, up) * CFrame.Angles(-math.pi / 2, 0, 0)
end
FX.basis = basis

function FX.new(assets, rocks, folder)
	local grade = Lighting:FindFirstChild("ActionGrade") or Instance.new("ColorCorrectionEffect")
	grade.Name = "ActionGrade"
	grade.Enabled = false
	grade.Parent = Lighting
	return setmetatable({ assets = assets, rocks = rocks, folder = folder, items = {}, trails = {}, skids = {}, rng = Random.new(11), grade = grade, grades = FX.GRADES }, FX)
end

-- height of the ground under a point
function FX:floor(p)
	local g = self.ground
	if type(g) == "function" then return g(p) end
	return g or 0
end
function FX.rays(ignore, fallback)
	local rule = RaycastParams.new()
	rule.FilterType = Enum.RaycastFilterType.Exclude
	rule.FilterDescendantsInstances = ignore
	return function(p)
		local hit = workspace:Raycast(p + V(0, 3, 0), V(0, -600, 0), rule)
		return hit and hit.Position.Y or fallback or 0
	end
end

function FX:clear()
	for _, e in self.items do e.p:Destroy() end
	self.items = {}
	self.skids = {}
	self.shot = nil
	self.grade.Enabled = false
	self:mute(false)
	self.folder:ClearAllChildren()
end

-- one moving thing: fn(share of life, age, part)
function FX:add(p, life, fn, delay)
	local e = { p = p, life = life, fn = fn, t = -(delay or 0) }
	table.insert(self.items, e)
	if e.t >= 0 then fn(0, 0, p) p.Parent = self.folder end
	return e
end

local function plain(p, colour, neon)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = neon and Enum.Material.Neon or Enum.Material.SmoothPlastic
	p.Color = neon and Color3.new():Lerp(colour, FX.GLOW) or colour
	return p
end
function FX:mesh(name, colour, neon)
	local p = plain(self.assets[name]:Clone(), colour, neon)
	p.DoubleSided = true
	return p, p.Size
end
local function ball(colour, neon) -- stretched sphere of any size
	local p = plain(Instance.new("Part"), colour, neon)
	local m = Instance.new("SpecialMesh")
	m.MeshType = Enum.MeshType.Sphere
	m.Parent = p
	return p
end
local function wedge(colour, neon)
	return plain(Instance.new("WedgePart"), colour, neon)
end
-- a spike lies flat towards the viewer, wide end at "from", tip along dir
local function layWedge(p, from, dir, view, length, width)
	local up = view:Cross(dir)
	if up.Magnitude < 0.01 then up = V(0, 1, 0) end
	p.Size = V(math.max(width * 0.35, 0.05), math.max(width, 0.05), math.max(length, 0.05))
	p.CFrame = CFrame.lookAt(from + dir * length / 2, from + dir * length, up)
end

function FX:step(dt)
	for i = #self.items, 1, -1 do
		local e = self.items[i]
		e.t += dt
		if e.t >= e.life then
			e.p:Destroy()
			table.remove(self.items, i)
		elseif e.t >= 0 then
			e.fn(e.t / e.life, e.t, e.p)
			if not e.p.Parent then e.p.Parent = self.folder end
		end
	end
	for _, s in self.skids do self:skidStep(s) end
	self:impactStep(dt)
end

-- LAUNCH DISC ---------------------------------------------------------------------
-- thin disc -> biggest, solid -> torn into claws -> star of shreds -> gone: 6 pictures, 0.2 s
function FX:disc(point, dir, size)
	dir = dir.Unit
	local cf, rng = basis(point, dir), self.rng
	local spin = rng:NextNumber(0, 6)
	local core = ball(C.white, true)
	self:add(core, 0.11, function(u)
		local d = size * (0.35 + 0.6 * out(u))
		core.Size = V(d, 0.25, d)
		core.CFrame = cf
		core.Transparency = 0.15 + 0.75 * u * u
	end)
	local ring, base = self:mesh("Ring1", C.white, true)
	self:add(ring, 0.16, function(u)
		local d = size * (0.5 + 0.55 * out(u))
		ring.Size = V(d, 0.9 * (1 - u) + 0.1, d) * V(1, base.Y > 0 and 1 or 1, 1)
		ring.CFrame = cf * CFrame.Angles(0, spin + u * 0.5, 0)
		ring.Transparency = u < 0.55 and 0 or (u - 0.55) / 0.45
	end, 0.02)
	local swirl = self:mesh("Swirl", C.pale, true)
	self:add(swirl, 0.2, function(u)
		local d = size * (0.8 + 0.5 * out(u))
		swirl.Size = V(d, 1.6 * (1 - u) + 0.1, d)
		swirl.CFrame = cf * CFrame.Angles(0, spin - u * 1.4, 0)
		swirl.Transparency = 0.1 + 0.9 * u * u
	end, 0.06)
	local n = 22
	for i = 1, n do
		local a = (i + rng:NextNumber(-0.35, 0.35)) / n * 2 * math.pi
		local ray = cf:VectorToWorldSpace(V(math.cos(a), 0, math.sin(a)))
		local long, wide = rng:NextNumber(0.22, 0.42) * size, rng:NextNumber(0.05, 0.1) * size
		local p = wedge(C.white, true)
		self:add(p, 0.17, function(u)
			layWedge(p, point + ray * size * (0.26 + 0.3 * out(u)) - dir * u * 1.5, ray, dir, long * (1 - 0.6 * u), wide * (1 - u))
		end, 0.07)
	end
end

-- RIBBON TRAIL ----------------------------------------------------------------------
function FX:trail(root, width, seconds, colour)
	local list = {}
	for i, t in { { 1, 0, C.white, 0 }, { 1.9, 0.06, colour or C.blue, 0.55 } } do
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = V(0, width * t[1] / 2, 0), V(0, -width * t[1] / 2, 0)
		a.Parent, b.Parent = root, root
		local r = Instance.new("Trail")
		r.Attachment0, r.Attachment1 = a, b
		r.FaceCamera = true
		r.Lifetime = seconds
		r.MinLength = 0.3
		r.MaxLength = 0
		r.LightInfluence = 0
		r.LightEmission = 0.1
		r.Color = ColorSequence.new(t[3])
		r.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.7, 0.85), NumberSequenceKeypoint.new(1, 0) })
		r.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, t[4]), NumberSequenceKeypoint.new(0.75, t[4]), NumberSequenceKeypoint.new(1, 1) })
		r.Enabled = false
		r.Parent = root
		table.insert(list, r)
		table.insert(self.trails, { r = r, colour = t[3] })
	end
	return function(on)
		for _, r in list do r.Enabled = on end
	end
end

-- MAGIC RINGS, BEAMS, DROPS -----------------------------------------------------------
function FX:ring(cf, size, life, colour)
	life = life or 0.8
	for i, t in { { "Magic2", 1, 1.6, 0, C.white }, { "Magic2", 0.62, -2.4, 0.5, colour or C.blue }, { "Magic1", 1.25, 0.8, -0.4, colour or C.blue } } do
		local p, base = self:mesh(t[1], t[5], true)
		local flat = base.Y < base.Z
		p.Transparency = i == 3 and 0.62 or 0
		self:add(p, life, function(u, age)
			local grow = pop(clamp01(age / 0.16)) * (u > 0.8 and 1 - ((u - 0.8) / 0.2) ^ 2 or 1)
			local d = math.max(size * t[2] * grow, 0.05)
			if flat then
				p.Size = V(d, size * 0.03, d)
				p.CFrame = cf * CFrame.new(0, 0, t[4]) * CFrame.Angles(math.pi / 2, 0, 0)
			else
				p.Size = V(d, d, size * 0.03)
				p.CFrame = cf * CFrame.new(0, 0, t[4]) * CFrame.Angles(0, 0, age * t[3])
			end
		end, (i - 1) * 0.03)
	end
end

function FX:beam(from, to, width, hold)
	hold = hold or 0.3
	local d = to - from
	local cf = CFrame.lookAt(from + d / 2, to)
	for _, t in { { 0.42, C.white, 0, true }, { 0.85, C.pale, 0.45, true }, { 1.7, C.blue, 0.72, true } } do
		for half = 0, 1 do -- two overlapping spheres: no thin point at the ring, still soft
			local p = ball(t[2], t[4])
			p.Transparency = t[3]
			self:add(p, hold + 0.12, function(u, age)
				local w = age < 0.07 and 0.22 or 0.22 + 0.78 * pop(clamp01((age - 0.07) / 0.06))
				if u > 0.72 then w *= 1 - (u - 0.72) / 0.28 end
				w = math.max(width * t[1] * w, 0.05)
				p.Size = V(w, w, d.Magnitude * (half == 0 and 1.04 or 0.7))
				p.CFrame = cf * CFrame.new(0, 0, half == 0 and 0 or d.Magnitude * 0.17)
			end)
		end
	end
	self:puffs(to, 5, width * 1.1, width * 1.4, 6, 0.6, C.smoke, 0.08)
	self:burst(to, -d.Unit, 14, width * 3.2, 0.16, 0.07)
end

function FX:drop(from, to, time, size, done)
	local d = to - from
	for _, t in { { 1, C.white, 0 }, { 1.7, C.blue, 0.5 } } do
		local p = ball(t[2], true)
		p.Transparency = t[3]
		self:add(p, time, function(u)
			local at = from + d * u
			p.Size = V(size * t[1], size * t[1], size * t[1] * 3.4)
			p.CFrame = CFrame.lookAt(at, at + d)
		end)
	end
	local mark = ball(C.white, true)
	mark.Transparency = 1
	self:add(mark, 0.05, function()
		if done then done() done = nil end
	end, time)
end

-- star of short solid spikes at a hit
function FX:burst(point, normal, n, size, life, delay, colour)
	local rng = self.rng
	for i = 1, n do
		local dir = (rng:NextUnitVector() + normal * 0.7).Unit
		local long, wide = size * rng:NextNumber(0.5, 1.2), size * rng:NextNumber(0.018, 0.06)
		local p = wedge(i % 3 == 0 and (colour or C.blue) or C.white, true)
		self:add(p, life * rng:NextNumber(0.7, 1.2), function(u)
			layWedge(p, point + dir * size * (0.05 + 0.6 * out(u) * u), dir, normal, long * (0.4 + 0.6 * out(u)) * (1 - u * u * 0.7), wide * (1 - u))
		end, delay)
	end
end

-- DUST, ROCKS, CRATER, SKID -------------------------------------------------------------
function FX:puffs(point, n, size, spread, up, life, colour, delay)
	local rng = self.rng
	for i = 1, n do
		local lump = i % 3 > 0
		local p, base = self:mesh(lump and "Smoke23" or "Smoke48", (colour or C.dust):Lerp(C.white, rng:NextNumber(0, 0.25)))
		p.Material = Enum.Material.Sand
		local unit = base / math.max(base.X, lump and 0 or base.Y, base.Z) * V(1, lump and 0.62 or 1, 1)
		local a = rng:NextNumber(0, 6.28)
		local off = V(math.cos(a), 0, math.sin(a)) * spread * rng:NextNumber(0.2, 1)
		local s = size * rng:NextNumber(0.6, 1.3)
		local turn = CFrame.Angles(lump and rng:NextNumber(-0.5, 0.5) or rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0)
		local rise = up * rng:NextNumber(0.3, 1)
		self:add(p, life * rng:NextNumber(0.75, 1.25), function(u)
			p.Size = unit * math.max(s * (0.35 + 0.8 * out(clamp01(u * 1.6))) * (1 - clamp01((u - 0.45) / 0.55) ^ 1.7), 0.05)
			p.CFrame = CFrame.new(point + off * (0.4 + 0.9 * out(u)) + V(0, rise * out(u), 0)) * turn * CFrame.Angles(0, u * 0.8, 0)
		end, delay)
	end
end

function FX:rock(size, colour)
	local src = self.rocks[self.rng:NextInteger(1, #self.rocks)]
	local p = src:Clone()
	p:ClearAllChildren()
	if p:IsA("MeshPart") then p.TextureID = "" end
	plain(p, colour or C.rock)
	p.Material = Enum.Material.Slate
	p.Size = src.Size * (size / math.max(src.Size.X, src.Size.Y, src.Size.Z))
	return p
end

-- rocks that fly in an arc and shrink away on the ground
function FX:debris(point, dir, n, speed, size, spread)
	local rng, floor = self.rng, self:floor(point)
	for _ = 1, n do
		local p = self:rock(size * rng:NextNumber(0.4, 1.4))
		local v = (dir + rng:NextUnitVector() * (spread or 0.7)).Unit * speed * rng:NextNumber(0.4, 1.2)
		local axis, full = rng:NextUnitVector(), p.Size
		self:add(p, rng:NextNumber(0.9, 1.7), function(u, t)
			local at = point + v * t + V(0, -90 * t * t, 0)
			p.CFrame = CFrame.new(at.X, math.max(at.Y, floor + 0.2), at.Z) * CFrame.fromAxisAngle(axis, t * 9)
			p.Size = full * (u > 0.75 and math.max(1 - (u - 0.75) * 4, 0.02) or 1)
		end)
	end
end

function FX:crater(point, radius, life)
	life = life or 2.6
	point = V(point.X, self:floor(point), point.Z)
	for i, t in { { "RockRing", 2, 0.34 }, { "Slabs", 1.25, 0.5 } } do
		local p, base = self:mesh(t[1], C.rock)
		p.Material = Enum.Material.Slate
		local unit = base / math.max(base.X, base.Z)
		self:add(p, life, function(u, age)
			local k = pop(clamp01(age / 0.12))
			local sink = u > 0.8 and (u - 0.8) * 5 or 0
			p.Size = unit * V(1, radius * t[3] / (unit.Y * radius * t[2]) * k + 0.01, 1) * radius * t[2] * (0.6 + 0.4 * k)
			p.CFrame = CFrame.new(point + V(0, p.Size.Y * (0.28 - sink), 0)) * CFrame.Angles(0, i * 1.3, 0)
		end)
	end
	self:puffs(point + V(0, 0.6, 0), 20, radius * 0.55, radius * 1.5, radius * 0.3, 1.1)
	self:debris(point + V(0, 1, 0), V(0, 1, 0), 16, radius * 6, radius * 0.16, 0.9)
end

function FX:skid(root, on)
	if not on then
		self.skids[root] = nil
	elseif not self.skids[root] then
		self.skids[root] = { root = root, last = root.Position, n = 0 }
	end
end
function FX:skidStep(s)
	local at = s.root.Position
	local move = (at - s.last) * V(1, 0, 1)
	if move.Magnitude < 1.2 then return end
	local dir, rng = move.Unit, self.rng
	local side = V(-dir.Z, 0, dir.X)
	for k = 0, math.floor(move.Magnitude / 1.2) - 1 do
		local p0 = s.last + dir * k * 1.2
		local floor = self:floor(p0)
		s.n += 1
		for _, sg in { -1, 1 } do
			local rock = self:rock(rng:NextNumber(0.7, 2.1))
			local full, spot = rock.Size, V(p0.X, floor, p0.Z) + side * sg * rng:NextNumber(0.5, 1.9)
			local turn, hop = CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), rng:NextNumber(0.4, 2.6)
			self:add(rock, rng:NextNumber(1.6, 2.4), function(u, t)
				local k2 = pop(clamp01(t / 0.1))
				local y = math.max(0, hop * math.sin(math.min(t / 0.32, 1) * math.pi))
				rock.Size = full * math.max(k2 * (u > 0.8 and 1 - (u - 0.8) * 5 or 1), 0.02)
				rock.CFrame = CFrame.new(spot + side * sg * t * 0.6 + V(0, y + full.Y * 0.25, 0)) * turn
			end)
		end
		if s.n % 3 == 0 then self:puffs(V(p0.X, floor + 0.8, p0.Z), 2, 3, 1.6, 2.4, 1) end
	end
	s.last = at
end

-- GRAVITY: shell, grab and throw -----------------------------------------------------------
-- ring pops out and closes, dark lens ball shrinks onto a small core: everything runs inwards (1.15 s)
function FX:gather(where, h)
	local ring = self:mesh("Torus", C.white, true)
	self:add(ring, 0.6, function(_, t)
		local d = h * (t < 0.11 and 0.5 + 0.8 * out(t / 0.11) or 1.3 - 0.7 * (t - 0.11) / 0.49)
		ring.Size = V(d, 0.05 * h, d)
		ring.CFrame = where() * CFrame.Angles(math.pi / 2, 0, 0)
		ring.Transparency = clamp01((t - 0.45) / 0.15)
	end)
	local lens = ball(C.deep)
	self:add(lens, 0.62, function(u)
		local d = h * (2.4 - 1.9 * u ^ 1.3)
		lens.Size = V(d, d, d)
		lens.Transparency = 0.86 - 0.3 * u
		lens.CFrame = where()
	end, 0.36)
	for _, t in { { 0.75, C.navy, 0 }, { 1.15, C.blue, 0.6 } } do
		local core = ball(t[2], t[2] == C.blue)
		core.Transparency = t[3]
		self:add(core, 0.95, function(u)
			local d = math.max(h * 0.36 * t[1] * (u < 0.3 and u / 0.3 or 1 - (u - 0.3) / 0.7), 0.05)
			core.Size = V(d, d, d)
			core.CFrame = where()
		end, 0.22)
	end
end

function FX:grab(root, offset, size)
	local start = V(root.Position.X, self:floor(root.Position) - size * 0.3, root.Position.Z) + root.CFrame:VectorToWorldSpace(offset) * V(1, 0, 1)
	local rock = self:rock(size, Color3.fromRGB(84, 82, 92))
	local g = { rock = rock, pos = start, vel = Vector3.zero, spin = 0 }
	self:puffs(start + V(0, 1, 0), 8, size * 0.6, size * 0.8, 2, 0.9)
	self:debris(start + V(0, 1, 0), V(0, 1, 0), 10, 26, size * 0.14, 0.6)
	local last = 0
	g.item = self:add(rock, 60, function(_, age)
		local dt = math.min(age - last, 1 / 20)
		last = age
		if g.flight then
			g.flight.t += dt
			local u = clamp01(g.flight.t / g.flight.time)
			g.pos = g.flight.from:Lerp(g.flight.target(), u * u * 0.4 + u * 0.6)
			g.spin += dt * 16
			if u >= 1 then
				g.item.life = 0
				if g.flight.done then g.flight.done(g.pos) end
			end
		else -- soft spring: the rock always arrives a little late
			local want = root.Position + root.CFrame:VectorToWorldSpace(offset) + V(0, math.sin(age * 4) * 0.5, 0)
			local pull = age < 0.12 and 0 or 46
			g.vel += ((want - g.pos) * pull - g.vel * 9) * dt
			g.pos += g.vel * dt
			g.spin += dt * 1.4
		end
		rock.CFrame = CFrame.new(g.pos) * CFrame.Angles(g.spin * 0.7, g.spin, 0.4)
	end)
	function g.throw(_, target, time, done)
		g.flight = { t = 0, time = time, from = g.pos, target = target, done = done }
	end
	return g
end

-- HONEYCOMB SHIELD ---------------------------------------------------------------------------
function FX:shield(point, normal, rings, tile, life)
	normal = normal.Unit
	local cf, rng = basis(point, normal), self.rng
	local bow, s = tile * rings * 1.9, { tiles = {} }
	for q = -rings, rings do
		for r = math.max(-rings, -q - rings), math.min(rings, -q + rings) do
			if not (math.max(math.abs(q), math.abs(r), math.abs(q + r)) == rings and rng:NextNumber() < 0.35) then
				local x, z = tile * math.sqrt(3) * (q + r / 2), tile * 1.5 * r
				local d = math.sqrt(x * x + z * z)
				local place = cf * CFrame.new(0, -bow, 0) * CFrame.Angles(math.atan2(z, bow), 0, -math.atan2(x, bow)) * CFrame.new(0, bow, 0)
				local rim, bars = Instance.new("Model"), {}
				for i = 1, 6 do
					bars[i] = plain(Instance.new("Part"), C.pale, true)
					bars[i].Parent = rim
				end
				local face = self:mesh("Hex1", C.blue, true)
				local t = { place = place, flash = 0 }
				local late = d / tile * 0.022 + rng:NextNumber(0, 0.03)
				for i, p in { rim, face } do
					local k0 = i == 1 and 0.93 or 0.9
					local item
					item = self:add(p, life, function(u, age)
						local k = pop(clamp01(age / 0.09)) * (u > 0.88 and (1 - u) / 0.12 or 1) * k0
						local here = place
						if t.broken then
							local b = clamp01((age - t.broken.at) / t.broken.life)
							if not t.broken.set then t.broken.set = true t.broken.at = age b = 0 end
							k = k0 * (1 - b)
							here = CFrame.new(t.broken.v * out(b)) * place * CFrame.Angles(b * t.broken.spin, 0, b * 3)
							if b >= 1 then item.life = 0 end
						end
						t.flash *= 0.93
						if i == 2 then
							p.CFrame = here
							p.Size = V(math.sqrt(3) * tile * k + 0.02, 0.06, 2 * tile * k + 0.02)
							p.Transparency = 0.84 - 0.6 * t.flash
							return
						end
						for e, bar in bars do
							bar.Size = V(tile * k + 0.05, 0.14, tile * 0.11)
							bar.CFrame = here * CFrame.Angles(0, (e + 0.5) * math.pi / 3, 0) * CFrame.new(0, 0, tile * k * math.sqrt(3) / 2)
						end
					end, late)
				end
				table.insert(s.tiles, t)
			end
		end
	end
	function s.hit(_, at)
		for _, t in s.tiles do t.flash = math.max(t.flash, 1 - (t.place.Position - at).Magnitude / (tile * 4)) end
		self:burst(at, normal, 16, tile * 2.2, 0.16)
	end
	function s.shatter(_, at, push)
		for _, t in s.tiles do
			local off = t.place.Position - at
			t.broken = { at = 0, life = rng:NextNumber(0.3, 0.6), v = (off.Unit + rng:NextUnitVector() * 0.5) * 16 + (push or Vector3.zero), spin = rng:NextNumber(-9, 9) }
			t.flash = 1
		end
		self:burst(at, normal, 30, tile * 5, 0.24)
	end
	return s
end

-- CARTOON EXPLOSION -----------------------------------------------------------------------------
-- blobs in three shells: navy rim behind, blue, white heart towards the camera; then smoke
-- quick = true: no smoke left over, for a cut to the far view right after it (0.33 s)
function FX:explode(point, radius, camera, quick)
	local rng = self.rng
	local view = (camera.CFrame.Position - point).Unit
	for i = 1, 13 do
		local dir = rng:NextUnitVector()
		dir = V(dir.X, math.abs(dir.Y) * 1.1 - 0.25, dir.Z)
		local off = i == 1 and Vector3.zero or dir * radius * rng:NextNumber(0.35, 0.72)
		local s = radius * (i == 1 and 1.25 or rng:NextNumber(0.55, 0.95))
		local turn, late = CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), (i - 1) * 0.006
		for k, t in { { 1.12, C.navy, false, -0.16 }, { 1, C.blue, false, 0 }, { i % 4 == 0 and 0.5 or 0.84, C.white, true, 0.17 } } do
			local p, base = self:mesh("Smoke48", t[2], t[3])
			local unit = base / math.max(base.X, base.Y, base.Z)
			self:add(p, quick and 0.36 or k == 3 and 0.44 or 1.15 * rng:NextNumber(0.85, 1.15), function(u, age)
				local g = pop(clamp01(age / 0.1)) * (1 + 0.25 * u)
				if k == 3 then g *= 1 - clamp01((age - 0.2) / 0.24) ^ 2 end
				if k == 2 then
					p.Color = (age < 0.1 and C.pale or C.pale:Lerp(C.blue, clamp01((age - 0.1) / 0.15))):Lerp(C.smoke, clamp01((age - 0.35) / 0.35))
				elseif k == 1 then
					p.Color = C.navy:Lerp(C.smoke, clamp01((age - 0.4) / 0.5))
				end
				if k < 3 then p.Transparency = clamp01((age - 0.5) / 0.6) end
				p.Size = unit * math.max(s * t[1] * g, 0.05)
				p.CFrame = CFrame.new(point + off * (0.7 + 0.5 * out(u)) + view * s * t[4] + V(0, s * t[4] * 0.45 + 3 * u, 0)) * turn
			end, late)
		end
	end
	self:burst(point, view, 40, radius * 2.1, 0.2, 0, C.pale)
	self:debris(point, V(0, 1, 0), 16, radius * 7, radius * 0.1, 1)
end

-- growing energy ball on a hand or a staff; ball.size and ball.pos are set from outside
function FX:orb(life)
	local o = { size = 0.5, pos = Vector3.zero }
	for _, t in { { 1, C.white, 0 }, { 1.35, C.pale, 0.5 }, { 1.8, C.blue, 0.72 } } do
		local p = ball(t[2], true)
		p.Transparency = t[3]
		local item
		item = self:add(p, life, function(_, age)
			local d = math.max(o.size * t[1] * (1 + 0.05 * math.sin(age * 40)), 0.05)
			p.Size = V(d, d, d)
			p.CFrame = CFrame.new(o.pos)
			if o.gone then item.life = 0 end
		end)
	end
	return o
end

-- thin streaks rushing past the lens
function FX:lines(cf, dir, n, reach)
	local rng = self.rng
	reach = reach or 26
	for _ = 1, n do
		local a, r = rng:NextNumber(0, 6.28), rng:NextNumber(0.55, 1.1)
		local z = rng:NextNumber(0.5, 1.3) * reach
		local at = cf * V(math.cos(a) * r * z * 1.3, math.sin(a) * r * z * 0.8, -z)
		local long, p = rng:NextNumber(5, 15), ball(C.white, true)
		local w = z * 0.0035
		self:add(p, rng:NextNumber(0.1, 0.2), function(u, t)
			p.Size = V(w, w, long)
			p.CFrame = CFrame.lookAt(at - dir * t * 130, at - dir * t * 130 + dir)
			p.Transparency = 0.35 + 0.65 * u
		end)
	end
end

-- IMPACT FRAMES -----------------------------------------------------------------------------------
-- picture by picture (27.6 per second): 1-2 white with a dark star, 3-5 black with white rays,
-- 6-7 white with black buildings and thin streaks, 8-9 fade back. About 0.3 s.
-- The rays are solid spikes standing halfway between the camera and the hit.
local ORDER = { "white", "white", "black", "black", "black", "white", "white", "fade", "fade" }
local LIGHT = { "ExposureCompensation", "FogEnd", "FogStart" }
function FX:mute(on) -- bloom, tint, blur and fog of the scene pause during the impact frames
	if on and not self.muted then
		self.muted, self.light = {}, {}
		for _, k in LIGHT do self.light[k] = Lighting[k] end
		Lighting.ExposureCompensation, Lighting.FogEnd, Lighting.FogStart = self.exposure or FX.EXPOSURE, 1e5, 9e4
		for _, e in Lighting:GetChildren() do
			if e:IsA("PostEffect") and e ~= self.grade and e.Enabled then
				e.Enabled = false
				table.insert(self.muted, e)
			end
		end
	elseif not on and self.muted then
		for _, e in self.muted do e.Enabled = true end
		for k, v in self.light do Lighting[k] = v end
		self.muted = nil
	end
end
function FX:impact(point, camera, fov)
	self:mute(true)
	self.shot = { t = 0, k = 0, point = point, camera = camera, fov = fov }
	self:impactStep(0)
end
function FX:impactStep(dt)
	local s = self.shot
	if not s then return end
	s.t += dt
	local k = math.floor(s.t / FRAME) + 1
	if k == s.k then return end
	s.k = k
	local name = ORDER[k]
	local box = self.folder:FindFirstChild("Impact")
	if box then box:Destroy() end
	for _, t in self.trails do t.r.Color = ColorSequence.new(name == "black" and Color3.new() or t.colour) end
	if not name then
		self.shot, self.grade.Enabled = nil, false
		self:mute(false)
		return
	end
	local g = self.grades[name == "fade" and "white" or name]
	local last = k == #ORDER
	local w = name == "fade" and (last and 0.015 or 0.05) or 1
	self.grade.Enabled = true
	self.grade.Saturation = name == "fade" and (last and -0.35 or -0.7) or -1
	self.grade.Contrast = g.contrast * w
	self.grade.Brightness = name == "fade" and 0 or g.bright
	if name == "fade" then -- colour and light come back in two steps
		local base = self.light.ExposureCompensation
		Lighting.ExposureCompensation = base + ((self.exposure or FX.EXPOSURE) - base) * (last and 0.3 or 0.65)
		return
	end

	box = Instance.new("Folder")
	box.Name = "Impact"
	local cf, rng = s.camera.CFrame, self.rng
	local at = cf.Position:Lerp(s.point, 0.5)
	local view = (s.point - cf.Position).Unit
	local half = (at - cf.Position).Magnitude * math.tan(rad((s.fov or s.camera.FieldOfView) / 2))
	local flat = CFrame.lookAt(at, at + view, cf.UpVector)
	local function rays(n, r0, r1, long0, long1, wide, inward)
		for i = 1, n do
			local a = (i + rng:NextNumber(-0.5, 0.5)) / n * 2 * math.pi
			local dir = flat:VectorToWorldSpace(V(math.cos(a), math.sin(a), 0))
			local p = wedge(Color3.new(), false) -- black; the inverted grade shows it white
			local from = at + dir * half * rng:NextNumber(r0, r1)
			layWedge(p, from, inward and -dir or dir, view, half * rng:NextNumber(long0, long1), half * wide * rng:NextNumber(0.4, 1.5))
			p.Parent = box
		end
	end
	if k == 1 then
		rays(60, 0.03, 0.07, 0.05, 0.2, 0.016)
	elseif k == 2 then
		rays(80, 0.13, 0.2, 0.06, 0.24, 0.018)
		rays(60, 0.13, 0.2, 0.03, 0.09, 0.018, true)
	elseif name == "black" then
		local r = 0.24 + (k - 3) * 0.09
		rays(120, r, r + 0.08, 0.25, 1.5, 0.034)
		rays(80, r, r + 0.06, 0.04, 0.12, 0.03, true)
	else
		rays(44, 0.55, 1.1, 0.3, 1.2, 0.006)
	end
	-- plain sheet far behind everything: the sky turns white (black when inverted), by day and by night
	local sheet = plain(Instance.new("Part"), C.white, true)
	sheet.Color = Color3.new(0.3, 0.3, 0.3)
	sheet.Size = V(2048, 2048, 1)
	sheet.CFrame = cf * CFrame.new(0, 0, -(self.sky or 640))
	sheet.Parent = box
	box.Parent = self.folder
end

return FX
