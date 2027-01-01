--!nocheck
-- Read bones, parts, pivot and grip points of an R15 character for rig_character.py.
-- Run it in Studio in Edit mode with execute_luau (datamodel_type "Edit") and save the returned text as rig.json.
-- MODEL: path of the character below Workspace. Leave it empty to use the selected model.
-- Run it on the same copy you export, without moving the copy in between.
local MODEL = ""

local HttpService = game:GetService("HttpService")
local Selection = game:GetService("Selection")

local PARENT = {
	LowerTorso = "HumanoidRootPart", UpperTorso = "LowerTorso", Head = "UpperTorso",
	LeftUpperArm = "UpperTorso", LeftLowerArm = "LeftUpperArm", LeftHand = "LeftLowerArm",
	RightUpperArm = "UpperTorso", RightLowerArm = "RightUpperArm", RightHand = "RightLowerArm",
	LeftUpperLeg = "LowerTorso", LeftLowerLeg = "LeftUpperLeg", LeftFoot = "LeftLowerLeg",
	RightUpperLeg = "LowerTorso", RightLowerLeg = "RightUpperLeg", RightFoot = "RightLowerLeg",
}
-- Only used when a body part has no joint: the attachment that marks its joint.
local MARK = {
	LowerTorso = "RootRigAttachment", UpperTorso = "WaistRigAttachment", Head = "NeckRigAttachment",
	LeftUpperArm = "LeftShoulderRigAttachment", LeftLowerArm = "LeftElbowRigAttachment", LeftHand = "LeftWristRigAttachment",
	RightUpperArm = "RightShoulderRigAttachment", RightLowerArm = "RightElbowRigAttachment", RightHand = "RightWristRigAttachment",
	LeftUpperLeg = "LeftHipRigAttachment", LeftLowerLeg = "LeftKneeRigAttachment", LeftFoot = "LeftAnkleRigAttachment",
	RightUpperLeg = "RightHipRigAttachment", RightLowerLeg = "RightKneeRigAttachment", RightFoot = "RightAnkleRigAttachment",
}

local model = Selection:Get()[1]
if MODEL ~= "" then
	model = workspace
	for _, step in string.split(MODEL, "/") do
		model = model:FindFirstChild(step)
		assert(model, "No such model: " .. MODEL)
	end
end
assert(model and model:IsA("Model"), "Select the character model first")

local pivot = model:GetPivot()
local warnings = {}
local function list(v)
	return { v.X, v.Y, v.Z }
end
local function here(position)
	return list(pivot:PointToObjectSpace(position))
end
local function body(name)
	local part = model:FindFirstChild(name)
	return part and part:IsA("BasePart") and part or nil
end

-- Joints. Newer rigs use AnimationConstraint, older ones Motor6D. Both know Part0, Part1 and C0.
local place = {}
for _, joint in model:GetDescendants() do
	if (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint")) and joint.Part0 and joint.Part1 then
		local child = joint.Part1
		if child.Parent == model and PARENT[child.Name] == joint.Part0.Name then
			place[child.Name] = (joint.Part0.CFrame * joint.C0).Position
		end
	end
end

local bones = {}
local root = assert(body("HumanoidRootPart"), "No HumanoidRootPart")
bones.HumanoidRootPart = { part = here(root.Position), joint = here(root.Position) }
for name, parent in PARENT do
	local part = assert(body(name), "Not a full R15 character, missing " .. name)
	if not place[name] then
		local mark = assert(part:FindFirstChild(MARK[name]), "No joint and no attachment for " .. name)
		place[name] = mark.WorldPosition
		table.insert(warnings, name .. ": joint read from " .. MARK[name])
	end
	bones[name] = { part = here(part.Position), joint = here(place[name]), parent = parent }
end

-- The body part that a worn part or a held weapon hangs on.
local function boneOf(part)
	if part.Parent == model and bones[part.Name] then
		return part.Name
	end
	for _, other in part:GetConnectedParts(true) do
		if other.Parent == model and PARENT[other.Name] then
			-- several body parts are connected through the joints: take the one with a direct weld
			for _, w in model:GetDescendants() do
				if (w:IsA("Weld") or w:IsA("WeldConstraint") or w:IsA("ManualWeld") or w:IsA("RigidConstraint")) then
					local a, b
					if w:IsA("RigidConstraint") then
						a, b = w.Attachment0 and w.Attachment0.Parent, w.Attachment1 and w.Attachment1.Parent
					else
						a, b = w.Part0, w.Part1
					end
					if a == part and b == other or b == part and a == other then
						return other.Name
					end
				end
			end
		end
	end
	for _, own in part:GetChildren() do -- same attachment name on part and body
		if own:IsA("Attachment") then
			for name in PARENT do
				if body(name):FindFirstChild(own.Name) then
					return name
				end
			end
		end
	end
	if part:FindFirstAncestorWhichIsA("Tool") then
		return "RightHand"
	end
	return nil
end

local parts, grips, used, colours = {}, {}, {}, {}
local ground = math.huge
for _, part in model:GetDescendants() do
	if part:IsA("BasePart") and part.Transparency < 1 and part ~= root then
		local label = part.Name
		if label == "Handle" or part.Parent ~= model then
			local owner = part:FindFirstAncestorWhichIsA("Accoutrement") or part:FindFirstAncestorWhichIsA("Tool")
			label = owner and (label == "Handle" and owner.Name or owner.Name .. "_" .. label) or label
		end
		used[label] = (used[label] or 0) + 1
		if used[label] > 1 then
			label ..= "_" .. used[label]
		end
		local bone = boneOf(part)
		if not bone then
			bone = "UpperTorso"
			table.insert(warnings, label .. ": no weld found, UpperTorso is a guess")
		end
		if part:FindFirstChildWhichIsA("WrapLayer") then
			table.insert(warnings, label .. ": layered clothing, the exported shape can differ from size")
		end
		local cf = pivot:ToObjectSpace(part.CFrame)
		table.insert(parts, { label = label, bone = bone, cf = { cf:GetComponents() }, size = list(part.Size) })
		if bones[part.Name] and part.Parent == model then
			colours[part.Name] = { math.round(part.Color.R * 255), math.round(part.Color.G * 255), math.round(part.Color.B * 255) }
		end
		local tool = part:FindFirstAncestorWhichIsA("Tool")
		if tool and part.Name == "Handle" then
			grips[label] = { bone = bone, point = here((part.CFrame * tool.Grip).Position) }
		end
		for x = -1, 1, 2 do
			for y = -1, 1, 2 do
				for z = -1, 1, 2 do
					local corner = part.CFrame * (part.Size / 2 * Vector3.new(x, y, z))
					ground = math.min(ground, pivot:PointToObjectSpace(corner).Y)
				end
			end
		end
	end
end

return HttpService:JSONEncode({
	model = model.Name,
	ground_y = ground,
	pivot = { pivot:GetComponents() },
	bones = bones,
	parts = parts,
	grips = next(grips) and grips or nil,
	colours = colours,
	warnings = warnings,
})
