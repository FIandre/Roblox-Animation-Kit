-- ActionPoses: key poses for fast flying fights, any R15 avatar with AnimationConstraint or Motor6D joints.
-- Angles in degrees (x, y, z) per joint, named after the part the joint moves.
-- x+ = arm or leg forward, elbow x+ and knee x- = bend, right arm out = z+, left arm out = z-, x- on root or waist = lean forward.
-- local rig = Poses.rig(model); rig:set("fly"); each PreSimulation: rig:step(dt)
local P = {}
local N = {
	root = "LowerTorso", waist = "UpperTorso", neck = "Head",
	ra = "RightUpperArm", re = "RightLowerArm", rw = "RightHand", la = "LeftUpperArm", le = "LeftLowerArm", lw = "LeftHand",
	rl = "RightUpperLeg", rk = "RightLowerLeg", rf = "RightFoot", ll = "LeftUpperLeg", lk = "LeftLowerLeg", lf = "LeftFoot",
}
P.POSES = {
	stand = { ra = { 4, 0, 8 }, la = { 4, 0, -8 }, re = { 12, 0, 0 }, le = { 12, 0, 0 } },
	hover = { root = { -6, 0, 0 }, waist = { 4, 0, 0 }, neck = { 4, 0, 0 }, ra = { -8, 0, 32 }, re = { 22, 0, 0 }, la = { -8, 0, -32 }, le = { 22, 0, 0 }, rl = { 16, 0, 2 }, rk = { -30, 0, 0 }, rf = { -28, 0, 0 }, ll = { -4, 0, -2 }, lk = { -14, 0, 0 }, lf = { -30, 0, 0 } },
	fly = { root = { -64, 0, 0 }, waist = { -6, 0, 0 }, neck = { 48, 0, 0 }, ra = { -38, 0, 22 }, re = { 10, 0, 0 }, la = { -38, 0, -22 }, le = { 10, 0, 0 }, rl = { -4, 0, 2 }, rk = { -8, 0, 0 }, rf = { -40, 0, 0 }, ll = { 14, 0, -2 }, lk = { -34, 0, 0 }, lf = { -40, 0, 0 } },
	ram = { root = { -66, 0, 0 }, waist = { -4, 14, 0 }, neck = { 46, -8, 0 }, ra = { 168, 0, 6 }, re = { 4, 0, 0 }, la = { -34, 0, -26 }, le = { 20, 0, 0 }, rl = { -6, 0, 2 }, rk = { -6, 0, 0 }, rf = { -40, 0, 0 }, ll = { 20, 0, -2 }, lk = { -46, 0, 0 }, lf = { -40, 0, 0 } },
	dive = { root = { -30, 0, 0 }, waist = { 10, -24, 0 }, neck = { 14, 10, 0 }, ra = { -60, 0, 44 }, re = { 40, 0, 0 }, la = { 60, 0, -40 }, le = { 30, 0, 0 }, rl = { 78, 0, 0 }, rk = { -6, 0, 0 }, rf = { -20, 0, 0 }, ll = { 30, 0, -2 }, lk = { -96, 0, 0 }, lf = { -30, 0, 0 } },
	crouch = { ground = true, root = { -34, 0, 0 }, waist = { -18, 0, 0 }, neck = { 40, 0, 0 }, ra = { 62, 0, 14 }, re = { 14, 0, 0 }, la = { -52, 0, -44 }, le = { 26, 0, 0 }, rl = { 92, 0, 8 }, rk = { -104, 0, 0 }, rf = { 30, 0, 0 }, ll = { 34, 0, -8 }, lk = { -84, 0, 0 }, lf = { 20, 0, 0 } },
	skid = { ground = true, root = { -22, 18, 0 }, waist = { -26, 10, 0 }, neck = { 38, -14, 0 }, ra = { 70, 0, 10 }, re = { 8, 0, 0 }, la = { -64, 0, -58 }, le = { 24, 0, 0 }, rl = { 74, 0, 14 }, rk = { -92, 0, 0 }, rf = { 30, 0, 0 }, ll = { -8, 0, -22 }, lk = { -44, 0, 0 }, lf = { 30, 0, 0 } },
	kneel = { ground = true, root = { -8, 0, 0 }, waist = { -26, 0, 0 }, neck = { 16, 0, 0 }, ra = { 40, 0, 6 }, re = { 34, 0, 0 }, la = { 26, 0, -8 }, le = { 40, 0, 0 }, rl = { 88, 0, 4 }, rk = { -92, 0, 0 }, rf = { 4, 0, 0 }, ll = { 4, 0, -4 }, lk = { -94, 0, 0 }, lf = { -30, 0, 0 } },
	flung = { root = { 38, 0, 0 }, waist = { -34, 0, 0 }, neck = { -22, 0, 0 }, ra = { 84, 0, 26 }, re = { 14, 0, 0 }, la = { 84, 0, -26 }, le = { 14, 0, 0 }, rl = { 62, 0, 6 }, rk = { -26, 0, 0 }, rf = { -30, 0, 0 }, ll = { 46, 0, -6 }, lk = { -14, 0, 0 }, lf = { -30, 0, 0 } },
	down = { ground = true, root = { 78, 0, 0 }, waist = { -8, 0, 0 }, neck = { -14, 0, 0 }, ra = { 20, 0, 62 }, re = { 16, 0, 0 }, la = { 20, 0, -62 }, le = { 16, 0, 0 }, rl = { 12, 0, 8 }, rk = { -24, 0, 0 }, ll = { 2, 0, -8 }, lk = { -6, 0, 0 } },
	grab = { root = { 4, 0, 0 }, waist = { 6, -16, 0 }, neck = { 8, 14, 0 }, ra = { 128, 0, 26 }, re = { 16, 0, 0 }, rw = { 30, 0, 0 }, la = { -22, 0, -40 }, le = { 34, 0, 0 }, rl = { 22, 0, 2 }, rk = { -44, 0, 0 }, rf = { -30, 0, 0 }, ll = { -6, 0, -2 }, lk = { -12, 0, 0 }, lf = { -34, 0, 0 } },
	throw = { root = { -34, 0, 0 }, waist = { -26, 34, 0 }, neck = { 30, -26, 0 }, ra = { 88, 0, -18 }, re = { 4, 0, 0 }, la = { -48, 0, -34 }, le = { 30, 0, 0 }, rl = { -14, 0, 4 }, rk = { -20, 0, 0 }, rf = { -40, 0, 0 }, ll = { 44, 0, -2 }, lk = { -60, 0, 0 }, lf = { -30, 0, 0 } },
	cast = { root = { -4, 0, 0 }, waist = { -4, 22, 0 }, neck = { 2, -18, 0 }, ra = { 84, 0, 4 }, re = { 6, 0, 0 }, rw = { -52, 0, 0 }, la = { -26, 0, -36 }, le = { 30, 0, 0 }, rl = { 12, 0, 2 }, rk = { -26, 0, 0 }, rf = { -30, 0, 0 }, ll = { -6, 0, -2 }, lk = { -10, 0, 0 }, lf = { -30, 0, 0 } },
	charge = { root = { 8, 0, 0 }, waist = { 10, 0, 0 }, neck = { 14, 0, 0 }, ra = { 158, 0, 14 }, re = { 10, 0, 0 }, rw = { -70, 0, 0 }, la = { 120, 0, -52 }, le = { 18, 0, 0 }, rl = { 18, 0, 2 }, rk = { -36, 0, 0 }, rf = { -30, 0, 0 }, ll = { -8, 0, -2 }, lk = { -12, 0, 0 }, lf = { -30, 0, 0 } },
	brace = { root = { 10, 0, 0 }, waist = { -12, 0, 0 }, neck = { 4, 0, 0 }, ra = { 78, 0, -14 }, re = { 34, 0, 0 }, rw = { -10, 0, 0 }, la = { 82, 0, 16 }, le = { 34, 0, 0 }, rl = { 30, 0, 2 }, rk = { -44, 0, 0 }, rf = { -20, 0, 0 }, ll = { 4, 0, -2 }, lk = { -24, 0, 0 }, lf = { -30, 0, 0 } },
}

