"""Synthetic TOC tests. No private manuscript fixtures or native application required."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'audit_toc.py'
spec = importlib.util.spec_from_file_location('audit_toc', SCRIPT)
toc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(toc)


def page(physical, label, text, **frame):
    return {'physical': physical, 'label': label, 'frames': [{'id': physical, 'text': text, **frame}]}


def snapshot(entries, *pages):
    return {'entries': [{'title': t, 'page': p} for t, p in entries],
            'pages': [page(1, 'i', 'Contents'), *pages], 'modifiedBefore': True, 'modifiedAfter': True}


class TOCTests(unittest.TestCase):
    def test_correct_and_mismatch(self):
        r = toc.audit(snapshot([('Alpha', '1'), ('Beta', '2')], page(2, '1', 'Alpha\rBody'), page(3, '3', 'Beta\r')), {1})
        self.assertEqual([e['status'] for e in r['entries']], ['correct', 'mismatch'])
        self.assertEqual(r['entries'][1]['delta'], 1)
        self.assertFalse(r['scope']['document_changed_by_audit'])

    def test_duplicates_use_context_not_claimed_numbers(self):
        s = snapshot([('First', '100'), ('Introduction', '999'), ('Second', '200'), ('Introduction', '1'), ('End', '300')],
                     page(2, '1', 'First\rIntroduction\r'), page(3, '2', 'Second\rIntroduction\r'), page(4, '3', 'End\r'))
        r = toc.audit(s, {1})
        self.assertEqual([e['physical_page'] for e in r['entries']], [2, 2, 3, 3, 4])

    def test_unanchored_duplicate_is_ambiguous_even_if_claim_matches(self):
        r = toc.audit(snapshot([('Introduction', '2')], page(2, '1', 'Introduction'), page(3, '2', 'Introduction')), {1})
        self.assertEqual(r['entries'][0]['status'], 'ambiguous')
        self.assertNotIn('actual_page', r['entries'][0])

    def test_same_page_duplicates_have_one_page_answer(self):
        r = toc.audit(snapshot([('Alpha', '2')], page(2, '2', 'Alpha\rAlpha\r')), {1})
        self.assertEqual(r['entries'][0]['status'], 'correct')
        self.assertEqual(len(r['entries'][0]['candidates'][0]['locations']), 2)

    def test_roman_prefixed_and_restarted_labels(self):
        s = snapshot([('Preface', 'iv'), ('Opening', '1'), ('Appendix', 'A-1')], page(2, 'iv', 'Preface'), page(3, '1', 'Opening'), page(4, 'A-1', 'Appendix'))
        r = toc.audit(s, {1})
        self.assertEqual(r['summary']['correct'], 3)
        self.assertNotIn('delta', r['entries'][0])
        r = toc.audit(snapshot([('Preface', '4')], page(2, 'iv', 'Preface')), {1})
        self.assertEqual(r['entries'][0]['status'], 'mismatch')

    def test_toc_page_is_never_a_target(self):
        s = snapshot([('Missing', '1')], page(2, '1', 'Body'))
        s['pages'][0]['frames'][0]['text'] = 'Missing'
        self.assertEqual(toc.audit(s, {1})['entries'][0]['status'], 'not_found')
        with self.assertRaises(toc.InputError):
            toc.audit(s, {1}, {1, 2})

    def test_no_prose_substring_success(self):
        s = snapshot([('Introduction', '1')], page(2, '1', 'An Introduction to the methods.'))
        self.assertEqual(toc.audit(s, {1})['summary']['not_found'], 1)

    def test_normalization_preserves_words_and_punctuation(self):
        self.assertNotEqual(toc.normalize('re-cover'), toc.normalize('recover'))
        self.assertNotEqual(toc.normalize('A B'), toc.normalize('AB'))
        s = snapshot([('I. “Mind” — Growth', '1')], page(2, '1', 'I. "Mi\ufeffnd" -\nGrowth\r'))
        self.assertEqual(toc.audit(s, {1})['summary']['correct'], 1)

    def test_native_nonprinting_prefix_is_comparison_only(self):
        self.assertEqual(toc.normalize('\x16II. Heading'), toc.normalize('II. Heading'))
        self.assertNotEqual(toc.normalize('A\x16B'), toc.normalize('AB'))
        self.assertNotEqual(toc.normalize('A-B'), toc.normalize('AB'))

    def test_cross_page_heading_uses_original_start(self):
        s = snapshot([('A long heading', '7')],
                     page(2, '7', 'A long ', story=9, start=0, end=7, starts_mid_paragraph=False, ends_mid_paragraph=True),
                     page(3, '8', 'heading\rBody', story=9, start=7, end=19, starts_mid_paragraph=True, ends_mid_paragraph=False))
        e = toc.audit(s, {1})['entries'][0]
        self.assertEqual(e['status'], 'correct')
        self.assertEqual(e['physical_page'], 2)

    def test_cross_frame_join_requires_native_continuity(self):
        for second_start in (8, None):
            s = snapshot([('A long heading', '7')],
                         page(2, '7', 'A long ', story=9, start=0, end=7, starts_mid_paragraph=False, ends_mid_paragraph=True),
                         page(3, '8', 'heading\r', story=9, starts_mid_paragraph=True, ends_mid_paragraph=False))
            if second_start is not None:
                s['pages'][2]['frames'][0]['start'] = second_start
            self.assertEqual(toc.audit(s, {1})['summary']['not_found'], 1)

    def test_continuation_fragment_is_not_a_fresh_heading(self):
        s = snapshot([('heading', '8')], page(2, '8', 'heading\r', starts_mid_paragraph=True, ends_mid_paragraph=False))
        self.assertEqual(toc.audit(s, {1})['summary']['not_found'], 1)

    def test_unparsed_lines_reported_and_explicit_ignore(self):
        s = {'pages': [page(1, 'i', 'Contents'), page(2, '1', 'Alpha')],
             'tocStories': [{'id': 2, 'text': 'Contents\rAlpha\t1\rUnclear page number\r'}]}
        r = toc.audit(s, {1}, ignore_lines=['Contents'])
        self.assertEqual(r['summary']['unparsed_toc_lines'], 1)
        self.assertEqual(r['summary']['correct'], 1)

    def test_dot_leaders_and_multiline_native_paragraph(self):
        s = {'pages': [page(1, 'i', 'TOC'), page(2, '1', 'A long\nheading\r')],
             'tocStories': [{'text': 'A long\nheading\t1\rOther ... A-2\r'}]}
        r = toc.audit(s, {1})
        self.assertEqual(r['entries'][0]['status'], 'correct')
        self.assertEqual(r['entries'][1]['toc_page'], 'A-2')

    def test_partial_or_invalid_page_scope_rejected(self):
        s = snapshot([('Alpha', '1')], page(2, '1', 'Alpha'))
        for scope in ({99}, set()):
            with self.assertRaises(toc.InputError):
                toc.audit(s, {1}, scope)
        for value in ('0', '3-1', 'bad', ''):
            with self.assertRaises(toc.InputError):
                toc.page_set(value)
        self.assertEqual(toc.page_set('1,3-4'), {1, 3, 4})

    def test_duplicate_physical_pages_and_unknown_schema_rejected(self):
        s = snapshot([('Alpha', '1')], page(1, '1', 'Alpha'))
        with self.assertRaises(toc.InputError):
            toc.audit(s, {1})
        s['schema_version'] = 99
        with self.assertRaises(toc.InputError):
            toc.audit(s, {1})

    def test_out_of_order_unique_headings_reported(self):
        r = toc.audit(snapshot([('Beta', '2'), ('Alpha', '1')], page(2, '1', 'Alpha'), page(3, '2', 'Beta')), {1})
        self.assertTrue(r['order_issues'])
        self.assertTrue(r['warnings'])

    def test_capture_state_change_is_warning(self):
        s = snapshot([('Alpha', '1')], page(2, '1', 'Alpha')); s['modifiedAfter'] = False
        # State change cannot be silently described as a consistent read.
        self.assertTrue(toc.audit(s, {1})['warnings'])

    def test_cli_exit_codes_csv_safety_and_input_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = root / 'source.json'
            s = snapshot([('=Title', '1')], page(2, '1', '=Title'))
            source.write_text(json.dumps(s)); original = source.read_bytes()
            cmd = [sys.executable, str(SCRIPT), '--snapshot', str(source), '--toc-pages', '1', '--output-prefix', str(root / 'report')]
            good = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertIn("'=Title", (root / 'report.csv').read_text(encoding='utf-8-sig'))
            self.assertEqual(source.read_bytes(), original)
            s['entries'][0]['page'] = '8'; source.write_text(json.dumps(s))
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)
            cmd[-1] = str(root / 'source')
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)


if __name__ == '__main__':
    unittest.main()
