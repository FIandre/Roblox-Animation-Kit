"""Tests of kit.py, mainly of the continue button. Run: python Kit/test_kit.py

Works in a temporary copy and never opens a chat or a window."""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CLAUDE = {'CLAUDECODE': '1', 'CLAUDE_CODE_ENTRYPOINT': 'claude-desktop'}
CODEX = {'CODEX_THREAD_ID': 'codex-A'}


class Kit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / 'Film with a long name & spaces, ä'
        roles = self.root / 'Kit' / 'Roles'
        for f in ('kit.py', 'carry.py', 'learn.py', 'listen.py', 'reference_match.py'):
            roles.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE / f, roles.parent / f)
        if (HERE / 'study.py').is_file():
            shutil.copyfile(HERE / 'study.py', roles.parent / 'study.py')
            (roles.parent / 'Studies').mkdir()
            shutil.copyfile(HERE / 'Studies/frames.json', roles.parent / 'Studies/frames.json')
            shutil.copyfile(HERE / 'Studies/match.json', roles.parent / 'Studies/match.json')
            self.addCleanup(sys.modules.pop, 'study', None)
        for role in (HERE / 'Roles').iterdir():  # the guides and the lessons, without the big files
            for f in role.rglob('*'):
                if f.name in ('START HERE.md', 'Plan template.md', 'lessons.json'):
                    to = roles / f.relative_to(HERE / 'Roles')
                    to.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(f, to)
        spec = importlib.util.spec_from_file_location('kit_under_test', roles.parent / 'kit.py')
        self.kit = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(roles.parent))
        self.addCleanup(sys.path.remove, str(roles.parent))
        self.addCleanup(sys.modules.pop, 'carry', None)
        sys.modules.pop('carry', None)
        spec.loader.exec_module(self.kit)
        self.links = []
        self.kit.open_link = lambda address: self.links.append(address) or True
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)

    def run_kit(self, *args, env=CLAUDE):
        clean = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'CODEX_'))}
        out = io.StringIO()
        out.reconfigure = lambda **k: None
        with mock.patch.dict(os.environ, {**clean, **env}, clear=True), mock.patch.object(sys, 'argv', ['kit.py', *args]), \
                contextlib.redirect_stdout(out), mock.patch.object(sys, 'stderr', out):
            self.kit.main()
        return out.getvalue()

    def refused(self, *args, **opts):
        with self.assertRaises(SystemExit) as e:
            self.run_kit(*args, **opts)
        return str(e.exception.code)

    def start(self, mode='performance'):
        return self.run_kit('start', '--mode', mode, '--name', 'Frost village')

    def call(self, text):
        """The values that the agent hands to the tool of its app."""
        return json.loads(text[text.index('\n{'):text.rindex('\n}') + 2])

    def test_nothing_works_before_the_mode_is_known(self):
        self.assertIn('ask the user for the mode', self.run_kit('status'))
        self.assertIn('no project', self.refused('handoff', 'animator'))
        self.start()
        self.assertTrue((self.root / 'Studio/3 Animation').is_dir())
        self.assertIn('still empty', self.run_kit('status'))
        self.assertIn('Could come next: World Building, Character Design.', self.run_kit('status'))

    def test_every_continue_button_opens_a_chat_with_the_name_of_the_role(self):
        self.start()
        pairs = [(a, b) for a, v in self.kit.ROLES.items() for b in v['next']]
        self.assertEqual(len(pairs), 8)
        for sender, role in pairs:
            title = self.kit.ROLES[role]['title']
            if (sender, role) == ('character', 'animator'):
                self.ok('animator', 'scene 1 version 1')  # finish the earlier World → Animator assignment
            self.run_kit('save', sender, 'version 1', '--approved', '--said', f'Continue with {title}')
            text = self.run_kit('handoff', f'continue with {title}', '--from', sender)
            self.assertIn('OPEN THE NEW CHAT NOW', text)
            self.assertNotIn('is saved as approved', text)
            c = self.call(text)
            self.assertEqual((c['title'], c['initiation'], c['context'], c['use_worktree']), (title, 'user_asked', 'fresh', False))
            self.assertRegex(c['name'], r'^[a-z0-9-]{1,24}$')
            self.assertLess(len(c['title']), 60)
            self.assertGreater(len(c['background']), 80)
            self.assertTrue(c['prompt'].startswith(f'You are the {title} of this Roblox animation project'))
            self.assertIn(self.kit.ROLES[role]['ask'].format(n=1), c['prompt'])
            for path in re.findall(r'`([^`]+\.md)`', c['prompt'] + c['background']):
                self.assertTrue((self.root / path).exists() or path == 'AGENTS.md', path)

    def test_codex_gets_its_own_tool(self):
        self.start()
        text = self.run_kit('handoff', 'vfx', '--from', 'animator', env={'CODEX_THREAD_ID': 'x'})
        self.assertIn('create_thread', text)
        self.assertNotIn('start_session', text)
        c = self.call(text)
        self.assertEqual((c['title'], c['target']['type'], c['target']['environment']), ('VFX', 'project', {'type': 'local'}))
        both = self.run_kit('handoff', 'vfx', '--from', 'animator', env={})
        self.assertTrue('start_session' in both and 'create_thread' in both)

    def test_native_handoffs_pin_the_working_folder(self):
        self.start()
        for env in (CLAUDE, {'CODEX_THREAD_ID': 'x'}):
            call = self.call(self.run_kit('handoff', 'animator', '--from', 'world', env=env))
            self.assertIn(str(self.root), call['prompt'])
            self.assertIn('open animator --handoff', call['prompt'])
            if env == CLAUDE:
                self.assertEqual(call['cwd'], str(self.root))
                self.assertFalse(call['use_worktree'])
            else:
                self.assertIn(str(self.root), call['target']['projectId'])

    def draft(self, role, *args):
        self.run_kit('handoff', role, *args)
        query = parse_qs(urlsplit(self.links.pop()).query)
        prompt = (query.get('q') or query['prompt'])[0]
        self.assertIn(str(self.root), prompt)
        self.assertIn('--handoff ', prompt)
        return re.search(r'python Kit/kit.py (open [^\x60]+)', prompt)[1].split()

    def run_at(self, folder, args, script=None, env=CLAUDE):
        clean = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'CODEX_'))}
        return subprocess.run([sys.executable, '-B', str((script or folder) / 'Kit/kit.py'), *args],
                              cwd=folder, env={**clean, **env}, capture_output=True, encoding='utf-8', timeout=15)

    def test_wrong_workspace_cannot_consume_a_handoff_even_if_copied(self):
        self.start()
        for app in ('claude', 'codex', 'terminal'):
            args = self.draft('animator', '--app', app)
            other = self.root.parent / ('Other project ' + app)
            shutil.copytree(self.root, other)
            for script in (self.root, other):
                before = (script / 'Studio/project.json').read_bytes()
                r = self.run_at(other, args, script)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn('folder', r.stderr.lower())
                self.assertEqual(before, (script / 'Studio/project.json').read_bytes())
            self.assertIn('Awaiting pickup', self.run_kit('status'))
            for _ in range(2):
                r = self.run_at(self.root, args, env=CODEX if app == 'codex' else CLAUDE)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn('Verified project folder', r.stdout)
                self.assertIn('# Handout: Animator', r.stdout)
            self.assertIn('Received', self.run_kit('status'))
            self.assertNotIn('Awaiting pickup', self.run_kit('status'))
        self.assertEqual(len(self.kit.read()['handoffs']), 3)

    def test_delayed_links_pick_their_own_scene_and_refuse_replacements(self):
        self.start()
        one = self.draft('animator', '--app', 'claude', '--scene', '1')
        two = self.draft('animator', '--app', 'claude', '--scene', '2')
        self.assertIn('# Handout: Animator, scene 1', self.run_at(self.root, one).stdout)
        self.assertNotEqual(self.run_at(self.root, ['open', 'render', *two[2:]]).returncode, 0)
        self.assertIn('# Handout: Animator, scene 2', self.run_at(self.root, two).stdout)
        self.draft('animator', '--app', 'claude', '--scene', '1')
        self.assertIn('replaced', self.run_at(self.root, one).stderr)
        self.assertNotIn('replaced', self.run_at(self.root, two).stderr)

    def test_both_design_roles_share_one_cross_app_draft(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        args = self.draft('world', '--from', 'director', '--also', 'character')
        self.assertFalse(self.links)
        self.assertEqual(len(self.kit.read()['handoffs']), 2)
        first = self.run_at(self.root, args, env=CODEX)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn('mcp__codex_app__create_thread', first.stdout)
        self.assertIn('open character --handoff ', first.stdout)
        self.assertNotIn('create_thread', self.run_at(self.root, args, env=CODEX).stdout)
        self.run_kit('reconnect', '2', '--app', 'codex')
        self.assertEqual(len(self.links), 1)
        self.assertEqual(len(self.kit.read()['handoffs']), 2)
        self.assertIn('open character --handoff ', parse_qs(urlsplit(self.links[0]).query)['prompt'][0])

    def test_save_refuses_a_file_in_another_project(self):
        self.start()
        foreign = self.root.parent / 'Other film' / 'Studio' / 'scene_1.blend'
        foreign.parent.mkdir(parents=True)
        foreign.touch()
        for path in (str(foreign), '../Other film/Studio/scene_1.blend'):
            self.assertIn('outside', self.refused('save', 'animator', 'scene 1 version 1', '--file', path))
        self.assertFalse(self.kit.read()['results'])

    def test_wrong_link_never_invites_a_new_project(self):
        text = self.refused('open', 'world', '--handoff', 'mistyped')
        self.assertIn('folder', text)
        self.assertNotIn('kit.py start', text)
        self.assertFalse((self.root / 'Studio').exists())

    def test_open_chats_can_exchange_both_ways_without_a_launcher(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        codex = {'CODEX_THREAD_ID': 'other-chat'}
        for sender, receiver, role in ((CLAUDE, codex, 'world'), (codex, CLAUDE, 'animator')):
            env = {k:v for k, v in os.environ.items() if not k.startswith(('CODEX_', 'CLAUDE'))}
            with subprocess.Popen([sys.executable, '-B', 'Kit/kit.py', 'wait', role, '--seconds', '10'],
                                  cwd=self.root, env={**env, **receiver}, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  encoding='utf-8') as other:
                self.assertIn('Ready', other.stdout.readline())
                response = self.run_kit('handoff', role, '--from', 'director', env=sender)
                out, err = other.communicate(timeout=15)
                self.assertEqual(other.returncode, 0, err)
                self.assertIn('Verified project folder', out)
                self.assertIn(str(self.root), out)
                self.assertIn('Received', response)
                self.assertFalse(self.links)
        self.assertEqual([h['received'] for h in self.kit.read()['handoffs']], ['codex', 'claude'])
        self.assertIn('Nothing pending', self.run_kit('wait', 'animator', '--seconds', '0'))

    def test_native_waiter_prevents_duplicate_thread(self):
        self.start()
        env = {k:v for k,v in os.environ.items() if not k.startswith(('CODEX_', 'CLAUDE'))}
        with subprocess.Popen([sys.executable, '-B', 'Kit/kit.py', 'wait', 'vfx', '--seconds', '10'],
                              cwd=self.root, env={**env, **CODEX}, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, encoding='utf-8') as receiver:
            self.assertIn('Ready', receiver.stdout.readline())
            text = self.run_kit('handoff', 'vfx', '--scene', '1', env={'CODEX_THREAD_ID':'sender'})
            out, err = receiver.communicate(timeout=15)
            self.assertEqual(receiver.returncode, 0, err)
            self.assertIn('Verified project folder', out)
            self.assertIn('Received by codex', text)
            self.assertNotIn('create_thread', text)
            self.assertFalse(self.links)

    def test_role_wide_and_parent_assignments_survive_scene_shortcuts(self):
        self.start()
        args = self.draft('animator', '--app', 'codex')
        self.run_kit(*args, env=CODEX)
        rival = {'CODEX_THREAD_ID': 'competitor'}
        before = self.kit.read()
        self.assertIn('already', self.refused('open', 'animator', '--scene', '2', env=rival))
        self.assertEqual(before, self.kit.read())
        self.assertIn('Verified', self.run_kit('open', 'animator', '--scene', '2', env=CODEX))
        self.assertEqual(len(self.kit.read()['handoffs']), 1)
        args = self.draft('vfx', '--scene', '1', '--app', 'codex')
        self.run_kit(*args, env=CODEX)
        before = self.kit.read()
        self.assertIn('already', self.refused('open', 'vfx', '--scene', '1a', env=rival))
        self.assertIn('already', self.refused('save', 'vfx', 'new sparks', env=rival))
        self.assertEqual(before, self.kit.read())
        self.assertIn('Saved', self.run_kit('save', 'vfx', 'scene 1a version 1', env=CODEX))

    def test_an_unidentified_local_pickup_can_reopen_in_place(self):
        self.start()
        self.run_kit('handoff', 'animator', '--scene', '1', env={})
        self.assertIn('Verified', self.run_kit('open', 'animator', env={}))
        self.assertIn('Verified', self.run_kit('open', 'animator', env={}))
        self.assertIn('Saved', self.run_kit('save', 'animator', 'scene 1 version 1', env={}))

    def test_switching_the_first_design_role_keeps_the_second_reachable(self):
        self.start()
        old = self.draft('world', '--from', 'director', '--also', 'character', '--app', 'codex')
        self.run_kit('reconnect', '1', '--app', 'claude')
        self.links.clear()
        self.assertIn('wrong', self.refused(*old, env=CODEX))
        response = self.run_kit('open','world')
        self.assertIn('Verified', response)
        self.assertEqual(len(self.links), 1)
        self.assertEqual(urlsplit(self.links[0]).scheme, 'codex')
        self.assertIn('open character --handoff', parse_qs(urlsplit(self.links[0]).query)['prompt'][0])
        self.assertEqual(len(self.kit.read()['handoffs']), 2)
        self.run_kit('open','world')
        self.assertEqual(len(self.links), 1)

    def test_handoff_requires_the_handout_and_plan_before_receipt(self):
        self.start()
        args = self.draft('vfx', '--app', 'codex')
        handout = self.root / self.kit.read()['handoffs'][-1]['file']
        for path in (handout, self.root / 'Studio/Plan.md'):
            contents = path.read_bytes()
            path.unlink()
            self.assertIn('missing', self.refused(*args, env=CODEX))
            self.assertNotIn('received', self.kit.read()['handoffs'][-1])
            path.write_bytes(contents)
        self.assertIn('Verified project folder', self.run_kit(*args, env=CODEX))

    def test_receipt_requires_the_expected_app_and_one_chat(self):
        self.start()
        a = self.draft('world', '--app', 'codex')
        before = self.kit.read()
        for env in (CLAUDE, {}):
            self.assertIn('Codex', self.refused(*a, env=env))
            self.assertEqual(before, self.kit.read())
        self.assertIn('Verified', self.run_kit(*a, env=CODEX))
        self.assertIn('Verified', self.run_kit(*a, env=CODEX))
        before = self.kit.read()
        self.assertNotIn('codex-A', json.dumps(before))
        other = {'CODEX_THREAD_ID': 'codex-B'}
        for args in (a, ('open', 'world'), ('save', 'world', 'background 1 version 1')):
            self.assertIn('already', self.refused(*args, env=other))
            self.assertEqual(before, self.kit.read())
        self.assertIn('take-over', self.refused('reconnect', '1', '--app', 'claude'))
        self.run_kit('reconnect', '1', '--app', 'claude', '--take-over')
        self.assertIn('wrong', self.refused(*a, env=CODEX))
        self.assertIn('Verified', self.run_kit('open', 'world'))
        self.assertEqual(len(self.kit.read()['handoffs']), 1)

    def test_retarget_pending_with_companion_and_a_waiting_cli(self):
        self.start()
        old = self.draft('world', '--from', 'director', '--also', 'character', '--app', 'codex')
        self.run_kit('reconnect', '2', '--app', 'claude')
        self.assertNotIn('create_thread', self.run_kit(*old, env=CODEX))
        self.assertIn('Verified', self.run_kit('wait', 'character', '--seconds', '0',
                                              env={'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': 'c-one'}))
        self.assertIn('already', self.refused('open', 'character', env={**CLAUDE, 'CLAUDE_CODE_SESSION_ID': 'c-two'}))
        self.assertNotIn('c-one', json.dumps(self.kit.read()))

    def test_receipt_includes_late_notes_and_approvals_but_keeps_dispatch_copy(self):
        self.start()
        a = self.draft('animator', '--app', 'claude', '--scene', '2')
        path = self.root / self.kit.read()['handoffs'][0]['file']
        original = path.read_bytes()
        self.run_kit('note', 'director', 'Use the flooded courtyard')
        self.ok('world', 'background 1 version 1')
        pending = (self.root / 'Studio/Progress.md').read_text(encoding='utf-8')
        self.assertIn('Awaiting pickup', pending)
        self.assertNotIn('Started, nothing saved', pending)
        self.assertIn('Awaiting pickup', self.run_kit('status'))
        self.assertNotIn('started, nothing saved', self.run_kit('status'))
        text = self.run_kit(*a)
        self.assertIn('Use the flooded courtyard', text)
        self.assertIn('background 1 version 1', text)
        self.assertNotIn('was opened before', text)
        self.assertEqual(path.read_bytes(), original)
        self.assertIn('Received', (self.root / 'Studio/Progress.md').read_text(encoding='utf-8'))
        self.run_kit('save', 'animator', 'scene 2 version 1')
        self.assertEqual(self.kit.read()['results']['animator'][0]['base'], 1)

    def test_world_and_character_deliver_to_one_animator(self):
        self.start()
        self.ok('world', 'background 1 version 1')
        a = self.draft('animator', '--app', 'claude', '--from', 'world')
        self.ok('character', 'Kai version 1')
        response = self.run_kit('handoff', 'animator', '--app', 'claude', '--from', 'character')
        self.assertIn('same Animator', response)
        self.assertNotIn('takes over', response)
        self.assertEqual(len(self.kit.read()['handoffs']), 1)
        self.assertFalse(self.links)
        self.assertIn('Kai version 1', self.run_kit(*a))
        self.run_kit('handoff', 'animator', '--app', 'claude', '--from', 'character')
        self.assertFalse(self.links)

    def test_replacing_only_one_scene_of_a_group(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1', 'scene 2 version 1')
        grouped = self.draft('vfx', '--app', 'codex', '--from', 'animator')
        scene2 = self.draft('vfx', '--app', 'codex', '--scene', '2')
        before = self.kit.read()
        self.assertIn('--scene', self.refused('wait', 'vfx', '--seconds', '0', env=CODEX))
        self.assertEqual(before, self.kit.read())
        self.assertIn('# Handout: VFX, scene 1\n', self.run_kit(*grouped, env=CODEX))
        self.assertIn('# Handout: VFX, scene 2\n', self.run_kit(*scene2, env={'CODEX_THREAD_ID': 'codex-B'}))
        self.assertIn('already', self.refused('save', 'vfx', 'scene 2 version 1', env=CODEX))
        self.draft('vfx', '--app', 'codex', '--scene', '1')
        self.assertIn('replaced', self.refused(*grouped, env=CODEX))

    def test_two_chats_of_one_role_cannot_share_or_release_a_live_window(self):
        self.start()
        self.run_kit('use', 'blender', 'animator', env=CODEX)
        other = {'CODEX_THREAD_ID': 'codex-B'}
        self.assertIn('Blender', self.refused('use', 'blender', 'animator', env=other))
        self.assertIn('Blender', self.refused('free', 'blender', env=other))
        self.run_kit('handoff', 'vfx', '--from', 'animator', env=other)
        self.assertIn('blender', self.kit.read()['in_use'])
        self.run_kit('free', 'blender', env=CODEX)
        self.assertFalse(self.kit.read()['in_use'])

    def test_one_agent_does_every_role_in_its_own_app(self):
        codex = {'CODEX_THREAD_ID': 'x'}
        for which, env, tool in (('opus', CLAUDE, 'start_session'), ('astra', codex, 'create_thread')):
            self.assertIn('does every role', self.run_kit('start', '--mode', 'performance', '--agents', which))
            for role in list(self.kit.ROLES)[1:]:
                text = self.run_kit('handoff', role, '--from', 'director', env=env)
                self.assertIn(tool, text)
                self.assertNotIn('usually gives', text)
        self.assertFalse(self.links)

    def test_animator_switch_protects_the_gap_before_pickup(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        old = self.draft('animator', '--app', 'codex')
        self.run_kit(*old, env=CODEX)
        self.run_kit('save', 'animator', 'scene 1 version 1', env=CODEX)
        self.run_kit('reconnect', '1', '--app', 'claude', '--take-over', env=CODEX)
        before = self.kit.read()
        self.assertNotIn('received', before['handoffs'][-1])
        self.assertIn('wrong', self.refused(*old, env=CODEX))
        self.assertIn('Claude', self.refused('open', 'animator', env=CODEX))
        self.assertIn('Claude', self.refused('save', 'animator', 'scene 1 version 2', env=CODEX))
        self.assertIn('Claude', self.refused('save', 'animator', 'film version 2', '--approved', '--said', 'yes', env=CODEX))
        self.assertIn('Claude', self.refused('use', 'blender', 'animation', env=CODEX))
        self.assertEqual(before, self.kit.read())
        self.assertIn('Saved', self.run_kit('save', 'vfx', 'scene 1 version 1', env=CODEX))
        self.assertIn('Verified', self.run_kit('open', 'animator', env=CLAUDE))
        self.assertIn('Saved', self.run_kit('save', 'animator', 'scene 1 version 2', env=CLAUDE))
        self.assertIn('already', self.refused('save', 'animator', 'scene 1 version 3', env=CODEX))
        self.assertEqual('claude', self.kit.read()['handoffs'][-1]['received'])

    def test_no_implicit_animator_takeover_in_two_app_mode(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        before = self.kit.read()
        for action in [('open', 'animation'), ('save', 'animator', 'scene 1 version 1'), ('use', 'studio', 'animator')]:
            self.assertIn('Claude', self.refused(*action, env=CODEX))
        self.assertEqual(before, self.kit.read())
        for role in ('sound', 'render'):
            self.assertIn('Saved', self.run_kit('save', role, 'test version 1', env=CODEX))
        self.run_kit('agents', 'astra')
        self.assertIn('Saved', self.run_kit('save', 'animator', 'scene 1 version 1', env=CODEX))

    def test_animator_override_is_limited_to_the_assigned_scene(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        ticket = self.draft('animator', '--scene', '2', '--app', 'codex')
        self.assertIn('Verified', self.run_kit(*ticket, env=CODEX))
        self.assertIn('Saved', self.run_kit('save', 'animator', 'scene 2a version 1', env=CODEX))
        self.assertIn('Claude', self.refused('save', 'animator', 'scene 3 version 1', env=CODEX))
        self.assertIn('Saved', self.run_kit('save', 'animator', 'scene 3 version 1', env=CLAUDE))
        self.run_kit('start', '--mode', 'basic')
        self.assertIn('Saved', self.run_kit('save', 'animator', 'scene 3 version 2', env=CODEX))

    def test_existing_claude_animator_can_receive_on_a_verified_save(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        old = self.draft('animator', '--app', 'codex')
        self.run_kit(*old, env=CODEX)
        self.run_kit('reconnect', '1', '--app', 'claude', '--take-over', env=CODEX)
        new = self.kit.read()['handoffs'][-1]
        actor = {'CLAUDECODE':'1','CLAUDE_CODE_SESSION_ID':'claude-1'}
        other = {'CLAUDECODE':'1','CLAUDE_CODE_SESSION_ID':'claude-2'}
        args = ['save', 'animator', 'scene 6 version 5']
        before = self.kit.read()
        elsewhere = self.root.parent / 'Misrouted project'
        shutil.copytree(self.root, elsewhere)
        r = self.run_at(elsewhere, args, env=actor)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('folder', r.stderr)
        self.assertEqual(self.kit.read(), before)
        self.assertNotIn('received', json.loads((elsewhere/'Studio/project.json').read_text(encoding='utf8'))['handoffs'][-1])
        self.assertIn('file not found', self.refused(*args, '--file', 'missing.mp4', env=actor))
        self.assertEqual(self.kit.read(), before)
        self.assertIn('Verified project folder', self.run_kit(*args, env=actor))
        h = self.kit.read()['handoffs'][-1]
        self.assertEqual(h['ticket'], new['ticket'])
        self.assertEqual(h['received'], 'terminal')
        self.assertIn('owner', h)
        self.assertEqual(len(self.kit.read()['handoffs']), 1)
        self.assertIn('already', self.refused(*args, env=other))
        self.assertIn('already', self.refused(*args, env=CODEX))
        self.assertIn('Verified', self.run_kit('open', 'animator', env=actor))

    def test_ambiguous_animator_save_does_not_claim_two_scenes(self):
        self.run_kit('start', '--mode', 'performance', '--agents', 'both')
        self.draft('animator', '--scene', '1', '--app', 'claude')
        self.draft('animator', '--scene', '2', '--app', 'claude')
        before = self.kit.read()
        self.assertIn('pickup', self.refused('save', 'animator', 'film version 1'))
        self.assertEqual(self.kit.read(), before)
        self.assertIn('Verified', self.run_kit('save', 'animator', 'scene 2 version 1'))
        self.assertNotIn('received', self.kit.read()['handoffs'][0])
        self.assertEqual('claude', self.kit.read()['handoffs'][1]['received'])

    def test_both_agents_work_side_by_side(self):
        codex = {'CODEX_THREAD_ID': 'x'}
        self.assertIn('Opus (Claude): Director, Animator.', self.run_kit('start', '--mode', 'performance', '--agents', 'both'))
        for role, v in list(self.kit.ROLES.items())[1:]:
            for env, app in ((CLAUDE, 'claude'), (codex, 'codex'), ({'CLAUDECODE': '1', 'CLAUDE_CODE_ENTRYPOINT': 'cli'}, 'terminal')):
                self.links.clear()
                text = self.run_kit('handoff', role, '--from', 'director', env=env)
                home = 'claude' if v['agent'] == 'Opus' else 'codex'
                if app == home:
                    self.assertIn('OPEN THE NEW CHAT NOW', text)
                    self.assertFalse(self.links)
                else:
                    self.assertTrue(self.links[0].startswith({'claude': 'claude:', 'codex': 'codex:'}[home] if app != 'terminal' or home == 'codex' else 'claude-cli:'))
                    self.assertNotIn('OPEN THE NEW CHAT NOW', text)
        self.links.clear()
        self.assertIn('start_session', self.run_kit('handoff', 'vfx', '--from', 'animator', '--here'))
        self.assertFalse(self.links)
        self.run_kit('agents', 'opus')  # Astra is out of tokens
        self.assertIn('start_session', self.run_kit('handoff', 'vfx', '--from', 'animator'))
        self.run_kit('start', '--mode', 'basic')  # keeps the answer
        self.assertIn('Opus 5.6 does every role', self.run_kit('status'))
        self.run_kit('agents', 'both')
        text = self.run_kit('handoff', 'vfx', '--from', 'animator')
        self.assertTrue('no new chat' in text and 'can go on in Codex' in text)
        self.assertFalse(self.links)

    def test_an_unknown_answer_is_asked_for(self):
        self.assertIn('Which agents do you have?', self.start())
        self.assertIn('Which agents do you have?', self.run_kit('status'))

    def test_one_scene_moves_on_alone(self):
        self.start()
        c = self.call(self.run_kit('handoff', 'vfx', '--from', 'animator', '--scene', '2'))
        self.assertEqual((c['title'], c['name']), ('VFX · scene 2', 'vfx-2'))
        self.assertIn('scene 2', next((self.root / 'Studio/Handoffs').glob('*.md')).read_text(encoding='utf-8'))

    def test_basic_stays_in_one_chat(self):
        self.start('basic')
        text = self.run_kit('handoff', 'animator', '--from', 'world')
        self.assertIn('no new chat', text)
        self.assertNotIn('start_session', text)
        self.assertIn('no new chat', self.run_kit('handoff', 'vfx', '--from', 'animator', env={'CLAUDECODE': '1', 'CLAUDE_CODE_ENTRYPOINT': 'cli'}))
        self.assertFalse(self.links)

    def test_links_open_the_other_app_and_stay_short(self):
        self.start()
        for app, address in (('claude', 'claude://code/new'), ('codex', 'codex://new'), ('terminal', 'claude-cli://open')):
            text = self.run_kit('handoff', 'sound', '--from', 'vfx', '--scene', '3', '--app', app)
            self.assertIn('press Enter', text)
            self.assertNotIn('start_session', text)
            link = self.links.pop()
            self.assertTrue(link.startswith(address + '?'), link)
            self.assertLess(len(link), 2000)
            q = {k: v[0] for k, v in parse_qs(urlsplit(link).query).items()}
            self.assertEqual(q.get('folder') or q.get('path') or q.get('cwd'), str(self.root))
            self.assertIn('You are the Sound Engineer & Font Animation of this Roblox animation project', q.get('q') or q['prompt'])
            self.assertIn('python Kit/kit.py open sound --scene 3', q.get('q') or q['prompt'])
        text = self.run_kit('handoff', 'sound', '--from', 'vfx', env={'CLAUDECODE': '1', 'CLAUDE_CODE_ENTRYPOINT': 'cli'})
        self.assertIn('Claude Code in a terminal was opened', text)

    def test_a_link_that_fails_says_what_to_type(self):
        self.start()
        self.kit.open_link = lambda address: False
        text = self.run_kit('handoff', 'vfx', '--from', 'animator', '--app', 'codex')
        self.assertIn('open vfx --handoff', text)
        self.assertIn('reconnect 1 --app codex', text)

    def test_open_by_hand_shows_the_state_of_now(self):
        self.start()
        self.run_kit('handoff', 'animator', '--from', 'world', '--app', 'codex')
        first = self.run_kit('open', 'animator', env=CODEX)
        self.assertIn('Studio/Handoffs/01 Animator.md', first)  # the one made for this chat
        self.assertNotIn('was opened before', first)
        self.run_kit('save', 'animator', 'scene 1 version 1', env=CODEX)
        again = self.run_kit('open', 'Continue with Animator', env=CODEX)
        self.assertIn('Studio/Handoffs/01 Animator.md', again)
        self.assertIn('scene 1 version 1', again)
        self.assertIn('your own role, made so far', again)
        self.assertEqual(len(self.kit.read()['handoffs']), 1)

    def test_handout_carries_what_the_next_role_needs(self):
        self.start()
        (self.root / 'Studio/1 World Building/background_1_v01.png').write_bytes(b'x')
        self.run_kit('save', 'world', 'background version 1', '--file', 'Studio/1 World Building/background_1_v01.png', '--approved', '--said', 'yes, that is it')
        self.run_kit('note', 'director', 'Who wins?', '--open')
        self.run_kit('note', 'director', 'The mage wins', '--answers', 'Who wins?')
        self.run_kit('note', 'sound', 'No voices', )
        self.run_kit('note', 'world', 'Night or day?', '--open')
        text = self.run_kit('open', 'animator')
        for part in ('background_1_v01.png', 'yes, that is it', 'The mage wins', 'No voices', 'Night or day?', 'Nothing saved yet from: Character Design (not started)', 'still empty'):
            self.assertIn(part, text)
        self.assertNotIn('Who wins?', text)
        self.assertIn('already decided', text)

    def test_only_the_user_approves(self):
        self.start()
        self.assertIn('--said', self.refused('save', 'world', 'background version 1', '--approved'))
        self.assertIn('not found', self.refused('save', 'world', 'background version 1', '--file', 'Studio/none.png'))
        self.run_kit('save', 'world', 'background version 1')
        self.assertIn('nothing from World Building is saved as approved', self.run_kit('handoff', 'animator', '--from', 'world'))

    def test_one_role_at_a_time_in_a_program(self):
        self.start()
        self.run_kit('use', 'blender', 'animator')
        self.assertIn('Animator has Blender since', self.refused('use', 'blender', 'vfx'))
        self.assertIn('Your role has had it since', self.run_kit('use', 'blender', 'animator'))
        self.run_kit('use', 'studio', 'world')
        self.assertIn('in use: Blender, by Animator', self.run_kit('status'))
        self.run_kit('handoff', 'vfx', '--from', 'animator')  # the sender is done, so its program is free
        self.assertNotIn('in use: Blender', self.run_kit('status'))
        self.assertIn('is yours, VFX', self.run_kit('use', 'blender', 'vfx'))
        self.run_kit('free', 'blender')
        self.assertNotIn('in use: Blender', self.run_kit('status'))

    def test_reader_waits_for_windows_to_finish_replacing_project_json(self):
        self.start()
        expected = self.kit.read()
        with mock.patch.object(Path, 'read_text', side_effect=[PermissionError('replacing'), json.dumps(expected)]):
            self.assertEqual(expected, self.kit.read())

    def test_the_frame_study_keeps_the_owners_exceptions_by_department(self):
        for name in ('animator', 'keyframe', 'camera', 'animation', 'sound', 'render'):
            text = self.run_kit('study', name)
            self.assertNotIn('X47qsnRk6-E', text)
            self.assertNotIn('mKVHhzm-r3A', text)
            self.assertIn('7VSvU7R7Tto', text)
        vfx = self.run_kit('study', 'vfx')
        for marker in ('X47qsnRk6-E', 'mKVHhzm-r3A', 'VFX only'):
            self.assertIn(marker, vfx)
        self.assertNotIn('xgbGysAD3q0', vfx)
        self.assertIn('too close', self.run_kit('study', 'camera', '--find', 'pan'))
        self.assertIn('0:59', self.run_kit('study', 'camera', '--find', 'bait'))
        self.assertIn('1:16', self.run_kit('study', 'camera', '--find', 'bait'))
        self.assertIn('3:06', self.run_kit('study', 'keyframe', '--find', 'p23BP0caz_U'))
        self.assertIn('0:51.34', self.run_kit('study', 'vfx', '--find', '7VSvU7R7Tto', '--frames'))
        self.assertIn('original', self.run_kit('study', 'sound').lower())
        self.assertIn('5 entries', self.run_kit('study', '--find', 'PLL7ItQyB9Zsg'))

    def test_handoffs_do_not_dump_old_creative_rules_or_repeat_intake(self):
        self.start()
        for role in ('animator', 'vfx', 'sound', 'render'):
            text = self.run_kit('open', role)
            self.assertIn(f'kit.py study {role}', text)
            self.assertNotIn('whether you may start', text)
            self.assertNotIn('end your turn', text)
            self.assertNotIn('No close-ups', text)
        self.assertIn('3D', self.run_kit('open', 'vfx'))

    def test_many_chats_save_at_the_same_time(self):
        self.start()
        code = [sys.executable, str(self.root / 'Kit/kit.py')]
        jobs = [subprocess.Popen([*code, 'note', 'vfx', f'fact {i}'], stdout=subprocess.DEVNULL) for i in range(8)]
        self.assertEqual([j.wait(30) for j in jobs], [0] * 8)
        d = json.loads((self.root / 'Studio/project.json').read_text(encoding='utf-8'))
        self.assertEqual(sorted(n['text'] for n in d['notes']), [f'fact {i}' for i in range(8)])
        self.assertEqual([f.name for f in (self.root / 'Studio').glob('project.*')], ['project.json'])

    # ---------- versions, scenes and the options under "Any changes?" ----------

    def plan(self, *scenes, backgrounds=(), characters=()):
        """Scenes as numbers, or as (number, background, characters)."""
        file = self.root / 'Studio' / 'Plan.md'
        head = '| Scene | Background | Characters | What happens, beat by beat | Camera | Seconds |\n|---|---|---|---|---|---|\n'
        scenes = [x if isinstance(x, tuple) else (x, 1, 'A') for x in scenes]
        file.write_text('# Plan\n\n## Characters\n\n| Name in the film | Who or what | Must stay the same in every scene |\n|---|---|---|\n'
                        + ''.join(f'| {n} | x | y |\n' for n in characters)
                        + '\n## Backgrounds\n\nText.\n\n| Background | Place | Time and weather | What must be there |\n|---|---|---|---|\n'
                        + ''.join(f'| {n} | place | night | x |\n' for n in backgrounds)
                        + '\n## Scenes\n\n' + head + ''.join(f'| {n} | {b} | {c} | runs | wide | 8 |\n' for n, b, c in scenes) + '\n## References\n\n| 9 | x |\n', encoding='utf-8')

    def ok(self, role, *what):
        """The user approves."""
        return [self.run_kit('save', role, w, '--approved', '--said', 'ok') for w in what][-1]

    def options(self, *args):
        found = re.search('with these options: (.*)', self.run_kit('save', *args))
        return found and found.group(1).split(' | ')

    def test_versions_are_recognised_however_they_are_written(self):
        for text in ('scene 1 version 3', 'Scene 1, v03', 'scene_1_v03', 'Scene 1 - Version 3'):
            self.assertEqual(self.kit.version(text), ('scene 1', 3), text)
        self.assertEqual(self.kit.version('plan'), ('plan', None))
        self.assertEqual(self.kit.version('cave 2'), ('cave 2', None))

    def test_a_newer_version_replaces_the_older_one(self):
        self.run_kit('start', '--mode', 'performance')
        self.run_kit('save', 'world', 'background version 1', '--approved', '--said', 'good')
        self.run_kit('save', 'world', 'background version 2')
        states = lambda: {x['what']: x['state'] for x in self.kit.read()['results']['world']}
        self.assertEqual(states(), {'background version 1': 'approved', 'background version 2': 'waiting for the user'})
        self.run_kit('save', 'world', 'background version 3')
        self.assertEqual(states()['background version 2'], 'replaced')
        self.run_kit('save', 'world', 'background', '--approved', '--said', 'yes')  # without a number: the newest
        self.assertEqual(states(), {'background version 1': 'replaced', 'background version 2': 'replaced', 'background version 3': 'approved'})
        self.run_kit('handoff', 'animator', '--from', 'world')
        text = next((self.root / 'Studio' / 'Handoffs').glob('*Animator.md')).read_text(encoding='utf-8')
        self.assertIn('background version 3', text)
        self.assertNotIn('background version 1', text)
        self.assertIn('background version 1', (self.root / 'Studio' / 'Progress.md').read_text(encoding='utf-8'))

    def test_approving_an_old_version_is_pointed_out(self):
        self.run_kit('start', '--mode', 'performance')
        self.run_kit('save', 'animator', 'scene 1 version 1')
        self.run_kit('save', 'animator', 'scene 1 version 2')
        self.run_kit('save', 'animator', 'scene 2 version 1')
        self.assertIn('Careful: scene 1 version 2 is newer', self.run_kit('save', 'animator', 'scene 1 version 1', '--approved', '--said', 'ok'))
        self.assertEqual([x['state'] for x in self.kit.read()['results']['animator']], ['approved', 'replaced', 'waiting for the user'])

    def test_next_scene_only_while_the_plan_has_one(self):
        self.run_kit('start', '--mode', 'performance')
        self.assertEqual(self.options('animator', 'scene 1 version 1'), ['Next scene', 'Continue with VFX'])  # empty plan: unknown
        self.plan(1, 2)
        self.assertEqual(self.options('animator', 'scene 1 version 1'), ['Next scene', 'Continue with VFX'])
        self.run_kit('save', 'animator', 'scene 1 version 1', '--approved', '--said', 'ok')
        self.assertEqual(self.options('animator', 'scene 2 version 1'), ['Continue with VFX', 'I want to change something'])
        self.assertEqual(self.options('render', 'scene 1 version 1'), ['Scene is finished', 'I want to change something'])  # scene 2 waits for the user there
        self.assertIn('scene 2 in the Animator chat, where scene 2 version 1 waits', self.run_kit('save', 'render', 'scene 1 version 1'))

    def test_world_offers_character_design_only_once(self):
        self.run_kit('start', '--mode', 'performance')
        both = ['Continue with Character Design', 'Continue with Animator']
        self.assertEqual(self.options('world', 'background version 1'), both)
        self.run_kit('handoff', 'character', '--from', 'director')
        self.assertEqual(self.options('world', 'background version 2'), [both[1], 'I want to change something'])
        self.assertIn('Awaiting pickup', self.run_kit('status'))
        self.run_kit('open', 'character')
        self.assertIn('Running in their own chats: Character Design', self.run_kit('status'))
        self.assertNotIn('Could come next: Character', self.run_kit('status'))

    def test_basic_leaves_no_role_out(self):
        self.run_kit('start', '--mode', 'basic')
        self.assertEqual(self.options('world', 'background version 1'), ['Continue with Character Design', 'I want to change something'])
        self.run_kit('save', 'character', 'hero version 1', '--approved', '--said', 'ok')
        self.assertEqual(self.options('world', 'background version 2'), ['Continue with Animator', 'I want to change something'])

    def test_the_end_of_the_film_is_announced(self):
        self.run_kit('start', '--mode', 'performance')
        self.plan(1, 2)
        for role in ('world', 'character', 'animator', 'vfx', 'sound'):
            self.run_kit('save', role, 'scene 1 version 1', '--approved', '--said', 'ok')
        self.assertNotIn('The end of the film', self.run_kit('save', 'render', 'scene 1 version 1', '--approved', '--said', 'ok'))
        self.assertIn('The end of the film', self.run_kit('save', 'render', 'scene 2 version 1', '--approved', '--said', 'ok'))
        self.assertIn('The end of the film', self.run_kit('status'))

    def test_a_second_click_opens_a_chat_that_takes_over(self):
        self.run_kit('start', '--mode', 'performance')
        self.assertNotIn('already has a chat', self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '1'))
        self.assertNotIn('already has a chat', self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '2'))
        text = self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '2')
        self.assertIn('already has a chat', text)
        self.assertIn('OPEN THE NEW CHAT NOW', text)
        read = lambda n: next((self.root / 'Studio' / 'Handoffs').glob(f'{n:02} *.md')).read_text(encoding='utf-8')
        self.assertIn('Another chat of this role has scene 1', read(2))
        self.assertIn('older chat can be closed', read(3))

    def test_the_usual_app_is_offered_in_one_sentence(self):
        self.run_kit('start', '--mode', 'performance')
        self.assertIn('move it to Codex', self.run_kit('handoff', 'vfx', '--from', 'director'))
        self.assertNotIn('move it to', self.run_kit('handoff', 'animator', '--from', 'director'))
        self.assertIn('open in the list of chats', self.run_kit('handoff', 'vfx', '--from', 'director', env={'CODEX_HOME': 'x'}))

    def test_lessons_show_their_day_and_where_the_rules_are(self):
        for role, v in self.kit.ROLES.items():
            path = f"Kit/Roles/{v['guide']}/{self.kit.RULES.get(role, 'Library/Rules.md')}"
            self.assertTrue((HERE.parent / path).exists(), path)
            self.assertIn(path, self.run_kit('lessons', role))

    # ---------- films with several scenes ----------

    def test_scene_1_through_all_roles_leads_to_scene_2(self):
        self.start()
        self.plan(1, 2)
        self.ok('world', 'background 1 version 1')
        self.ok('character', 'hero version 1')
        for role in ('animator', 'vfx', 'sound'):
            self.ok(role, 'scene 1 version 1')
        text = self.run_kit('save', 'render', 'scene 1 version 1')
        self.assertIn('options: Continue with Animator | I want to change something', text)
        self.assertIn('python Kit/kit.py handoff animator --from render --scene 2', text)
        self.assertNotIn('The end of the film', self.ok('render', 'scene 1 version 1'))
        status = self.run_kit('status')
        self.assertIn('Scenes: 1 finished', status)
        self.assertIn('2 next is Animator', status)
        self.assertIn('Could come next: Animator (scene 2).', status)
        c = self.call(self.run_kit('handoff', 'animator', '--from', 'render'))  # the scene is found without --scene
        self.assertEqual(c['title'], 'Animator · scene 2')
        self.assertIn('What happens in scene 2?', c['prompt'])
        for role, follow in (('animator', 'VFX'), ('vfx', 'Sound Engineer & Font Animation'), ('sound', 'Render')):
            self.assertEqual(self.options(role, 'scene 2 version 1'), [f'Continue with {follow}', 'I want to change something'])
            self.ok(role, 'scene 2 version 1')
            self.assertIn(f'Could come next: {follow} (scene 2).', self.run_kit('status'))
        self.assertEqual(self.options('render', 'scene 2 version 1'), ['Film is finished', 'I want to change something'])
        self.assertIn('The end of the film', self.ok('render', 'scene 2 version 1'))
        self.assertNotIn('Could come next', self.run_kit('status'))

    def test_next_scene_only_when_the_role_before_is_done_with_it(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1', 'scene 2 version 1')
        self.assertEqual(self.options('vfx', 'scene 1 version 1')[0], 'Next scene')
        self.ok('vfx', 'scene 1 version 1')
        self.assertEqual(self.options('vfx', 'scene 2 version 1')[0], 'Continue with Sound Engineer & Font Animation')

    def test_all_scenes_move_on_together_or_one_by_one(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1')
        self.assertEqual(self.call(self.run_kit('handoff', 'vfx', '--from', 'animator'))['title'], 'VFX · scene 1')
        self.ok('animator', 'scene 2 version 1')
        self.assertEqual(self.call(self.run_kit('handoff', 'vfx', '--from', 'animator'))['title'], 'VFX · scene 2')  # scene 1 has its chat
        self.ok('sound', 'scene 1 version 1', 'scene 2 version 1', 'scene 3 version 1')
        self.assertEqual(self.call(self.run_kit('handoff', 'render', '--from', 'sound'))['title'], 'Render')

    def test_the_test_of_the_animator_is_not_a_scene(self):
        self.start()
        self.plan(1, 2)
        self.assertEqual(self.options('animator', 'test version 1'), ['Go on with scene 1', 'I want to change something'])
        self.ok('animator', 'test version 1')
        status = self.run_kit('status')
        self.assertNotIn('VFX (', status)
        self.assertNotIn('Could come next: VFX', status)
        self.assertEqual(self.options('animator', 'scene 1 version 1'), ['Next scene', 'Continue with VFX'])

    def test_parts_of_a_scene_do_not_finish_it(self):
        self.start()
        self.plan(1, 2)
        self.ok('animator', 'scene 1 version 1')
        self.assertEqual(self.options('animator', 'scene 2a version 1'), ['Go on with scene 2', 'I want to change something'])
        self.ok('animator', 'scene 2a version 1')
        self.assertEqual(self.kit.scenes_left(self.kit.read(), 'animator'), ['2'])
        self.ok('animator', 'scene 2 version 1')
        self.assertEqual(self.kit.scenes_left(self.kit.read(), 'animator'), [])

    def test_backgrounds_and_characters_of_the_plan_come_first(self):
        self.start()
        self.plan((1, 1, 'Orin'), (2, 2, 'Orin, wolf'), backgrounds=(1, 2), characters=('Orin the mage', 'Wolf'))
        self.assertEqual(self.options('world', 'background 1 version 1')[0], 'Next background')
        self.ok('world', 'background 1 version 1')
        self.assertNotIn('Next background', self.options('world', 'background 2 version 1'))
        self.assertEqual(self.options('character', 'Orin version 1'), ['Next character', 'Continue with Animator'])
        self.ok('character', 'Orin version 1')
        self.assertEqual(self.options('character', 'the wolf version 1'), ['Continue with Animator', 'I want to change something'])
        self.assertIn('waiting for the user: World Building, background 2 version 1; Character Design, the wolf version 1', self.run_kit('status'))
        text = self.run_kit('open', 'animator')
        self.assertNotIn('not made yet', text)
        self.assertIn('not approved these yet, so they can still change: World Building, background 2 version 1; Character Design, the wolf version 1.', text)

    def test_what_nobody_has_made_is_named(self):
        self.start()
        self.plan((1, 1, 'Orin'), (2, 2, 'Orin, wolf'), backgrounds=(1, 2), characters=('Orin', 'Wolf'))
        self.ok('world', 'background 1 version 1')
        self.run_kit('save', 'character', 'Orin version 1')
        self.assertIn('In the plan, not made yet: background 2, Wolf.', self.run_kit('open', 'animator'))
        self.assertIn('Could come next: World Building (background 2), Character Design (Wolf)', self.run_kit('status'))

    def test_a_second_background_never_lands_in_the_first(self):
        self.start()
        for n in (1, 2):
            (self.root / f'Studio/1 World Building/background_{n}_v01.png').write_bytes(b'x')
        file = 'Studio/1 World Building/background_%d_v01.png'
        self.run_kit('save', 'world', 'background version 1', '--file', file % 1)
        self.run_kit('save', 'world', 'background version 1', '--file', file % 2)
        self.assertEqual([x['what'] for x in self.kit.read()['results']['world']], ['background 1 version 1', 'background 2 version 1'])
        self.assertIn('belongs to background 2', self.refused('save', 'world', 'background 1 version 1', '--file', file % 2))
        self.assertIn('which background', self.refused('save', 'world', 'background version 2'))

    def test_a_newer_character_asks_for_a_second_look_at_its_scenes(self):
        self.start()
        self.plan((1, 1, 'Orin'), (2, 1, 'Wolf'), characters=('Orin', 'Wolf'))
        self.ok('character', 'Orin version 1', 'Wolf version 1')
        for role in ('animator', 'vfx', 'sound', 'render'):
            self.ok(role, 'scene 1 version 1', 'scene 2 version 1')
        self.assertNotIn('check again', self.run_kit('status'))
        self.ok('character', 'Orin version 2')
        status = self.run_kit('status')
        self.assertIn('check again: Animator, scene 1 version 1. Newer than it: Character Design, Orin version 2', status)
        self.assertNotIn('scene 2 version 1. Newer', status)
        self.assertNotIn('The end of the film', status)
        self.assertIn('Could come next: Animator (scene 1).', status)
        self.assertIn('## Changed since you made these', self.run_kit('open', 'animator'))
        for role in ('animator', 'vfx', 'sound'):
            self.ok(role, 'scene 1 version 1')  # still fits: approved once more
        self.assertIn('Could come next: Render (scene 1).', self.run_kit('status'))
        self.ok('render', 'scene 1 version 1')
        self.assertNotIn('check again', self.run_kit('status'))
        self.assertIn('The end of the film', self.run_kit('status'))

    def test_a_new_picture_reaches_effects_and_render(self):
        self.start()
        self.plan(1)
        for role in ('animator', 'vfx', 'sound', 'render'):
            self.ok(role, 'scene 1 version 1')
        self.ok('animator', 'scene 1 version 2')
        status = self.run_kit('status')
        self.assertIn('check again: VFX, scene 1 version 1', status)
        self.assertIn('Could come next: VFX (scene 1).', status)

    def test_open_points_are_closed_with_the_command_that_is_shown(self):
        self.start()
        text = self.run_kit('note', 'animator', 'scene 1 uses a stand-in', '--open')
        self.assertIn('--answers "scene 1 uses a stand-in"', text)
        self.assertIn('Still open for Animator: scene 1 uses a stand-in', self.ok('animator', 'scene 1 version 1'))
        self.assertIn('no note says', self.refused('note', 'animator', 'done', '--answers', 'something else'))
        self.run_kit('note', 'animator', 'hero exchanged', '--answers', 'Scene 1 uses a stand-in.')
        self.assertNotIn('still open  ', self.run_kit('status'))
        self.assertEqual([(n['text'], n['open']) for n in self.kit.read()['notes']], [('hero exchanged', False)])
        self.assertIn('the lower one counts', self.run_kit('open', 'vfx'))

    def test_a_role_that_was_left_out_holds_nobody_up(self):
        self.start()
        self.plan(1, 2)
        self.ok('animator', 'scene 1 version 1', 'scene 2 version 1')
        self.ok('render', 'scene 1 version 1')
        self.assertIn('2 next is Render', self.run_kit('status'))
        self.assertIn('The end of the film', self.ok('render', 'scene 2 version 1'))

    def test_a_corrected_scene_goes_along_again(self):
        self.start()
        self.plan(1, 2)
        self.ok('animator', 'scene 1 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator')
        self.ok('vfx', 'scene 1 version 1')
        self.ok('animator', 'scene 1 version 2')
        self.assertIn('handoff vfx --from animator --scene 1', self.run_kit('save', 'animator', 'scene 1 version 3'))
        self.ok('animator', 'scene 1 version 3')
        self.assertEqual(self.call(self.run_kit('handoff', 'vfx', '--from', 'animator'))['title'], 'VFX · scene 1')
        self.ok('vfx', 'scene 1 version 2')
        self.ok('animator', 'scene 2 version 1', 'scene 1 version 4')
        self.assertIn('Scenes 1 and 2 go together', self.run_kit('save', 'animator', 'scene 1 version 5'))

    def test_a_late_yes_for_old_files_is_pointed_out(self):
        self.start()
        self.plan(1)
        self.ok('animator', 'scene 1 version 1')
        self.run_kit('save', 'vfx', 'scene 1 version 1')
        self.assertNotIn('Careful', self.run_kit('save', 'vfx', 'scene 1 version 1'))
        self.ok('animator', 'scene 1 version 2')
        self.assertIn('scene 1 version 1 (not approved yet): Animator, scene 1 version 2 came later', self.run_kit('open', 'vfx'))
        text = self.ok('vfx', 'scene 1 version 1')
        self.assertIn('Careful: made before Animator, scene 1 version 2 was approved', text)
        self.assertIn('check again: VFX, scene 1 version 1', self.run_kit('status'))
        self.assertNotIn('Careful', self.ok('vfx', 'scene 1 version 1'))
        self.assertNotIn('check again', self.run_kit('status'))
        self.assertNotIn('Careful', self.run_kit('save', 'render', 'scene 1 version 1'))

    def test_a_scene_in_another_open_chat_is_not_offered_twice(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1', 'scene 2 version 1')
        self.ok('vfx', 'scene 1 version 1')
        self.ok('sound', 'scene 1 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator', '--scene', '2')
        self.assertEqual(self.options('render', 'scene 1 version 1')[0], 'Continue with Animator')  # scene 3, nobody has it
        self.assertNotIn('Next scene', self.options('vfx', 'scene 1 version 2'))
        self.run_kit('handoff', 'animator', '--from', 'director', '--scene', '3')
        text = self.run_kit('save', 'render', 'scene 1 version 1')
        self.assertIn('with these options: Scene is finished | I want', text)
        self.assertRegex(text, r'scene 2 in the VFX chat \(Studio/Handoffs/01 .*; scene 3 in the Animator chat \(Studio/Handoffs/02 ')
        self.assertNotIn('Could come next', self.run_kit('status'))
        self.ok('vfx', 'scene 2 version 1')
        self.assertEqual(self.options('render', 'scene 1 version 1')[0], 'Continue with Sound Engineer & Font Animation')

    def test_only_scene_roles_get_a_scene(self):
        self.start()
        self.plan(1, 2)
        self.assertEqual(self.call(self.run_kit('handoff', 'character', '--from', 'director', '--scene', '1'))['title'], 'Character Design')
        self.ok('character', 'Orin version 1')
        self.assertNotIn('Running in their own chats', self.run_kit('status'))

    def test_parts_leave_the_handout_with_the_whole_scene(self):
        self.start()
        self.plan(1)
        self.ok('animator', 'scene 1a version 1')
        self.assertIn('| scene 1a version 1 |', self.run_kit('open', 'vfx'))
        self.ok('animator', 'scene 1 version 1')
        self.assertNotIn('scene 1a', self.run_kit('open', 'vfx'))
        self.assertIn('scene 1a', (self.root / 'Studio/Progress.md').read_text(encoding='utf-8'))

    def test_the_note_about_an_open_chat_speaks_of_that_chat(self):
        self.start()
        self.plan(1, 2)
        self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '1')
        self.assertIn('nothing approved there yet', self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '1'))
        self.ok('vfx', 'scene 1 version 1')
        self.assertNotIn('nothing approved there yet', self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '1'))
        self.assertIn('nothing approved there yet', self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', '1'))

    def test_an_approved_film_leaves_the_last_steps(self):
        self.start()
        self.plan(1)
        self.assertIn('Is the film finished?', self.ok('render', 'scene 1 version 1'))
        self.assertIn('The user approved film version 1', self.ok('render', 'film version 1'))
        self.assertIn('after step 1', self.run_kit('status'))
        self.assertIn('newer than film version 1', self.ok('render', 'scene 1 version 2'))

    def test_the_corrected_scene_goes_along_while_another_chat_has_the_next(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator')
        self.ok('vfx', 'scene 1 version 1')
        self.ok('animator', 'scene 2 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator')
        self.assertIn('handoff vfx --from animator --scene 1\n', self.run_kit('save', 'animator', 'scene 1 version 2'))
        self.ok('animator', 'scene 1 version 2')
        self.assertEqual(self.call(self.run_kit('handoff', 'vfx', '--from', 'animator'))['title'], 'VFX · scene 1')

    def test_the_name_of_the_role_goes_on_with_the_scene_that_did_not_open(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator')
        self.ok('animator', 'scene 2 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator')
        before = self.kit.read()
        self.assertIn('--scene', self.refused('open', 'vfx'))
        self.assertEqual(before, self.kit.read())
        text = self.run_kit('open', 'vfx', '--scene', '2')
        self.assertIn('# Handout: VFX, scene 2', text)
        self.assertIn('Another chat of this role has scene 1', text)
        self.assertRegex(text, r'scene 2\D')
        self.ok('animator', 'scene 3 version 1')
        self.assertIn('scene 3', self.run_kit('handoff', 'vfx', '--from', 'director').split('Your first question')[-1])

    def test_scenes_that_went_along_together_are_remembered(self):
        self.start()
        self.plan(1, 2, 3)
        self.ok('animator', 'scene 1 version 1', 'scene 2 version 1')
        self.assertEqual(self.call(self.run_kit('handoff', 'vfx', '--from', 'animator'))['title'], 'VFX')
        self.run_kit('open', 'vfx')
        self.assertIn('handoff vfx --from animator --scene 3\n', self.run_kit('save', 'animator', 'scene 3 version 1'))
        self.assertNotIn('Could come next: VFX', self.run_kit('status'))
        self.assertIn('Next scene', self.options('vfx', 'scene 1 version 1'))  # scene 2 is in this very chat
        self.ok('vfx', 'scene 1 version 1')
        self.assertIn('Running in their own chats: VFX', self.run_kit('status'))
        self.assertIn('# Handout: VFX, scene 2', self.run_kit('open', 'vfx'))
        self.ok('vfx', 'scene 2 version 1')
        self.assertNotIn('Running in their own chats', self.run_kit('status'))
        self.ok('sound', 'scene 1 version 1', 'scene 2 version 1')
        self.run_kit('handoff', 'render', '--from', 'sound')
        self.run_kit('handoff', 'render', '--from', 'sound', '--scene', '1')  # scene 2 stays in the chat before
        self.assertNotIn('Next scene', self.options('render', 'scene 1 version 1'))

    def test_a_scene_without_effects_stays_finished(self):
        self.start()
        self.plan(1, 2)
        self.ok('animator', 'scene 1 version 1', 'scene 2 version 1')
        self.ok('render', 'scene 1 version 1')
        self.ok('vfx', 'scene 2 version 1')
        self.assertIn('1 finished', self.run_kit('status'))
        self.assertNotIn('Next scene', self.options('vfx', 'scene 2 version 2'))
        self.assertIn('The end of the film', self.ok('render', 'scene 2 version 1'))

    def test_a_program_stays_with_a_role_that_still_works(self):
        self.start()
        self.plan(1, 2)
        for n in '12':
            self.run_kit('handoff', 'vfx', '--from', 'director', '--scene', n)
        self.run_kit('use', 'blender', 'vfx')
        self.ok('vfx', 'scene 1 version 1')
        self.assertIn('Blender is still reserved for VFX', self.run_kit('handoff', 'sound', '--from', 'vfx'))
        self.assertIn('in use: Blender', self.run_kit('status'))
        self.ok('vfx', 'scene 2 version 1')
        self.assertNotIn('still reserved', self.run_kit('handoff', 'sound', '--from', 'vfx'))
        self.assertNotIn('in use', self.run_kit('status'))

    def test_a_file_replaced_during_the_work_is_pointed_out(self):
        self.start()
        self.plan(1)
        self.ok('animator', 'scene 1 version 1')
        self.run_kit('handoff', 'vfx', '--from', 'animator')
        self.ok('animator', 'scene 1 version 2')
        self.assertIn('Careful: made before Animator, scene 1 version 2', self.run_kit('save', 'vfx', 'scene 1 version 1'))
        self.assertNotIn('Careful', self.ok('vfx', 'scene 1 version 1'))  # shown with that remark, and the user said yes
        self.assertNotIn('Careful', self.run_kit('save', 'vfx', 'scene 1 version 2'))  # it has read the line above

    def test_an_old_version_that_still_fits_gets_its_options(self):
        self.start()
        self.plan(1)
        self.ok('animator', 'scene 1 version 1')
        self.assertNotIn('options', self.ok('vfx', 'scene 1 version 1'))
        self.ok('animator', 'scene 1 version 2')
        self.assertIn('handoff sound --from vfx', self.run_kit('save', 'vfx', 'scene 1 version 1'))
        self.assertIn('handoff sound --from vfx', self.ok('vfx', 'scene 1 version 1'))

    def test_a_scene_is_one_thing_however_a_role_calls_it(self):
        self.start()
        self.plan(1)
        self.ok('vfx', 'scene 1 effects version 1')
        self.ok('sound', 'scene 1 sound version 1')
        self.ok('vfx', 'scene 1 version 2')
        self.assertIn('check again: Sound Engineer & Font Animation, scene 1 sound version 1', self.run_kit('status'))
        self.assertNotIn('effects version 1', self.run_kit('open', 'render'))


if __name__ == '__main__':
    unittest.main()
