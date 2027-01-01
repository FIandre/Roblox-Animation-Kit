-- FightCamera: follow camera for battles, from the "Frieren vs Clone" camera study.
-- Rules and shot presets: Notes/Clone fight, camera.md in the handout
-- Pure maths: step() returns a CFrame. It never touches workspace.CurrentCamera itself.
--
-- local cam = FightCamera.new(heroPos, foePos)
-- each frame: camera.CFrame = cam:step(dt, heroPos, foePos, FightCamera.SHOTS.follow)
-- Upright 9:16: FightCamera.new(heroPos, foePos, bodyHeight, 9 / 16), then use cam.shots.follow etc.
-- Each frame, after step(): camera.FieldOfView = cam.fov (the lens changes with the shot).
-- At every blow or wall hit: cam:hit(1), lighter blows cam:hit(0.4).
-- Positions are body centres (HumanoidRootPart).
--
-- Fast flying fights (from the @thalazydog reels, study notes in ../STUDY.md):
-- shots.fight = the 0.5x camera (twice the distance), shots.far = 0.15x for the moment after a big explosion,
-- shots.grow = slow way back from far. cam:kick() at a launch, cam:catch() when the hero is thrown at the lens,
-- cam:snap() right after the impact frames, cam:nod() after a hit on the opponent.

local FightCamera = {}
FightCamera.__index = FightCamera

FightCamera.FOV = 50 -- vertical, degrees; lens of a shot that names none
FightCamera.MAX_BODY = 0.44 -- hard limit: body always clearly under half the picture (no face close-ups)

-- body = hero height / picture height. pitch = degrees above the hero. side = share of distance to the right.
-- foe = how far the aim moves towards the opponent (0-1).
-- time = seconds of blending into the shot: charge is a slow pan in, wide is the fast pan out on release.
-- lens = vertical field of view: wide lens for power and depth, long lens for the push in.
-- tilt = degrees of roll; the side changes with every new shot.
-- windup = the first moment of a charge: a fast pull out before the slow push in (from "Nixon vs The Demon King").
-- swing = extra degrees around the hero, so the hero's back does not cover the opponent.
FightCamera.SHOTS = {
	wide = { body = 0.14, pitch = 27, side = 0.00, foe = 0.45, swing = 0, time = 0.25, lens = 74, tilt = 8 },
	follow = { body = 0.22, pitch = 22, side = 0.18, foe = 0.35, swing = 0, lens = 52, tilt = 4 }, -- default
	charge = { body = 0.36, pitch = 24, side = 0.22, foe = 0.30, swing = 28, time = 0.6, lens = 40, tilt = 6, windup = { body = 0.13, pitch = 28, lens = 72, time = 0.14, hold = 0.5 } },
	release = { body = 0.35, pitch = 32, side = 0.25, foe = 0.50, swing = 35, lens = 50, tilt = 8 },
	high = { body = 0.15, pitch = 50, side = 0.00, foe = 0.40, swing = 0, lens = 60, tilt = 0 },
	fight = { body = 0.10, pitch = 24, side = 0.10, foe = 0.45, swing = 14, time = 0.3, lens = 62, tilt = 5, lag = 14, off = 19 },
	far = { body = 0.032, pitch = 24, side = 0.00, foe = 0.40, swing = 10, time = 0.02, lens = 66, tilt = 6, lag = 40, off = 19 },
	grow = { body = 0.12, pitch = 20, side = 0.10, foe = 0.35, swing = 14, time = 1.3, lens = 60, tilt = 3, lag = 14, off = 17 },
}

