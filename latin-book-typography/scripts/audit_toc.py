#!/usr/bin/env python3
"""Read-only TOC pagination audit from a composed-page JSON snapshot. Standard library only."""
import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


class InputError(ValueError):
    """The snapshot or requested scope cannot be audited."""


def normalize(text):
    """Comparison only: retain punctuation and word boundaries; never rewrite source text."""
    text = unicodedata.normalize('NFKC', text).casefold()
    # Native text snapshots can prefix headings with a nonprinting U+0016 marker.
    # Ignore only that leading marker; preserve interior controls and punctuation.
    text = text.lstrip('\x16')
    for char in ('\ufeff', '\u200b', '\u00ad'):
        text = text.replace(char, '')
    text = text.translate(str.maketrans({'‘': "'", '’': "'", '“': '"', '”': '"',
                                       '–': '-', '—': '-', '\u2028': ' ', '\u2029': ' '}))
    return re.sub(r'\s+', ' ', text).strip()


def page_set(value):
    """Parse physical pages, e.g. 1,3-8; printed labels are never interpreted here."""
    pages = set()
    try:
        for part in value.split(','):
            ends = [int(x) for x in part.strip().split('-')]
            if len(ends) not in (1, 2) or min(ends) < 1:
                raise ValueError()
            first, last = ends[0], ends[-1]
            if first > last or last - first > 100000:
                raise ValueError()
            pages.update(range(first, last + 1))
    except (ValueError, AttributeError):
        raise InputError('Use positive physical page ranges such as 1,3-8') from None
    if not pages:
        raise InputError('Empty physical page range')
    return pages


def validate_pages(snapshot):
    if snapshot.get('schema_version', 1) != 1:
        raise InputError('Unsupported snapshot schema_version')
    pages = snapshot.get('pages')
    if not isinstance(pages, list) or not pages:
        raise InputError('Snapshot needs a nonempty pages array')
    seen = set()
    for p in pages:
        if not isinstance(p, dict):
            raise InputError('Each page must be an object')
        number = p.get('physical')
        if type(number) is not int or number < 1 or number in seen:
            raise InputError('Physical pages must be positive, unique integers')
        seen.add(number)
        if not isinstance(p.get('label'), str) or not p['label'].strip():
            raise InputError('Each page needs its native, nonempty string label')
        if not isinstance(p.get('frames'), list):
            raise InputError('Each page needs a frames array')
        for f in p['frames']:
            if not isinstance(f, dict) or not isinstance(f.get('text'), str):
                raise InputError('Each frame needs string text')
            for field in ('start', 'end'):
                if field in f and (type(f[field]) is not int or f[field] < 0):
                    raise InputError('Frame offsets must be nonnegative integers')
            if 'start' in f and 'end' in f and f['end'] < f['start']:
                raise InputError('Frame end precedes start')
            for field in ('starts_mid_paragraph', 'ends_mid_paragraph'):
                if field in f and type(f[field]) is not bool:
                    raise InputError('Frame continuation flags must be booleans')
    return sorted(pages, key=lambda p: p['physical'])


def read_entries(snapshot, ignore_lines=()):
    entries, unparsed = [], []
    ignored = set(ignore_lines)
    if 'entries' in snapshot:
        if not isinstance(snapshot['entries'], list):
            raise InputError('entries must be an array')
        rows = snapshot['entries']
        for i, row in enumerate(rows, 1):
            if not isinstance(row, dict) or not isinstance(row.get('title'), str):
                raise InputError('Each structured TOC entry needs a string title')
            label = row.get('toc_page', row.get('page'))
            if not isinstance(label, str) or not row['title'].strip() or not label.strip():
                raise InputError('TOC titles and native page labels must be nonempty strings')
            entries.append({'index': i, 'title': row['title'].strip(), 'toc_page': label.strip()})
    else:
        stories = snapshot.get('tocStories')
        if not isinstance(stories, list) or not stories:
            raise InputError('Provide entries or nonempty tocStories')
        for story in stories:
            if not isinstance(story, dict) or not isinstance(story.get('text'), str):
                raise InputError('Each TOC story needs string text')
            text = story['text']
            # InDesign uses CR for paragraphs; LF can be an intentional heading line break.
            lines = text.split('\r') if '\r' in text else text.splitlines()
            for line_number, raw in enumerate(lines, 1):
                line = raw.strip()
                if not line or line in ignored:
                    continue
                title, sep, label = line.rpartition('\t')
                if not sep:
                    match = re.fullmatch(r'(.+?)\s+[.·…]{2,}\s*(\S+)', line)
                    if match:
                        title, label = match.groups()
                if not title.strip() or not label.strip() or any(c.isspace() for c in label.strip()):
                    unparsed.append({'story': story.get('id'), 'line': line_number, 'text': raw})
                    continue
                entries.append({'index': len(entries) + 1, 'title': title.strip(),
                                'toc_page': label.strip(), 'toc_story': story.get('id'), 'toc_line': line_number})
    if not entries:
        raise InputError('No TOC entries parsed; supply structured entries or tab-separated paragraphs')
    return entries, unparsed


