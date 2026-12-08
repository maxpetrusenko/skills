"""Tests for skill validators. Run: python3 -m unittest discover -s tests"""
import importlib.util, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPL = os.environ.get('VALIDATE_EXPLAINER') or os.path.join(ROOT, 'skills/explainer-visuals/scripts/validate-explainer.py')
FRONT = os.environ.get('VALIDATE_FRONTEND') or os.path.join(ROOT, 'scripts/validate-frontend.py')


_TMP = []


def mkdtemp():
    d = tempfile.mkdtemp(); _TMP.append(d); return d


def tearDownModule():
    for d in _TMP:
        shutil.rmtree(d, ignore_errors=True)


def read(path):
    with open(path) as f:
        return f.read()


def write(path, body):
    with open(path, 'w') as f:
        f.write(body)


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
    d = mkdtemp()
    for rel, body in files.items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); write(p, body)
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


    def test_smoke_load_removes_its_tmpdir_even_on_error(self):
        import tempfile as tf
        m = smoke_mod()
        before = {d for d in os.listdir(tf.gettempdir()) if d.startswith('smoke-load-')}
        def boom(*a, **k): raise RuntimeError('claude missing')
        m.run = boom
        with self.assertRaises(RuntimeError):
            m.main()
        after = {d for d in os.listdir(tf.gettempdir()) if d.startswith('smoke-load-')}
        self.assertEqual(after - before, set())


class CheckSkills(unittest.TestCase):
    def test_list_form_allowed_tools_fails(self):
        d = mkdtemp(); s = os.path.join(d, 'demo'); os.makedirs(s)
        base = '---\nname: demo\ndescription: d\n%s---\n' + 'body text ' * 60
        write(os.path.join(s, 'SKILL.md'), base % 'allowed-tools:\n  - Read\n  - Write\n')
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts/check-skills.py'), d], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1); self.assertIn('allowed-tools must be one comma-separated line', p.stdout)
        write(os.path.join(s, 'SKILL.md'), base % 'allowed-tools: Read, Write\n')
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts/check-skills.py'), d], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout)


CHECK = os.environ.get('CHECK_SKILLS') or os.path.join(ROOT, 'scripts/check-skills.py')


def skills_dir(files):
    d = mkdtemp()
    for rel, body in files.items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        write(p, body)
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


class CheckSkillsReview(unittest.TestCase):
    """Gemini review v2 findings 1, 7, 8."""
    FM = '---\nname: demo\ndescription: d\n%s---\n'

    def test_hash_comment_in_allowed_tools_fails(self):  # finding 1
        rc, out = run_check(skills_dir({'demo/SKILL.md': self.FM % 'allowed-tools: Read # parse, Write # docs\n' + BODY}))
        self.assertEqual(rc, 1); self.assertIn('allowed-tools contains "#"', out)

    def test_clean_allowed_tools_passes(self):
        self.assertEqual(run_check(skills_dir({'demo/SKILL.md': self.FM % 'allowed-tools: Read, Write\n' + BODY}))[0], 0)

    def test_example_marker_skips_path_rule(self):  # finding 7
        body = 'See `scripts/example.py` in your project.\n' + BODY
        self.assertEqual(run_check(skills_dir({'demo/SKILL.md': (self.FM % '') + body}))[0], 1)
        rc, out = run_check(skills_dir({'demo/SKILL.md': (self.FM % '') + '<!-- check-skills: example-paths -->\n' + body}))
        self.assertEqual(rc, 0, out)

    def test_crlf_frontmatter_passes(self):  # finding 8
        txt = ((self.FM % '') + BODY).replace('\n', '\r\n')
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'demo'))
            with open(os.path.join(d, 'demo', 'SKILL.md'), 'w', newline='') as f:
                f.write(txt)
            rc, out = run_check(d)
        self.assertEqual(rc, 0, out)

    def test_four_backtick_fence_hides_inner_fence_paths(self):  # finding 8
        body = '````\n```\nx\n```\nsee `references/gone.md`\n````\n' + BODY
        rc, out = run_check(skills_dir({'demo/SKILL.md': (self.FM % '') + body}))
        self.assertEqual(rc, 0, out)

    def test_near_duplicate_detection_is_deterministic(self):  # finding 8
        words = ['w%d' % i for i in range(400)]
        a = ' '.join(words); b = ' '.join(words[:200] + ['changed'] + words[201:])
        d = skills_dir({'one/SKILL.md': '---\nname: one\ndescription: d\n---\n' + a, 'two/SKILL.md': '---\nname: two\ndescription: d\n---\n' + b})
        outs = set()
        for seed in ('1', '2', '3', '4', '5', '6'):
            p = subprocess.run([sys.executable, '-I', CHECK, d], capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED=seed))
            outs.add((p.returncode, p.stdout))
        self.assertEqual(len(outs), 1, outs); self.assertEqual(outs.pop()[0], 1)

    def test_retained_dir_still_gets_credential_check(self):  # finding 8
        rc, out = run_check(skills_dir({'kept/RETAINED.md': 'x', 'kept/data/auth_token.json': '{}'}))
        self.assertEqual(rc, 1); self.assertIn('credential-looking file', out)

    def test_nested_skill_frontmatter_is_checked(self):  # finding 8
        rc, out = run_check(skills_dir({'bundle/a/SKILL.md': '---\nname: a\n---\nx'}))
        self.assertEqual(rc, 1); self.assertIn('frontmatter missing description', out)

    def test_nested_symlink_fails(self):  # finding 8
        d = skills_dir({'kept/RETAINED.md': 'x', 'kept/real.txt': 'x'})
        os.symlink('/nonexistent', os.path.join(d, 'kept', 'link'))
        rc, out = run_check(d)
        self.assertEqual(rc, 1); self.assertIn('symlink', out)