-- Upright pictures (9:16): less sideways, because the picture is narrow.
FightCamera.SHOTS_TALL = {
	wide = { body = 0.14, pitch = 27, side = 0.00, foe = 0.45, swing = 0, time = 0.25, lens = 78, tilt = 8 },
	follow = { body = 0.21, pitch = 24, side = 0.08, foe = 0.35, swing = 8, lens = 54, tilt = 4 },
	charge = { body = 0.33, pitch = 24, side = 0.08, foe = 0.30, swing = 14, time = 0.6, lens = 44, tilt = 6, windup = { body = 0.12, pitch = 28, lens = 76, time = 0.14, hold = 0.5 } },
	release = { body = 0.32, pitch = 32, side = 0.12, foe = 0.50, swing = 30, lens = 54, tilt = 8 },
	high = { body = 0.15, pitch = 50, side = 0.00, foe = 0.40, swing = 0, lens = 60, tilt = 0 },
	fight = { body = 0.095, pitch = 26, side = 0.04, foe = 0.45, swing = 8, time = 0.3, lens = 66, tilt = 5, lag = 10, off = 14 },
	far = { body = 0.032, pitch = 26, side = 0.00, foe = 0.40, swing = 6, time = 0.02, lens = 70, tilt = 6, lag = 30, off = 14 },
	grow = { body = 0.115, pitch = 22, side = 0.04, foe = 0.35, swing = 8, time = 1.3, lens = 64, tilt = 3, lag = 10, off = 13 },
}

local SWAP_TIME = 1.8 -- seconds to glide from one fighter to the other
local SMOOTH_POS = 0.16 -- seconds; lower = tighter follow
local SMOOTH_SHOT = 0.55 -- seconds; blend between shots
local YAW_SPEED = math.rad(110) -- max turn around the hero per second
local MAX_LAG = 5 -- studs the hero may run ahead of the camera at normal speed
local MAX_SPEED = 400 -- studs per second; a blitz becomes a fast slide, not a jump
local LOOK_SPEED = math.rad(400) -- fastest swing of the view per second
local MAX_OFF = math.rad(13) -- hero never further than this from the picture centre

-- Ways around a wall: degrees sideways and degrees higher, the smallest change first.
-- Upright pictures go over the wall first: from the side both fighters do not fit.
local function listWays(perStep)
	local ways = {}
	for _, around in { 0, 25, -25, 50, -50, 75, -75, 100, -100 } do
		for _, over in { 0, 12, 25, 38, 50 } do
			table.insert(ways, { math.rad(around), math.rad(over), math.abs(around) / perStep + over / 12 })
		end
	end
	table.sort(ways, function(a, b)
		return a[3] < b[3]
	end)
	return ways
end
local WAYS, WAYS_TALL = listWays(25), listWays(6)

local DEFAULT = { lag = MAX_LAG, off = math.deg(MAX_OFF), lens = FightCamera.FOV, tilt = 0, side = 0, foe = 0.35, swing = 0, pitch = 24, body = 0.22 }

local function ease(dt, time)
	return 1 - math.exp(-dt / time)
end

local function yawTo(a, b, fallback)
	local d = b - a
	if Vector2.new(d.X, d.Z).Magnitude < 2 then
		return fallback
	end
	return math.atan2(-d.X, -d.Z)
end

function FightCamera.new(hero, foe, bodyHeight, aspect)
	local tall = (aspect or 16 / 9) < 1
	local shots = tall and FightCamera.SHOTS_TALL or FightCamera.SHOTS
	return setmetatable({
		height = bodyHeight or 5,
		focus = hero,
		target = foe,
		seen = foe,
		yaw = yawTo(hero, foe, 0),
		swing = 0,
		fit = 1,
		slip = 0,
		slipHero = Vector3.zero,
		slipFoe = Vector3.zero,
		walls = nil, -- set to RaycastParams (Include, folders with standing walls and big fallen stones) to keep the camera out of walls
		ways = tall and WAYS_TALL or WAYS,
		way = WAYS[1],
		wayAge = 0,
		around = 0,
		over = 0,
		reach = 1,
		lead = Vector3.zero,
		tall = tall,
		aspect = aspect or 16 / 9,
		fov = shots.follow.lens,
		halfY = 0,
		halfX = 0,
		current = nil,
		age = 0,
		lean = 1,
		tilt = 0,
		hits = {},
		shots = shots,
		shot = FightCamera.whole(shots.follow),
	}, FightCamera)
end

-- a shot with every value filled in
function FightCamera.whole(shot)
	local all = {}
	for name, value in DEFAULT do
		all[name] = shot[name] or value
	end
	return all
end

-- Launch: the lens opens at once, holds, and closes again. Near and far shrink together, the camera does not move.
function FightCamera:kick(degrees, hold, back)
	self.open = { age = 0, size = degrees or 12, hold = hold or 0.22, back = back or 0.35 }
end

