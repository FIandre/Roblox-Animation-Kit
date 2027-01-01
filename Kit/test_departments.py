"""Run with python -B -m unittest discover -s Kit -p test_departments.py."""
import contextlib
import io
import json
import math
from pathlib import Path
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

import listen
import reference_match as match
import study


def available_decoder():
    if shutil.which('ffmpeg'):
        return shutil.which('ffmpeg')
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError, OSError):
        return None


class Departments(unittest.TestCase):
    def test_role_boundaries(self):
        self.assertEqual(len(list(study.select('astra'))),16)
        self.assertFalse(list(study.select('astra','xgbGysAD3q0')))
        for row in study.select('astra'):
            self.assertEqual(set(row['comparisons']),set(row['try']))
            self.assertNotIn('tracks',row)
            self.assertTrue(set(row['try']).isdisjoint({'keyframe','camera','animation'}))
        for name in ('animator','camera','director','keyframe','animation'):
            self.assertFalse(any('comparisons' in r for r in study.select(name)))
        for craft in study.ROLES['astra']:
            rows=list(study.select(craft))
            self.assertEqual(len(rows), 16 if craft=='vfx' else 14)
            self.assertTrue(all(set(row['comparisons'])=={craft} for row in rows))

    def test_comparisons_are_time_bound(self):
        examples=list(match.examples(study.select('astra')))
        self.assertEqual(len(examples),95)
        self.assertEqual(len({e.id for e in examples}),len(examples))
        for e in examples:
            c=e.case
            self.assertGreaterEqual(len(c['at']),2)
            self.assertEqual(c['at'],sorted(set(c['at'])))
            self.assertTrue(set(c['at'])<=set(dict(e.source['frames'])))
            self.assertGreater(len(c['check']),60)

    def test_exact_and_fuzzy_lookups(self):
        self.assertTrue(list(study.select('type','thin lettering')))
        for craft in ('render','character','sound','animator','world'):
            self.assertFalse(list(study.select(craft,'thin lettering')))
        self.assertFalse(match.best(study.select('world'),'🪐'))
        self.assertFalse(match.best(study.select('world'),'zzzzzz'))
        self.assertFalse(match.best(study.select('sound','X47qsnRk6-E'),'blast'))
        first=match.best(study.select('vfx'),'sword slashes as she moves')[0]
        self.assertEqual(first.id,('slash','vfx',50.74))
        self.assertIn(51.62,first.case['at'])
        self.assertEqual(match.best(study.select('vfx'),'concentric rings')[0].source['key'],'ronova')
        self.assertEqual(match.best(study.select('world'),'arena radial floor')[0].source['key'],'sword')
        self.assertEqual(match.best(study.select('type'),'white to black flash subtitles')[0].source['key'],'slash')

    def test_benchmark_replay(self):
        m=json.loads((study.BOOK/'match.json').read_text(encoding='utf-8'))
        probes=json.loads((study.BOOK/'probes.json').read_text(encoding='utf-8'))
        correct=top3=0
        for role,key,q in probes:
            hits=match.best(study.select(role),q)
            self.assertTrue(all(item.role==role for item in hits))
            ids=[h.id[0] for h in hits]
            correct+=key in ids[:1]
            top3+=key in ids
        mode='with_examples' if m.get('examples') else 'catalogue'
        self.assertEqual(m['development_probes'][mode],dict(questions=len(probes),first=correct,first_three=top3))
        self.assertGreaterEqual(top3,27)

    def test_private_sound_only_and_type_separate(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            study.suggest('sound','rapid strikes','7VSvU7R7Tto',True)
        answer=out.getvalue()
        self.assertIn('unverified',answer)
        self.assertIn('0:51.34',answer)
        self.assertNotIn('Subtitles flicker',answer)
        with self.assertRaises(SystemExit):
            study.suggest('animator','sword')

    def test_cli(self):
        kit=str(Path(__file__).with_name('kit.py'))
        cmd=[sys.executable,'-X','utf8','-B',kit,'study','render','--find','7VSvU7R7Tto','--match','dark wing','--frames']
        proc=subprocess.run(cmd,check=True,capture_output=True,encoding='utf-8')
        self.assertIn('0:51.62',proc.stdout)
        self.assertNotIn('Try · CAMERA',proc.stdout)
        self.assertNotIn('machine gun',proc.stdout)


class Listen(unittest.TestCase):
    def setUp(self):
        self.work=tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.folder=Path(self.work.name)
        self.path=self.folder/'local clip 7VSvU7R7Tto.wav'
        rng=random.Random(12091)
        self.raw=b''.join(struct.pack('<hh',v,v) for v in
                          (rng.randint(-11000,11000) if 6000<=n<18000 and n%6000<700 else 0
                           for n in range(24000)))
        self.path.write_bytes(listen.audition_bytes(self.raw))

    def test_timing_and_silence(self):
        r=listen.measure(self.raw,start=49)
        self.assertEqual(r['candidate_changes_s'],[49.25,49.50])
        self.assertFalse(r['digital_silence'])
        self.assertEqual(r['mono_change_db'],0)
        quiet=listen.measure(bytes(96000))
        self.assertTrue(quiet['digital_silence'])
        self.assertFalse(quiet['candidate_changes_s'])
        opposite=listen.measure(struct.pack('<hh',11000,-11000)*2400)
        self.assertLess(opposite['mono_change_db'],-70)

    def test_memory_wave(self):
        with wave.open(io.BytesIO(listen.audition_bytes(self.raw)),'rb') as w:
            self.assertEqual(w.getframerate(),24000)
            self.assertEqual(w.getnchannels(),2)
            self.assertEqual(w.readframes(24000),self.raw)

    def test_block_network_and_bad_windows(self):
        for link in ['https://www.youtube.com/watch?v=7VSvU7R7Tto','pipe:1','http://localhost/1.wav','//server/share/test.mp4','no.file']:
            with self.assertRaises(ValueError):
                listen.local(link)
        for start,end in [(-1,1),(4,4),(0,61),(math.nan,1),(0,math.inf),(0,.001)]:
            with self.assertRaises(ValueError):
                listen.source_window(start,end)
        self.assertEqual(listen.matching(self.folder,'7VSvU7R7Tto'),[self.path])
        self.assertFalse(listen.matching(self.folder,'not-found'))
        with self.assertRaises(ValueError):
            listen.decode(self.path,0,1,str(self.folder/'missing.exe'))

    @unittest.skipUnless(available_decoder(),'FFmpeg unavailable')
    def test_real_file_and_short_window(self):
        before=self.path.read_bytes()
        pcm=listen.decode(self.path,.1,.8,available_decoder())
        self.assertEqual(listen.measure(pcm,.1)['candidate_changes_s'],[.25,.5])
        with self.assertRaises(ValueError):
            listen.decode(self.path,0,4,available_decoder())
        self.assertEqual(self.path.read_bytes(),before)
        self.assertEqual(list(self.folder.iterdir()),[self.path])

    @unittest.skipUnless(available_decoder(),'FFmpeg unavailable')
    def test_encoded_audio_and_no_audio_track(self):
        exe=available_decoder()
        out=self.folder/'source.m4a'
        subprocess.run([exe,'-v','error','-nostdin','-i',str(self.path),'-c:a','aac',str(out)],check=True)
        data=listen.measure(listen.decode(out,0,1,exe))
        self.assertTrue(all(any(abs(t-peak)<.03 for t in data['candidate_changes_s']) for peak in [.25,.50]))
        part=listen.measure(listen.decode(out,.1,.8,exe),.1)
        self.assertTrue(all(any(abs(t-peak)<.021 for t in part['candidate_changes_s']) for peak in [.25,.50]))
        with self.assertRaisesRegex(ValueError,'no accessible audio'):
            silent=self.folder/'empty.mp4'
            subprocess.run([exe,'-v','error','-nostdin','-f','lavfi','-i','color=black:size=16x16:duration=1','-c:v','mpeg4','-an',str(silent)],check=True)
            listen.decode(silent,0,.5,exe)


if __name__=='__main__':
    unittest.main()