class ValidatorsReview(unittest.TestCase):
    """Gemini review v2 finding 9."""
    def test_dark_page_via_css_variable_fails_light_theme(self):
        html = GOOD_E.replace('body{background:#fafaf7;font-family:"Fraunces",serif}', ':root{--bg:#0f1117} body{background:var(--bg);font-family:"Fraunces",serif}')
        rc, out = run(EXPL, html); self.assertEqual(rc, 1); self.assertIn('light_theme', out)

    def test_four_and_five_digit_hex_do_not_crash(self):
        rc, out = run(EXPL, GOOD_E.replace('#fafaf7', '#1234')); self.assertIn(rc, (0, 1)); self.assertNotIn('Traceback', out)
        rc, out = run(EXPL, GOOD_E.replace('#fafaf7', '#12345')); self.assertIn(rc, (0, 1)); self.assertNotIn('Traceback', out)

    def test_font_variable_resolving_to_system_font_fails(self):
        html = GOOD_E.replace('font-family:"Fraunces",serif', 'font-family:var(--font-body),sans-serif').replace('<style>', '<style>:root{--font-body:system-ui}')
        rc, out = run(EXPL, html); self.assertEqual(rc, 1); self.assertIn('named_typeface', out)

    def test_font_variable_resolving_to_named_font_passes(self):
        html = GOOD_E.replace('font-family:"Fraunces",serif', 'font-family:var(--font-body),sans-serif').replace('<style>', '<style>:root{--font-body:"Fraunces"}')
        self.assertEqual(run(EXPL, html)[0], 0)

    def test_url_fragment_and_prose_hex_are_not_colors(self):
        html = GOOD_E + '<a href="#a0f5ff">jump</a><p>issue #8b5cf6 in prose</p>'
        rc, out = run(EXPL, html); self.assertEqual(rc, 0, out)
        rc, out = run(FRONT, GOOD_F + '<a href="#8b5cf6">x</a><p>#a78bfa</p>'); self.assertEqual(rc, 0, out)

    def test_purple_in_style_attribute_still_fails(self):
        rc, out = run(EXPL, GOOD_E + '<i style="color:#8b5cf6">x</i>'); self.assertEqual(rc, 1); self.assertIn('no_purple', out)

    def test_plain_white_via_rgb_or_variable_fails(self):
        rc, out = run(FRONT, GOOD_F.replace('background:var(--sand)', 'background:rgb(255,255,255)')); self.assertEqual(rc, 1); self.assertIn('background', out)
        html = GOOD_F.replace(':root{', ':root{--paper:#ffffff;').replace('background:var(--sand)', 'background:var(--paper)')
        rc, out = run(FRONT, html); self.assertEqual(rc, 1); self.assertIn('background', out)


class Wiring(unittest.TestCase):
    def test_skills_require_self_check(self):
        for skill, script in (('explainer-visuals', 'validate-explainer.py'), ('plugin-authoring', 'validate-plugin.py')):
            text = read(os.path.join(ROOT, 'skills', skill, 'SKILL.md'))
            self.assertIn('Required self-check', text)
            self.assertIn(script, text)
            self.assertTrue(os.access(os.path.join(ROOT, 'skills', skill, 'scripts', script), os.X_OK))


if __name__ == '__main__':
    unittest.main()