-- Jump to another shot in one picture. Only while an explosion or impact frame hides it.
function FightCamera:snap(hero, foe, shot)
	self.focus, self.target, self.seen, self.slip = hero, foe, foe, 0
	self.shot = FightCamera.whole(shot)
	self.current, self.age, self.fit, self.look, self.stand = shot, 0, 1, nil, nil
	self.yaw = yawTo(hero, foe, self.yaw) + math.rad(self.shot.swing)
	self.swing = math.rad(self.shot.swing)
end

-- Hero is thrown at the lens: the camera jumps to the landing place, low, and looks back at the opponent.
-- Call it when the explosion ends. The camera stands still until snap() (use shots.far right after the impact frames).
-- landing = body centre at the contact. far = distance behind it in body heights, side = share of that distance.
function FightCamera:catch(landing, foe, far, side)
	local flat = (landing - foe) * Vector3.new(1, 0, 1)
	flat = flat.Magnitude > 1 and flat.Unit or Vector3.zAxis
	local away = flat + flat:Cross(Vector3.yAxis) * (side or 0.22)
	local dist = (far or 4.5) * self.height
	if self.walls then
		local block = workspace:Spherecast(landing, 0.8, away * dist, self.walls)
		if block then dist = math.max(block.Distance - 1, 2.5 * self.height) end
	end
	local position = landing + away * dist + Vector3.new(0, 0.35 * self.height, 0)
	local lens = if self.tall then 80 else 75
	-- landing place in the lower part, opponent above it, both whole
	local low, top = (landing - position).Unit, (foe - position).Unit
	self.stand = CFrame.lookAt(position, position + (low + top).Unit + Vector3.new(0, 0.06, 0)) * CFrame.Angles(0, 0, math.rad(4 * self.lean))
	self.standLens = lens
end

-- After a hit: the view tips down in one picture and comes back slowly.
function FightCamera:nod(degrees)
	self.dip = (self.dip or 0) + math.rad(degrees or 6)
end

-- Keep both fighters in the picture: shift the view, and back off when they do not fit. The hero always wins.
function FightCamera:frame(dt, position, hero, aim)
	local view = CFrame.lookAt(position, hero)
	local foe = view:PointToObjectSpace(self.seen)
	local base = view:VectorToObjectSpace(aim)
	local flat = math.max(math.sqrt(foe.X * foe.X + foe.Z * foe.Z), 1)
	local heroDist = (hero - position).Magnitude
	local need = 0

	local function axis(half, size, foeAngle, want, centred)
		local heroPad = math.atan(size / heroDist)
		local foePad = math.atan(size / flat)
		local low = math.min(-heroPad, foeAngle - foePad)
		local top = math.max(heroPad, foeAngle + foePad)
		need = math.max(need, (top - low) / (2 * half * 0.94))
		local inside = math.max(half - heroPad, 0)
		if centred then
			want = (low + top) / 2
		elseif top - low > 2 * half then
			want = foeAngle
		else
			want = math.clamp(want, top - half, low + half)
		end
		return math.clamp(want, -inside, inside)
	end

	local x = axis(self.halfX, self.height * 0.55, math.atan2(foe.X, -foe.Z), math.atan2(base.X, -base.Z), self.tall)
	local y = axis(self.halfY, self.height * 0.5, math.atan2(foe.Y, flat), math.asin(math.clamp(base.Y, -1, 1)), false)

	local goal = math.clamp(self.fit * need, 1, 1.8)
	self.fit += (goal - self.fit) * ease(dt, if goal > self.fit then 0.15 else 0.7)
	return view:VectorToWorldSpace(Vector3.new(math.sin(x) * math.cos(y), math.sin(y), -math.cos(x) * math.cos(y)))
end

-- Follow the other fighter from now on. Call once, with the NEW hero and foe, then pass them to step() in that order.
function FightCamera:swap(hero, foe)
	self.slip = 1
	self.slipHero = self.focus - hero
	self.slipFoe = self.seen - foe
end

-- A blow lands: short jolt along the view line, away from the hero first, gone after half a second.
function FightCamera:hit(strength)
	table.insert(self.hits, { age = 0, power = math.clamp(strength or 1, 0, 1.5) })
	if #self.hits > 3 then
		table.remove(self.hits, 1)
	end
end

