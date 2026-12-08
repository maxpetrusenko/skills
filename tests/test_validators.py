"""Tests for skill validators. Run: python3 -m unittest discover -s tests"""
import importlib.util, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPL = os.path.join(ROOT, 'skills/explainer-visuals/scripts/validate-explainer.py')
FRONT = os.path.join(ROOT, 'scripts/validate-frontend.py')


def run(script, html):
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
        f.write(html)
    try:
        p = subprocess.run([sys.executable, '-I', script, f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    return p.returncode, p.stdout


GOOD_E = '''<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{background:#fafaf7;font-family:"Fraunces",serif}</style>
<p>QUEUE / LATENCY</p><h1>Retries now run in a queue</h1><p>4.2 s to 0.9 s</p>'''
GOOD_F = '''<!doctype html><meta name="viewport" content="width=device-width">
<style>:root{--ink:#2b1d14;--clay:#c2623a;--sand:#efe3d0}
body{background:var(--sand);font-family:"Cormorant Garamond",serif;color:var(--ink)}
h2{font-family:"Work Sans",sans-serif}
.card{animation:rise .6s ease both;animation-delay:.2s}@keyframes rise{from{opacity:0}to{opacity:1}}</style>'''


class Explainer(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(run(EXPL, GOOD_E)[0], 0)

    def test_dark_theme_fails(self):
        rc, out = run(EXPL, GOOD_E.replace('#fafaf7', '#0f1117'))
        self.assertEqual(rc, 1); self.assertIn('light_theme', out)

    def test_system_font_fails(self):
        rc, out = run(EXPL, GOOD_E.replace('"Fraunces",serif', 'system-ui,sans-serif'))
        self.assertEqual(rc, 1); self.assertIn('named_typeface', out)

    def test_purple_and_emoji_fail(self):
        rc, out = run(EXPL, GOOD_E + '<i style="color:#8b5cf6">\U0001F680</i>')
        self.assertEqual(rc, 1); self.assertIn('no_purple', out); self.assertIn('no_emoji', out)

    def test_em_dash_in_copy_fails(self):
        rc, out = run(EXPL, GOOD_E + '<p>fast \u2014 faster</p>')
        self.assertEqual(rc, 1); self.assertIn('no_dashes', out)

    def test_mixed_case_eyebrow_passes(self):
        self.assertEqual(run(EXPL, GOOD_E.replace('QUEUE / LATENCY', 'Queue / Latency'))[0], 0)


class Frontend(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(run(FRONT, GOOD_F)[0], 0)

    def test_single_family_fails(self):
        rc, out = run(FRONT, GOOD_F.replace('"Work Sans",sans-serif', '"Cormorant Garamond",serif'))
        self.assertEqual(rc, 1); self.assertIn('two_distinct_families', out)

    def test_no_stagger_fails(self):
        rc, out = run(FRONT, GOOD_F.replace('animation:rise .6s ease both;animation-delay:.2s', 'animation:rise 1s').replace('.6s', '1s'))
        self.assertEqual(rc, 1); self.assertIn('staggered_delay', out)

    def test_shorthand_delay_passes(self):
        self.assertEqual(run(FRONT, GOOD_F.replace('animation:rise .6s ease both;animation-delay:.2s', 'animation:rise .6s ease .2s both'))[0], 0)

    def test_cliche_font_fails(self):
        rc, out = run(FRONT, GOOD_F.replace('"Cormorant Garamond",serif;color', 'Inter,sans-serif;color'))
        self.assertEqual(rc, 1); self.assertIn('no_cliche_fonts', out)


class FrontendUi(unittest.TestCase):
    def test_emoji_fails(self):
        rc, out = run(FRONT, GOOD_F + '<p>\U0001F3A8</p>')
        self.assertEqual(rc, 1); self.assertIn('no_emoji', out)

    def test_button_needs_pointer_and_hover(self):
        rc, out = run(FRONT, GOOD_F + '<button>Join</button>')
        self.assertEqual(rc, 1); self.assertIn('cursor_pointer', out); self.assertIn('hover_feedback', out)
        self.assertEqual(run(FRONT, GOOD_F + '<style>button{cursor:pointer}button:hover{opacity:.8}</style><button>Join</button>')[0], 0)


PLUG = os.path.join(ROOT, 'skills/plugin-authoring/scripts/validate-plugin.py')


def plugin(files):
    d = tempfile.mkdtemp()
    for rel, body in files.items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(body)
    p = subprocess.run([sys.executable, '-I', PLUG, d], capture_output=True, text=True)
    return p.returncode, p.stdout


class Plugin(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(plugin({'.claude-plugin/plugin.json': '{"name":"demo"}', 'commands/a.md': 'x'})[0], 0)

    def test_missing_manifest_fails(self):
        rc, out = plugin({'commands/a.md': 'x'}); self.assertEqual(rc, 1); self.assertIn('plugin.json', out)

    def test_components_inside_manifest_dir_fail(self):
        rc, out = plugin({'.claude-plugin/plugin.json': '{"name":"demo"}', '.claude-plugin/commands/a.md': 'x'})
        self.assertEqual(rc, 1); self.assertIn('inside .claude-plugin', out)

    def test_standard_path_field_fails(self):
        rc, out = plugin({'.claude-plugin/plugin.json': '{"name":"demo","commands":"./commands"}', 'commands/a.md': 'x'})
        self.assertEqual(rc, 1); self.assertIn('standard path', out)


SMOKE = os.path.join(ROOT, 'scripts/smoke-load.py')


def smoke_mod():
    spec = importlib.util.spec_from_file_location('smoke_load', SMOKE)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


class SmokeParsing(unittest.TestCase):
    def test_init_skills(self):
        m = smoke_mod()
        self.assertEqual(m.init_skills('{"type":"system","subtype":"init","skills":["a","b"]}'), ['a', 'b'])
        self.assertIsNone(m.init_skills('{"type":"assistant"}'))

    def test_skill_outcome(self):
        m = smoke_mod()
        use = '{"message":{"content":[{"type":"tool_use","id":"t1","name":"Skill","input":{"skill":"x"}}]}}'
        ok = '{"message":{"content":[{"type":"tool_result","tool_use_id":"t1","content":"Launching skill: x","is_error":null}]}}'
        bad = '{"message":{"content":[{"type":"tool_result","tool_use_id":"t1","content":"Execute skill: x","is_error":true}]}}'
        self.assertEqual(m.skill_outcome(use + '\n' + ok, 'x'), 'loaded')
        self.assertEqual(m.skill_outcome(use + '\n' + bad, 'x'), 'error')
        self.assertEqual(m.skill_outcome(ok, 'x'), 'not-called')


class CheckSkills(unittest.TestCase):
    def test_list_form_allowed_tools_fails(self):
        d = tempfile.mkdtemp(); s = os.path.join(d, 'demo'); os.makedirs(s)
        base = '---\nname: demo\ndescription: d\n%s---\n' + 'body text ' * 60
        open(os.path.join(s, 'SKILL.md'), 'w').write(base % 'allowed-tools:\n  - Read\n  - Write\n')
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts/check-skills.py'), d], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1); self.assertIn('allowed-tools must be one comma-separated line', p.stdout)
        open(os.path.join(s, 'SKILL.md'), 'w').write(base % 'allowed-tools: Read, Write\n')
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts/check-skills.py'), d], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout)


CHECK = os.path.join(ROOT, 'scripts/check-skills.py')
POINT = os.path.join(ROOT, 'scripts/check-pointers.py')


def skills_dir(files):
    d = tempfile.mkdtemp()
    for rel, body in files.items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w') as f: f.write(body)
    return d


def run_check(d):
    p = subprocess.run([sys.executable, '-I', CHECK, d], capture_output=True, text=True)
    return p.returncode, p.stdout


BODY = 'body text ' * 60


class DanglingPath(unittest.TestCase):
    def fm(self, extra=''):
        return '---\nname: demo\ndescription: d\n---\n' + extra + BODY

    def test_dangling_backtick_path_fails(self):
        rc, out = run_check(skills_dir({'demo/SKILL.md': self.fm('See `references/gone.md`.\n')}))
        self.assertEqual(rc, 1); self.assertIn('referenced path missing: references/gone.md', out)

    def test_dangling_link_fails(self):
        rc, out = run_check(skills_dir({'demo/SKILL.md': self.fm('See [x](scripts/gone.sh).\n')}))
        self.assertEqual(rc, 1); self.assertIn('scripts/gone.sh', out)

    def test_existing_path_passes(self):
        rc, out = run_check(skills_dir({'demo/SKILL.md': self.fm('See `references/here.md`.\n'), 'demo/references/here.md': 'x'}))
        self.assertEqual(rc, 0, out)

    def test_path_inside_code_fence_is_an_example(self):
        rc, out = run_check(skills_dir({'demo/SKILL.md': self.fm('```\nreferences/gone.md\n```\n')}))
        self.assertEqual(rc, 0, out)


class RetainedDirs(unittest.TestCase):
    def test_dir_without_skill_md_fails(self):
        rc, out = run_check(skills_dir({'orphan/tool.py': 'print(1)'}))
        self.assertEqual(rc, 1); self.assertIn('no SKILL.md', out)

    def test_retained_marker_passes(self):
        self.assertEqual(run_check(skills_dir({'orphan/tool.py': 'print(1)', 'orphan/RETAINED.md': 'kept'}))[0], 0)

    def test_nested_bundle_passes(self):
        self.assertEqual(run_check(skills_dir({'bundle/a/SKILL.md': '---\nname: a\ndescription: d\n---\n'}))[0], 0)


class Pointers(unittest.TestCase):
    def load(self):
        spec = importlib.util.spec_from_file_location('check_pointers', POINT)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

    def tree(self, targets, body):
        files = {}
        m = self.load()
        for n in m.POINTER_SKILLS:
            files[f'{n}/SKILL.md'] = f'---\nname: {n}\ndescription: d\nlint-targets: {targets}\n---\n{body}'
        return skills_dir(files)

    def test_pass(self):
        m = self.load(); d = self.tree('eslint-plugin-foo', 'use `eslint-plugin-foo`')
        self.assertEqual(m.check(d), ([], []))

    def test_target_not_named_in_body_fails(self):
        m = self.load(); fails, _ = m.check(self.tree('eslint-plugin-foo', 'no mention'))
        self.assertTrue(any('not named in the body' in f for f in fails))

    def test_missing_lint_targets_fails(self):
        m = self.load(); d = skills_dir({f'{n}/SKILL.md': f'---\nname: {n}\ndescription: d\n---\nx' for n in m.POINTER_SKILLS})
        self.assertTrue(any('lint-targets missing' in f for f in m.check(d)[0]))

    def test_online_404_fails_and_200_passes(self):
        m = self.load(); d = self.tree('eslint-plugin-foo', 'use `eslint-plugin-foo`')
        import urllib.error
        def nf(u): raise urllib.error.HTTPError(u, 404, 'nf', {}, None)
        self.assertTrue(any('not found on npm' in f for f in m.check(d, True, nf)[0]))
        self.assertEqual(m.check(d, True, lambda u: 200)[0], [])

    def test_real_repo_pointers_are_well_formed(self):
        m = self.load(); self.assertEqual(m.check(os.path.join(ROOT, 'skills'))[0], [])


class Wiring(unittest.TestCase):
    def test_skills_require_self_check(self):
        for skill, script in (('explainer-visuals', 'validate-explainer.py'), ('plugin-authoring', 'validate-plugin.py')):
            text = open(os.path.join(ROOT, 'skills', skill, 'SKILL.md')).read()
            self.assertIn('Required self-check', text)
            self.assertIn(script, text)
            self.assertTrue(os.access(os.path.join(ROOT, 'skills', skill, 'scripts', script), os.X_OK))


if __name__ == '__main__':
    unittest.main()
