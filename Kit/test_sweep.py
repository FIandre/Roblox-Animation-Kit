"""Checks on the actual 3D coordinates, with no renderer or driver required."""
import math
import unittest

from sweep import Blade, mesh, tube, sample_track, estimate_steps, adaptive_track


class SpatialSweep(unittest.TestCase):
    def setUp(self):
        self.track = [Blade(i / 100, (i/10, .3 * i, 1), (i/10 + math.cos(i*.2), i*.3, 1 + math.sin(i*.2)))
                      for i in range(21)]

    def test_both_ends_stay_at_their_world_samples(self):
        old = mesh(self.track, .14, .20, inner=0)
        new = mesh(self.track, .19, .20, inner=0)
        self.assertEqual(old.vertices, new.vertices[:len(old.vertices)])
        self.assertEqual(new.vertices[-1], self.track[19].tip)
        self.assertIn(self.track[19].grip, new.vertices)
        self.assertLess(new.energy[2], old.energy[2])
        self.assertEqual(len(new.vertices), len(new.energy))
        self.assertTrue(all(0 <= e <= 1 for e in new.energy))

    def test_holds_release_and_expiry(self):
        held = [Blade(t, (0, 0, 1), (1, 0, 1)) for t in (0, .1, .2)]
        self.assertFalse(mesh(held, .2, .3).faces)
        self.assertFalse(tube(held, .2, .3, .02).faces)
        self.assertFalse(mesh(self.track, .32, .1).faces)
        self.assertTrue(tube(self.track, .32, .24, .025).faces)
        self.assertFalse(tube(self.track, .5, .24, .025).faces)

    def test_no_stitch_between_cuts_jumps_or_missing_time(self):
        lead = self.track[:3]
        for more, options in [
            ([b._replace(section='new') for b in self.track[3:6]], {}),
            ([b._replace(time=b.time+.15) for b in self.track[3:6]], {'max_gap': .025}),
            ([b._replace(grip=(30+b.time,3,1), tip=(31+b.time,3,2)) for b in self.track[3:6]], {'max_jump':1})]:
            for func, args in [(mesh, ()), (tube, (.025,))]:
                a=func(lead, .25, .32, *args, **options)
                b=func(more, .25, .32, *args, **options)
                joined=func(lead+more, .25, .32, *args, **options)
                self.assertGreater(len(a.faces), 0)
                self.assertEqual(len(a.faces)+len(b.faces), len(joined.faces))
                self.assertTrue(all(max(f) < len(a.vertices) or min(f) >= len(a.vertices) for f in joined.faces))

    def test_tube_is_solid_and_can_be_viewed_from_the_side(self):
        strip = tube(self.track, .2, .3, .02, sides=8)
        self.assertEqual(len(strip.vertices), 8*len(self.track))
        for i,b in enumerate(self.track):
            ring=strip.vertices[8*i:8*i+8]
            self.assertTrue(all(abs(math.dist(x,b.tip)-.02)<1e-7 for x in ring))
            self.assertLess(math.dist(tuple(sum(p)/8 for p in zip(*ring)),b.tip),1e-7)
        edges={}
        for f in strip.faces:
            for a,b in zip(f,f[1:]+f[:1]):
                k = tuple(sorted((a,b)))
                edges[k]=edges.get(k,0)+1
        self.assertEqual(set(edges.values()),{2})

    def test_invalid_input_rejected_instead_of_baking_broken_faces(self):
        for rows in [self.track[::-1], [self.track[0]]*2, [Blade(0,(0,0,0),(0,0,0))],
                     [Blade(0,(0,0,1),(0,math.inf,0))]]:
            with self.assertRaises(ValueError):
                mesh(rows, .2, .3)
        with self.assertRaises(ValueError):
            mesh([], .1, 0)
        with self.assertRaises(ValueError):
            tube([], .1, .1, -.01)

    def test_integer_boundaries_and_unequal_substeps(self):
        hits=[]
        def read(f):
            hits.append(f)
            return ((f,0,0),(f,0,1))
        result=sample_track(read, 3, 6, fps=30, steps=[1, 3, 2], section='cast')
        self.assertEqual(len(result),7)
        self.assertEqual(hits,[3,4,4+1/3,4+2/3,5,5.5,6])
        self.assertAlmostEqual(result[-1].time,.2)
        self.assertEqual(result[-1].section, 'cast')
        self.assertGreater(estimate_steps(15),estimate_steps(.05))

    def test_counter_turn_hidden_at_midpoint_gets_more_samples(self):
        calls=[]
        def read(t):
            calls.append(t)
            return ((t,0.,0.),(t,math.sin(4*math.pi*t)*.03,1.))
        track,counts,review=adaptive_track(read,lambda f,p:(p[0]*100,p[1]*100),0,1,30)
        self.assertEqual(len(calls),len(set(calls)))
        self.assertGreaterEqual(counts[0],8)
        self.assertEqual(len(track),counts[0]+1)
        self.assertFalse(review)
        self.assertEqual(track[-1].time,1/30)

    def test_reports_motion_beyond_fit_range(self):
        def read(t):
            return ((t,0,0),(t,t*t,1))
        _,counts,review=adaptive_track(read,lambda f,p:(p[0],p[1]*1e6),0,1,30)
        self.assertEqual(counts,[32])
        self.assertEqual(review,[0])

    def test_surviving_geometry_is_checked_against_later_cameras(self):
        calls=[]
        def read(t):
            calls.append(t)
            return ((t,0,0),(t,t*t,1))
        def edge_on(f,p):
            return p[0]*120, p[2]*120
        def late(f,p):
            return p[0]*120, p[1]*120
        _,coarse,_=adaptive_track(read,edge_on,0,1,30)
        calls.clear()
        track,full,review=adaptive_track(read,edge_on,0,1,30,additional_views=[late])
        self.assertGreater(full[0],coarse[0])
        self.assertFalse(review)
        self.assertEqual(len(calls),len(set(calls)))
        self.assertLessEqual(30/full[0]**2,.5)
        self.assertEqual(len(track),full[0]+1)


if __name__=='__main__':
    unittest.main()
