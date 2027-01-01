"""World-space blade sweeps. Pure Python. Coordinates stay in the source rig's axes and units.

Feed evaluated samples to mesh() for the broad surface and tube() for the tip.
Use seconds for time and lifetime. A changed section breaks the trail at a cut,
teleport or separate swipe. Energy is per vertex. See Studies/Visual review.md.
"""
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple


class Blade(NamedTuple):
    time: float
    grip: tuple
    tip: tuple
    section: str = ''


class Geometry(NamedTuple):
    vertices: list
    faces: list
    energy: list


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def unit(a):
    s = math.hypot(*a)
    return tuple(x/s for x in a) if s>1e-10 else (0., 0., 0.)


def sections(track, now, lifetime, max_gap, max_jump, *, tip_only=False):
    if not (math.isfinite(now) and 0 < lifetime < math.inf and max_jump > 0 and max_gap > 0):
        raise ValueError('Use a finite time and positive lifetime and limits.')
    run, prev = [], None
    for row in track:
        t, grip, tip, tag = row
        if (len(grip) != 3 or len(tip) != 3 or not all(map(math.isfinite, (t, *grip, *tip)))
                or math.dist(grip, tip) < 1e-9 or (prev is not None and t <= prev.time)):
            raise ValueError('Expected ordered times and a nonzero blade with finite XYZ endpoints.')
        if t > now + 1e-9:
            break
        if t < now - lifetime - 1e-9:
            prev = row
            continue
        if prev is not None and (tag != prev.section or t-prev.time > max_gap + 1e-9 or
                                 max(math.dist(prev.tip, tip), math.dist(prev.grip, grip)) > max_jump):
            if len(run) > 1:
                yield run
            run = []
        # Stay at the old position through a hold. Age the existing mark rather
        # than rebuilding it under a motionless edge. The last pose starts a new pass.
        if run and math.dist(tip, run[-1].tip)<1e-8 and (tip_only or math.dist(grip, run[-1].grip)<1e-8):
            if len(run)>1:
                yield run
            run = []
        run.append(row)
        prev = row
    if len(run)>1:
        yield run


def mesh(track, now, lifetime, inner=.15, *, max_gap=math.inf, max_jump=math.inf):
    """Three rails along the blade. A feathered inner cut, body, then tip."""
    if not 0 <= inner < 1:
        raise ValueError('Inner fraction must lie in [0, 1).')
    v, f, e = [], [], []
    for run in sections(track, now, lifetime, max_gap, max_jump):
        for j, row in enumerate(run):
            k = len(v)
            life = min(1., max(0., 1-(now-row.time)/lifetime))
            for frac, amount in [(inner, 0.), (inner+(1-inner)*.60, .53), (1., 1.)]:
                v.append(tuple(row.tip) if frac == 1 else
                         tuple(a+(b-a)*frac for a,b in zip(row.grip, row.tip)))
                e.append(life**1.45 * amount)
            if j:
                for j0 in (k, k+1):
                    # Triangles also work for a twisting, non-planar section.
                    for tri in ((j0-3, j0-2, j0+1), (j0-3, j0+1, j0)):
                        a, b, c = (v[index] for index in tri)
                        if math.hypot(*cross(sub(b, a), sub(c, a))) > 1e-11:
                            f.append(tri)
    return Geometry(v, f, e)


def tube(track, now, lifetime, radius, *, sides=6, max_gap=math.inf, max_jump=math.inf):
    """Capped tip filament with a transported normal, independent of the camera."""
    if not (0 < radius < math.inf and isinstance(sides, int) and 3 <= sides):
        raise ValueError('Use a positive radius and at least three sides.')
    v, f, e = [], [], []
    for run in sections(track, now, lifetime, max_gap, max_jump, tip_only=True):
        base, normal = len(v), (0., 0., 0.)
        for j, row in enumerate(run):
            tangent = unit(sub(run[1].tip, row.tip) if not j else sub(row.tip, run[j-1].tip))
            binormal = unit(cross(tangent, normal))
            if not any(binormal):
                axis = min([(1,0,0), (0,1,0), (0,0,1)], key=lambda vec: abs(sum(x*y for x,y in zip(tangent,vec))))
                binormal = unit(cross(tangent, axis))
            normal = unit(cross(binormal, tangent))
            life = min(1., max(0., 1-(now-row.time)/lifetime))
            for i in range(sides):
                a = math.tau*i/sides
                v.append(tuple(p+radius*(n*math.cos(a)+b*math.sin(a)) for p,n,b in zip(row.tip, normal, binormal)))
                e.append(life**1.3)
                if j:
                    k, m = base+j*sides+i, base+j*sides+(i+1)%sides
                    f.append((k-sides,m-sides,m,k))
        f.extend([tuple(reversed(range(base,base+sides))), tuple(range(len(v)-sides,len(v)))])
    return Geometry(v, f, e)


