"""Adds the fast-fight tools to a COPY of a Roblox place file (.rbxlx). The original is only read.

    python install.py "in.rbxlx" "out.rbxlx"

Puts FightCamera, ActionFX, ActionPoses, ActionAssets and FightAssets/RockPack into ReplicatedStorage,
the test fight BlitzTest (switched off) into StarterPlayerScripts, and turns player spawning off.
Afterwards open the copy in Studio and run stage.luau once (cast and staff).
"""
import json, os, re, sys, uuid
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, dst = map(os.path.abspath, sys.argv[1:3])
if not src.lower().endswith(".rbxlx"):
    sys.exit("This works with .rbxlx only. In Studio save the place as .rbxlx first.")
assert src != dst, "give a new file name for the copy"
assert not os.path.exists(dst), "the copy exists already: " + dst

ref = lambda: "RBX" + uuid.uuid4().hex.upper()
vec = lambda n, v: f'<Vector3 name="{n}"><X>{v[0]}</X><Y>{v[1]}</Y><Z>{v[2]}</Z></Vector3>'
item = lambda cls, name, props="", kids="": f'<Item class="{cls}" referent="{ref()}"><Properties><string name="Name">{escape(name)}</string>{props}</Properties>{kids}</Item>\n'

def script(cls, name, path, extra=""):
    text = open(path, encoding="utf8").read()
    assert "]]>" not in text
    return item(cls, name, f'{extra}<ProtectedString name="Source"><![CDATA[{text}]]></ProtectedString>')

def mesh(row):
    name, uri, native, size, _ = row
    return item("MeshPart", name, f'<bool name="Anchored">true</bool><bool name="CanCollide">false</bool><Content name="MeshContent"><uri>{uri}</uri></Content>' + vec("InitialSize", native) + vec("size", size))

meshes = json.load(open(os.path.join(HERE, "meshes.json")))
shared = "".join(script("ModuleScript", n, p) for n, p in (
    ("FightCamera", os.path.join(HERE, "FightCamera.luau")),
    ("ActionFX", os.path.join(HERE, "ActionFX.luau")),
    ("ActionPoses", os.path.join(HERE, "ActionPoses.luau"))))
shared += item("Folder", "ActionAssets", kids="".join(map(mesh, meshes["ActionAssets"])))
shared += item("Folder", "FightAssets", kids=item("Folder", "RockPack", kids="".join(map(mesh, meshes["RockPack"]))))
test = script("LocalScript", "BlitzTest", os.path.join(HERE, "BlitzTest.luau"), '<bool name="Disabled">true</bool>')

place = open(src, encoding="utf8", newline="").read()
assert '<string name="Name">ActionFX</string>' not in place, "the tools are already in this place"

def into(text, cls, new):
    m = list(re.finditer(rf'<Item class="{cls}" referent="[^"]*">\s*<Properties>.*?</Properties>', text, re.S))
    assert len(m) == 1, (cls, len(m))
    return text[:m[0].end()] + "\n" + new + text[m[0].end():]

place = into(place, "ReplicatedStorage", shared)
place = into(place, "StarterPlayerScripts", test)
place, n = re.subn(r'<bool name="CharacterAutoLoads">true</bool>', '<bool name="CharacterAutoLoads">false</bool>', place)
with open(dst, "w", encoding="utf8", newline="") as f:
    f.write(place)
print("written", dst, len(place), "spawning switched off" if n else "spawning was off already")