def paragraphs(pages):
    """Join frame fragments only with explicit native continuity evidence, never proximity alone."""
    streams = defaultdict(list)
    for page in pages:
        for i, frame in enumerate(page['frames']):
            key = ('story', frame['story']) if frame.get('story') is not None else ('frame', page['physical'], i)
            streams[key].append((page, frame))
    result, incomplete = [], []
    for frames in streams.values():
        frames.sort(key=lambda pf: (pf[1].get('start', float('inf')), pf[0]['physical']))
        carry = None
        for page, frame in frames:
            parts = frame['text'].split('\r')
            location = {'physical': page['physical'], 'label': page['label'],
                        'frame': frame.get('id'), 'story': frame.get('story'),
                        'boundary_evidence': 'native_continuity' if all(k in frame for k in
                            ('starts_mid_paragraph', 'ends_mid_paragraph')) else 'frame_delimited'}
            can_join = (carry is not None and frame.get('starts_mid_paragraph') is True
                        and type(frame.get('start')) is int and carry['end'] == frame['start'])
            if carry and not can_join:
                incomplete.append(carry['text']); carry = None
            for i, part in enumerate(parts):
                first, last = i == 0, i == len(parts) - 1
                starts = not (first and frame.get('starts_mid_paragraph') is True)
                text, origin = part, {**location, 'paragraph': i}
                if first and can_join:
                    text = carry['text'] + part
                    origin, starts = carry['origin'], carry['starts']
                    carry = None
                continues = last and frame.get('ends_mid_paragraph') is True
                if continues:
                    carry = {'text': text, 'origin': origin, 'starts': starts, 'end': frame.get('end')}
                elif text.strip():
                    if starts:
                        result.append({'text': text, **origin})
                    else:
                        incomplete.append(text)
        if carry:
            incomplete.append(carry['text'])
    return result, incomplete


def within_anchors(candidate, lower, upper):
    """Use within-frame paragraph order on shared pages; never invent inter-frame reading order."""
    def allowed(location, bound, is_lower):
        if bound is None:
            return True
        a, b = candidate['physical'], bound['physical']
        if a != b:
            return a > b if is_lower else a < b
        if len(bound['locations']) == 1:
            anchor = bound['locations'][0]
            if location['frame'] is not None and location['frame'] == anchor['frame']:
                a, b = location['paragraph'], anchor['paragraph']
                return a >= b if is_lower else a <= b
        return True  # Same page but reading order not established: keep the ambiguity.
    return any(allowed(loc, lower, True) and allowed(loc, upper, False)
               for loc in candidate['locations'])