def sample_track(read, first, last, fps, steps=1, section=''):
    """Sample grip/tip in world coordinates, including both endpoints once."""
    if not (isinstance(first,int) and isinstance(last,int) and last>first and 0<fps<math.inf):
        raise ValueError('Use increasing whole frames and a positive frame rate.')
    counts = [steps]*(last-first) if isinstance(steps,int) else list(steps)
    if len(counts)!=last-first or any(not isinstance(n,int) or n<1 for n in counts):
        raise ValueError('Pass a positive integer or one subdivision count per interval.')
    frames = [i+j/n for i,n in enumerate(counts, first) for j in range(n)]+[float(last)]
    result = []
    for f in frames:
        grip, tip = read(f)
        result.append(Blade(f/fps, tuple(grip), tuple(tip), section))
    return result


def blender_track(scene, grip, tip, first, last, steps=1, section=''):
    """Read animated empties from the active Blender scene without changing its final frame."""
    import bpy
    if scene != bpy.context.scene:
        raise ValueError('Use the active scene for evaluated object coordinates.')
    old = scene.frame_current, scene.frame_subframe
    def read(t):
        scene.frame_set(math.floor(t), subframe=t-math.floor(t))
        deps = bpy.context.evaluated_depsgraph_get()
        return [tuple(obj.evaluated_get(deps).matrix_world.translation) for obj in (grip, tip)]
    try:
        return sample_track(read, first, last, scene.render.fps/scene.render.fps_base, steps, section)
    finally:
        scene.frame_set(old[0], subframe=old[1])


def blender_data(geometry, name='Blade sweep'):
    """Make an unlinked mesh with a point attribute. Link to a new, identity-transform object."""
    import bpy
    data = bpy.data.meshes.new(name)
    data.from_pydata(geometry.vertices, [], geometry.faces)
    data.update()
    a = data.attributes.new(name='energy', type='FLOAT', domain='POINT')
    if geometry.energy:
        a.data.foreach_set('value', geometry.energy)
    return data


@lru_cache(maxsize=1)
def _profile():
    path = Path(__file__).resolve().parent/'Studies'/'sampling.json'
    return json.loads(path.read_text(encoding='utf8'))


def estimate_steps(error_px, tolerance_px=.5):
    """Predict subdivisions from the maximum scaled quarter and midpoint error."""
    if not (0 <= error_px < math.inf and 0 < tolerance_px < math.inf):
        raise ValueError('Use finite screen error and positive tolerance in pixels.')
    profile = _profile()
    for threshold, steps in profile['bands']:
        if error_px / tolerance_px <= threshold:
            return steps
    return profile['max_steps']


def adaptive_track(read, project, first, last, fps, section='', tolerance_px=.5, *, additional_views=()):
    """Select subframes using a fitted policy, then check curvature on the finer path.

    read(frame) -> (grip, tip) in world space. project(frame, xyz) -> screen xy
    in pixels. Freeze each camera pose within an interval to isolate the shape of
    the sweep. For a mark that stays visible as a lens approaches, also pass
    additional_views=[lambda f, p: project(f + 6, p), ...] for its later views.
    Each view reuses the same world samples. Include a second camera when needed.
    Returns a chronological track, counts for each interval and intervals still
    needing review at the cap. Explicitly split cuts and changes of weapon.
    """
    if not (isinstance(first,int) and isinstance(last,int) and last>first and 0<fps<math.inf):
        raise ValueError('Use increasing whole frames and a positive frame rate.')
    counts, flagged = [], []
    views = (project, *additional_views)
    @lru_cache(maxsize=None)
    def get(frame):
        return tuple(tuple(p) for p in read(frame))

    for f in range(first,last):
        def bend(lo, hi):
            a, b, c = get(f+lo), get(f+hi), get(f+(lo+hi)*.5)
            error = 0.
            for start, end, mid in zip(a,b,c):
                line = tuple((x+y)*.5 for x,y in zip(start,end))
                for view in views:
                    predicted, actual = view(f,line), view(f,mid)
                    diff = math.dist(predicted,actual)
                    if not math.isfinite(diff):
                        raise ValueError('Projection must produce finite pixel coordinates.')
                    error = max(error,diff)
            return error
        rough = max(bend(0.,1.),4*bend(0.,.5),4*bend(.5,1.))
        n = estimate_steps(rough,tolerance_px)
        limit = _profile()['max_steps']
        # Four segments can alias a counter-turn. Verify at the eighths before
        # using that small mesh. Retain these samples in the cache if it grows.
        if n==4 and max(bend(i/4,(i+1)/4) for i in range(4)) > .9*tolerance_px:
            n=8
        # On finer paths compare the preceding error to the allowable amount.
        # Smaller counts need more headroom for rapidly changing acceleration.
        while n>4 and max(bend(i/n,(i+2)/n) for i in range(0,n,2)) > (2.4 if n==8 else 3)*tolerance_px:
            if n>=limit:
                flagged.append(f)
                break
            n *= 2
        counts.append(n)
    return sample_track(get,first,last,fps,counts,section), counts, flagged
