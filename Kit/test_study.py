"""Offline reader, timing and owner scope checks."""
import contextlib
import io
import unittest
from urllib.parse import urlparse, parse_qs

import study


class Library(unittest.TestCase):
    def setUp(self):
        self.rows = study.records()
        self.by_name = {r['key']: r for r in self.rows}

    def test_sources_include_all_five_playlist_entries_and_the_separate_cinderella(self):
        ids = {parse_qs(urlparse(r['url']).query)['v'][0] for r in self.rows if 'youtube.com/' in r['url']}
        self.assertEqual(ids, set('7VSvU7R7Tto QoCJfd2RDY0 p23BP0caz_U qNvXPVo-VkQ X47qsnRk6-E '
                                  'mKVHhzm-r3A 9IkRE7miK3I 9VD7rcbDk10 MlppPR5U1ZU 3DLzEsYbnD4 '
                                  'xgbGysAD3q0 KTdQw6FfOjo MwOqmQNOm-k Vkd4tUp6HGI TdWmqIrvYL4 IdKK4BsjhrQ'.split()))
        self.assertEqual(len(self.by_name), 17)
        self.assertEqual(len(self.rows), 17)
        self.assertIn('Dhk9qCLhj64', self.by_name['reel']['url'])
        self.assertEqual(len([r for r in self.rows if 'PLL7ItQyB9Zsg' in r.get('playlist', '')]), 5)

    def test_observations_are_ordered_and_tracks_are_bound_to_visible_evidence(self):
        for r in self.rows:
            with self.subTest(clip=r['key']):
                times = [s for s, line in r['frames'] if line.strip()]
                self.assertEqual(times, sorted(set(times)))
                self.assertGreaterEqual(len(times), 5)
                self.assertTrue(set(r['try']).issubset(study.PASSES))
                self.assertEqual('keyframe' in r['try'], 'tracks' in r)
                tracks = r.get('tracks', [])
                self.assertEqual([a[0] for a in tracks], sorted({a[0] for a in tracks}))
                for t, a, b, w in tracks:
                    self.assertIn(t, times)
                    self.assertTrue(all(x.strip() for x in (a, b, w)))

    def test_no_scope_leakage_even_when_searching(self):
        for role, passes in study.ROLES.items():
            rows = list(study.select(role))
            self.assertTrue(rows)
            for r in rows:
                self.assertTrue(set(r['try']).issubset(passes))
                if 'keyframe' not in passes:
                    self.assertNotIn('tracks', r)
                if 'vfx' not in passes:
                    self.assertNotIn(r['key'], ('matrix', 'ronova'))
                if 'camera' not in passes:
                    self.assertNotEqual(r['key'], 'bait')
        for name in ('ronova', 'matrix'):
            self.assertEqual(set(self.by_name[name]['try']), {'vfx'})
        self.assertEqual(set(self.by_name['bait']['try']), {'camera'})
        self.assertFalse(list(study.select('animator', 'X47qsnRk6-E')))
        self.assertTrue(list(study.select('camera', '1:06.23')))
        self.assertEqual(study.clock(59.999), '1:00')

    def test_priority_steps_cover_four_seconds_and_match_key_events(self):
        r = self.by_name['slash']
        s = r['stepped']
        self.assertEqual((r['start'], r['end']), (49, 53))
        self.assertEqual(s['count'], 240)
        self.assertTrue(49 <= s['start'] < 49.017 and s['end'] < 53 <= s['after'])
        self.assertAlmostEqual((s['end'] - s['start']) / 239, 1 / 60, places=5)
        events = list(study.groups(r))
        self.assertEqual([i for lo, hi, *_ in events for i in range(lo, hi + 1)], list(range(1, 241)))
        self.assertIn('0:51.34', [study.clock(x) for _, _, x, _, _ in events])
        self.assertIn('0:52.02', [study.clock(x) for _, _, x, _, _ in events])
        self.assertIn('0:52.99', [study.clock(x) for _, _, _, x, _ in events])

    def test_cli_exposes_stepped_pass_and_distinct_tracks(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            study.show('animator', '7VSvU7R7Tto', True)
        for fragment in ['A ·', 'B or target ·', 'Weapon or source ·', '240 player steps', '141–141', '238–240']:
            self.assertIn(fragment, out.getvalue())
        for fragment in ['Try · VFX', 'Try · SOUND', 'Try · RENDER']:
            self.assertNotIn(fragment, out.getvalue())

    def test_offline_reader_matches_the_data(self):
        page = (study.BOOK / 'Frame analysis.html').read_text(encoding='utf8')
        self.assertEqual(page, study.reader_text())
        self.assertNotIn('/* DATA */[]', page)
        for code in ['<iframe', '<script src=', 'fetch(', 'innerHTML', '<video', '<audio', 'http://localhost']:
            self.assertNotIn(code, page)
        self.assertIn("default-src 'none'", page)


if __name__ == '__main__':
    unittest.main()