def audit(snapshot, toc_pages, target_pages=None, ignore_lines=()):
    pages = validate_pages(snapshot)
    available = {p['physical'] for p in pages}
    if not toc_pages or not toc_pages <= available:
        raise InputError('Every specified TOC physical page must be present in the snapshot')
    targets = (available - toc_pages) if target_pages is None else set(target_pages)
    if not targets or not targets <= available or targets & toc_pages:
        raise InputError('Target physical pages must exist, be nonempty, and exclude all TOC pages')
    entries, unparsed = read_entries(snapshot, ignore_lines)
    candidates, fragments = paragraphs([p for p in pages if p['physical'] in targets])
    by_title = defaultdict(list)
    for paragraph in candidates:
        by_title[normalize(paragraph['text'])].append(paragraph)
    for entry in entries:
        hits = by_title[normalize(entry['title'])]
        # Two occurrences on the same physical page still give a unique pagination answer.
        groups = {}
        for hit in hits:
            groups.setdefault(hit['physical'], {'physical': hit['physical'], 'label': hit['label'], 'locations': []})['locations'].append(
                {'frame': hit['frame'], 'story': hit['story'], 'paragraph': hit['paragraph'], 'boundary_evidence': hit['boundary_evidence']})
        entry['candidates'] = [groups[n] for n in sorted(groups)]
        entry['match_evidence'] = 'exact_paragraph_text'
    # Only raw unique matches serve as anchors. Claimed TOC labels never choose a candidate.
    anchors = [(i, e['candidates'][0]) for i, e in enumerate(entries) if len(e['candidates']) == 1]
    for i, entry in enumerate(entries):
        matches = entry['candidates']
        resolved = matches
        if len(matches) > 1:
            lower = next((p for j, p in reversed(anchors) if j < i), None)
            upper = next((p for j, p in anchors if j > i), None)
            entry['context_bounds'] = {'lower_physical': lower['physical'] if lower else None,
                                       'upper_physical': upper['physical'] if upper else None}
            resolved = [m for m in matches if within_anchors(m, lower, upper)]
        if len(resolved) == 1:
            actual = resolved[0]
            entry.update(actual_page=actual['label'], physical_page=actual['physical'],
                         status='correct' if entry['toc_page'] == actual['label'] else 'mismatch',
                         resolution='unique_page' if len(matches) == 1 else 'neighboring_unique_headings')
            if entry['toc_page'].isascii() and entry['toc_page'].isdigit() and actual['label'].isascii() and actual['label'].isdigit():
                entry['delta'] = int(actual['label']) - int(entry['toc_page'])
        else:
            entry['status'] = 'not_found' if not matches else 'ambiguous'
            entry['reason'] = ('No complete paragraph matches; inspect native heading location, especially frame/page breaks.'
                               if not matches else 'Neighboring unique headings do not identify one physical page; do not guess.')
            entry['within_context'] = resolved
    warnings = []
    if snapshot.get('modifiedBefore') != snapshot.get('modifiedAfter'):
        warnings.append('Document modified state changed during capture; take a new snapshot before relying on this report.')
    order_issues = []
    resolved = [e for e in entries if 'physical_page' in e]
    for prev, current in zip(resolved, resolved[1:]):
        if prev['physical_page'] > current['physical_page']:
            order_issues.append({'previous_index': prev['index'], 'current_index': current['index']})
    if order_issues:
        warnings.append('Matched headings are not in TOC order; check hierarchy, scope or duplicate-title anchors.')
    counts = Counter(e['status'] for e in entries)
    return {'schema_version': 1, 'document': snapshot.get('document'),
            'scope': {'toc_physical_pages': sorted(toc_pages), 'target_physical_pages': sorted(targets),
                      'captured_pages': len(pages), 'modified_before': snapshot.get('modifiedBefore'),
                      'modified_after': snapshot.get('modifiedAfter'), 'document_changed_by_audit': False},
            'summary': {'entries': len(entries), **{s: counts[s] for s in ('correct', 'mismatch', 'ambiguous', 'not_found')},
                        'unparsed_toc_lines': len(unparsed), 'incomplete_target_fragments': len(fragments)},
            'entries': entries, 'unparsed_toc_lines': unparsed, 'warnings': warnings, 'order_issues': order_issues,
            'limits': 'Existing TOC entries only; no omitted-heading audit, no fuzzy/prose-substring success, no document edits or updates.'}


def write_reports(report, prefix, input_path):
    paths = [prefix.with_suffix('.json'), prefix.with_suffix('.csv')]
    if any(p.resolve() == input_path.resolve() for p in paths):
        raise InputError('Output would overwrite the input snapshot')
    paths[0].parent.mkdir(parents=True, exist_ok=True)
    paths[0].write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer)
    writer.writerow(['index', 'title', 'toc_page', 'actual_page', 'physical_page', 'delta', 'status', 'resolution'])
    for entry in report['entries']:
        values = [entry.get(k, '') for k in ('index', 'title', 'toc_page', 'actual_page', 'physical_page', 'delta', 'status', 'resolution')]
        # Keep spreadsheet programs from treating untrusted manuscript titles as formulas.
        values = ["'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@')) else v for v in values]
        writer.writerow(values)
    paths[1].write_text(buffer.getvalue(), encoding='utf-8-sig')
    return paths


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--toc-pages', required=True, help='Physical pages, cover=1; e.g. 3-5')
    parser.add_argument('--target-pages', help='Explicit target physical ranges; default: captured non-TOC pages')
    parser.add_argument('--ignore-toc-line', action='append', default=[], help='Exact known header line to ignore; repeat if needed')
    parser.add_argument('--output-prefix', type=Path, required=True, help='JSON/CSV output prefix, never the input file')
    args = parser.parse_args(argv)
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding='utf-8-sig'))
        if not isinstance(snapshot, dict):
            raise InputError('Snapshot root must be an object')
        report = audit(snapshot, page_set(args.toc_pages), page_set(args.target_pages) if args.target_pages else None, args.ignore_toc_line)
        paths = write_reports(report, args.output_prefix, args.snapshot)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'Input/report error: {exc}', file=sys.stderr)
        return 2
    print(json.dumps({'summary': report['summary'], 'reports': [str(p) for p in paths]}, ensure_ascii=False))
    bad = any(report['summary'][k] for k in ('mismatch', 'ambiguous', 'not_found', 'unparsed_toc_lines'))
    return 1 if bad or report['warnings'] else 0


if __name__ == '__main__':
    sys.exit(main())