local Rig = {}
Rig.__index = Rig
-- soft = share of the leg angles that is used (long dress: 0.45)
function P.rig(model, soft)
	local joints = {}
	for _, d in model:GetDescendants() do
		if d:IsA("AnimationConstraint") then joints[d.Attachment1.Parent.Name] = d
		elseif d:IsA("Motor6D") and d.Part1 then joints[d.Part1.Name] = d end
	end
	return setmetatable({ joints = joints, now = {}, name = "stand", time = 0.1, soft = soft or 1, age = 0 }, Rig)
end
function Rig:set(name, time)
	if self.name ~= name then self.name, self.age = name, 0 end
	self.time = time or 0.09
end
function Rig:step(dt, clock)
	local pose = P.POSES[self.name]
	self.age += dt
	local k = 1 - math.exp(-dt / (self.time * 0.5))
	local sway = math.sin((clock or 0) * 3.1) * (pose.ground and 0.8 or 2.4)
	for short, part in N do
		local a = pose[short] or { 0, 0, 0 }
		local leg = (short == "rl" or short == "ll" or short == "rk" or short == "lk") and self.soft or 1
		local add = (short == "ra" or short == "la" or short == "waist") and sway or 0
		local goal = CFrame.Angles(math.rad(a[1] * leg + add), math.rad(a[2]), math.rad(a[3] * leg))
		self.now[part] = (self.now[part] or CFrame.identity):Lerp(goal, k)
		if self.joints[part] then self.joints[part].Transform = self.now[part] end
	end
end
function Rig:grounded() return P.POSES[self.name].ground or self.name == "stand" end
return P
