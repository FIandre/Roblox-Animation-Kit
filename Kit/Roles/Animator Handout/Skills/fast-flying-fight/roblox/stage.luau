-- stage: run once in Edit mode (command bar or execute_luau) in the copy that install.py wrote.
-- Clones the approved cast out of ServerStorage.NightWardrobe, puts the staff into Frieren's hand
-- and places the test fight. Change only ORIGIN: the point the fight runs over (about 230 studs along its Z axis).
-- Here: the inner town of the Moonrise castle, the only wide open ground there (x -100 to 120, z -200).
-- The forest is closed all round, its crowns reach y 40 to 80, and many trees ignore raycasts.
local ORIGIN = CFrame.new(0, 0, -200) * CFrame.Angles(0, math.pi / 2, 0) -- fight runs along world X, Frieren on the west side
local STAFF = "90197032673431" -- mesh of Frieren's own staff accessory

local wardrobe = game:GetService("ServerStorage"):WaitForChild("NightWardrobe")
local hit = workspace:Raycast(ORIGIN.Position + Vector3.new(0, 300, 0), Vector3.new(0, -900, 0))
ORIGIN = ORIGIN - ORIGIN.Position + Vector3.new(ORIGIN.X, hit and hit.Position.Y or 0, ORIGIN.Z)
workspace:SetAttribute("Origin", ORIGIN)

for i, name in { "Frieren", "femme" } do
	local old = workspace:FindFirstChild(name)
	if old then old:Destroy() end
	local m = wardrobe[name]:Clone()
	local root = m.HumanoidRootPart
	root.Anchored = true
	-- in storage the body parts can lie apart: put every part back on its joint, from the root outwards
	local done, more = { [root] = true }, true
	while more do
		more = false
		for _, j in m:GetDescendants() do
			if j:IsA("AnimationConstraint") then
				local a, b = j.Attachment0.Parent, j.Attachment1.Parent
				if done[a] and not done[b] then
					b.CFrame = a.CFrame * j.Attachment0.CFrame * j.Attachment1.CFrame:Inverse()
					done[b], more = true, true
				end
			end
		end
	end
	if name == "Frieren" then
		for _, a in m:GetChildren() do
			local h = a:IsA("Accessory") and a:FindFirstChild("Handle")
			if h and h:IsA("MeshPart") and h.MeshId:find(STAFF) then
				local staff = Instance.new("Model")
				staff.Name = "Staff"
				for _, w in h:GetDescendants() do
					if w:IsA("JointInstance") or w:IsA("Constraint") or w:IsA("WeldConstraint") then w:Destroy() end
				end
				h.Anchored, h.CanCollide, h.Massless = false, false, true
				h.Parent = staff
				staff.Parent = m
				a:Destroy()
				local grip = Instance.new("Weld")
				grip.Name = "Grip"
				grip.Part0, grip.Part1 = m.RightHand, h
				grip.C0 = CFrame.new(0, -0.12, 0, 0.823136389, 0.567843735, 0, 0, 0, 1, 0.567843735, -0.823136389, 0)
				grip.Parent = h
			end
		end
	end
	m.Parent = workspace
	m:PivotTo(ORIGIN * CFrame.new(i * 12 - 18, 3, 0))
end
-- walls for the camera: many parts of the world ignore raycasts, switch that on in this copy
workspace:SetAttribute("Walls", "Moonrise")
for i, p in workspace.Moonrise:GetDescendants() do
	if p:IsA("BasePart") and not p.CanQuery and p.Transparency < 1 then p.CanQuery = true end
	if i % 8000 == 0 then task.wait() end
end
game:GetService("Players").CharacterAutoLoads = false
workspace.StreamingEnabled = false
game:GetService("StarterPlayer").StarterPlayerScripts.BlitzTest.Enabled = true
return "staged at " .. tostring(ORIGIN.Position)