-- Pick the smallest move sideways or up that gives a free line from the hero to the camera.
function FightCamera:avoid(dt, place)
	-- Stones right beside the hero (first 5 studs) do not count, or a hero standing in rubble would block every way.
	local function hit(position, longer, ahead)
		local line = position - self.focus
		return workspace:Spherecast(self.focus + ahead + line.Unit * 5, 0.8, line * longer - line.Unit * 5, self.walls)
	end
	-- A way is free when it is free now and also a moment later, where the hero is running to.
	local function free(way)
		local position = place(way[1], way[2])
		return not hit(position, 1.15, Vector3.zero) and not hit(position, 1, self.lead)
	end
	self.wayAge += dt
	if self.wayAge > 0.6 or not free(self.way) then
		for _, way in self.ways do
			if free(way) then
				if way ~= self.way then
					self.way, self.wayAge = way, 0
				end
				break
			end
		end
	end
	self.around += (self.way[1] - self.around) * ease(dt, 0.25)
	self.over += (self.way[2] - self.over) * ease(dt, 0.25)
	local position = place(self.around, self.over)
	local away = position - self.focus
	local block = hit(position, 1, Vector3.zero)
	-- Going closer is the last resort and stays small: no close-ups.
	local nearest = 1.9 * self.height / (FightCamera.MAX_BODY * 2 * math.tan(self.halfY))
	local reach = block and math.clamp((block.Distance + 4.5) / away.Magnitude, math.min(1, nearest / away.Magnitude), 1) or 1
	self.reach += (reach - self.reach) * ease(dt, if reach < self.reach then 0.06 else 0.5)
	return self.focus + away * self.reach
end

function FightCamera:step(dt, hero, foe, shot)
	if self.stand then -- catch(): completely still
		self.fov = self.standLens
		return self.stand, self.fov
	end
	-- 0. While changing fighters, both points glide from the old to the new one.
	local between = foe - hero
	if self.slip > 0 then
		self.slip = math.max(0, self.slip - dt / SWAP_TIME)
		local left = self.slip * self.slip * (3 - 2 * self.slip)
		hero += self.slipHero * left
		foe += self.slipFoe * left
	end

	-- 1. Follow with a small delay, but never lose the hero.
	local goal = self.focus:Lerp(hero, ease(dt, SMOOTH_POS * (self.shot.lag > MAX_LAG and 1.6 or 1)))
	local lag = hero - goal
	if lag.Magnitude > self.shot.lag then
		goal = hero - lag.Unit * self.shot.lag
	end
	local move = goal - self.focus
	if move.Magnitude > MAX_SPEED * dt then
		move = move.Unit * MAX_SPEED * dt
	end
	self.focus += move
	if dt > 0 then
		local lead = move / dt * 0.3
		if lead.Magnitude > 12 then
			lead = lead.Unit * 12
		end
		self.lead = self.lead:Lerp(lead, ease(dt, 0.1))
	end
	self.target = self.target:Lerp(foe, ease(dt, SMOOTH_POS * 2))
	self.seen = self.seen:Lerp(foe, ease(dt, 0.08))

	-- 2. Blend shot values, so a new shot is a move and not a cut.
	if shot ~= self.current then
		self.current, self.age, self.lean = shot, 0, -self.lean
	end
	self.age += dt
	local windup = shot.windup
	local first = if windup and self.age < windup.hold then windup else shot
	local k = ease(dt, first.time or SMOOTH_SHOT)
	for name in self.shot do
		local value = first[name] or shot[name] or DEFAULT[name]
		self.shot[name] += (value - self.shot[name]) * k
	end
	local s = self.shot
	-- Opponent high in the air: flatter and further back so both stay visible (still above the hero).
	local gap = self.target - self.focus
	local rise = math.deg(math.atan2(gap.Y, math.max(Vector2.new(gap.X, gap.Z).Magnitude, 1)))
	local lift = math.clamp((rise - 20) / 30, 0, 1)
	local pitch = s.pitch + (math.min(s.pitch, 6) - s.pitch) * lift
	local body = math.min(s.body, FightCamera.MAX_BODY) * (1 - 0.3 * lift)
	-- Changing fighters: arc high over the battlefield, above walls up to about 20 studs.
	local arc = 4 * self.slip * (1 - self.slip)
	pitch += 28 * arc
	body = body * (1 - arc) + math.min(body, if self.tall then 0.065 else 0.14) * arc
	local lens = s.lens + math.max((if self.tall then 86 else 76) - s.lens, 0) * arc
	self.halfY = math.rad(lens) / 2
	self.halfX = math.atan(math.tan(self.halfY) * self.aspect)

	-- 3. Stay behind the hero as seen from the opponent, with a limited turning speed.
	-- Close combat: swing to the side, or the hero hides the opponent.
	local near = 1 - math.clamp(((if self.slip > 0 then between else gap) * Vector3.new(1, 0, 1)).Magnitude / 14 - 4 / 14, 0, 1)
	local swing = math.rad(math.max(s.swing, 65 * near))
	-- Upright: turn with less delay, or a circling opponent leaves the narrow picture.
	local face = if self.slip > 0 then yawTo(Vector3.zero, between, self.yaw - self.swing) else yawTo(self.focus, if self.tall then self.seen else self.target, self.yaw - self.swing)
	local want = face + swing
	self.swing = swing
	local turn = (want - self.yaw + math.pi) % (2 * math.pi) - math.pi
	self.yaw += math.clamp(turn * ease(dt, if self.tall then 0.15 else 0.3), -YAW_SPEED * dt, YAW_SPEED * dt)

	-- 4. Distance comes from the wanted body size.
	local dist = self.height / (body * 2 * math.tan(self.halfY))
	if self.open then
		local o = self.open
		o.age += dt
		local left = 1 - math.clamp((o.age - o.hold) / o.back, 0, 1)
		lens += o.size * left * left * (3 - 2 * left)
		self.halfY = math.rad(lens) / 2
		self.halfX = math.atan(math.tan(self.halfY) * self.aspect)
		if left <= 0 then self.open = nil end
	end
	local offset = Vector3.new(s.side, 0, 1).Unit
	local function place(around, over)
		local turned = CFrame.Angles(0, self.yaw + around, 0) * CFrame.Angles(-math.rad(pitch) - over, 0, 0)
		return self.focus + turned:VectorToWorldSpace(offset) * dist * self.fit
	end
	local position = if self.walls then self:avoid(dt, place) else place(0, 0)

	-- 5. Aim between the fighters, but keep the hero near the centre.
	local toHero = (hero - position).Unit
	local aim = (self.focus:Lerp(self.target, s.foe) - position).Unit
	local angle = math.acos(math.clamp(toHero:Dot(aim), -1, 1))
	local most = math.rad(s.off)
	if angle > most then
		local axis = toHero:Cross(aim)
		if axis.Magnitude > 1e-4 then
			aim = CFrame.fromAxisAngle(axis.Unit, most):VectorToWorldSpace(toHero)
		end
	end
	aim = self:frame(dt, position, hero, aim)

	-- 6. Limit how fast the view swings.
	if self.look then
		local turned = math.acos(math.clamp(self.look:Dot(aim), -1, 1))
		local axis = self.look:Cross(aim)
		if turned > LOOK_SPEED * dt and axis.Magnitude > 1e-4 then
			aim = CFrame.fromAxisAngle(axis.Unit, LOOK_SPEED * dt):VectorToWorldSpace(self.look)
		end
	end
	self.look = aim

	-- 7. Tilt, and the jolt of each blow.
	self.tilt += (s.tilt * self.lean - self.tilt) * ease(dt, 0.35)
	local push, roll = 0, self.tilt
	for i = #self.hits, 1, -1 do
		local h = self.hits[i]
		h.age += dt
		if h.age > 0.5 then
			table.remove(self.hits, i)
		else
			local wave = h.power * math.exp(-8 * h.age) * math.sin(20 * h.age)
			push += 0.21 * wave
			roll += 4.5 * wave * self.lean
		end
	end
	-- Level and calm while changing fighters, or the tilt cuts them off at the edges.
	local calm = 1 - math.min(1, 1.5 * arc)
	push, roll = push * calm, roll * calm
	self.fov = lens
	local dip = self.dip or 0
	self.dip = dip * math.exp(-dt / 0.45)
	position -= aim * (hero - position).Magnitude * push
	return CFrame.lookAt(position, position + aim) * CFrame.Angles(-dip, 0, math.rad(roll)), self.fov
end

return FightCamera
