"""Write assets/stretchy-core.js in the form a target needs, or keep a page's inline copy in sync.

Exactly one mode per run:
  --module DEST.js         ES module (top-level declarations get `export`) plus DEST.d.ts beside it,
                           for React, Vue, Svelte, Astro (strict TypeScript included)
  --script DEST.js         plain script that defines one global, window.Stretchy, and nothing else:
                           for existing sites, CMS themes and pages that already use jQuery or other globals
  --inline PAGE.html       replace the lines between `/* CORE START` and `/* CORE END */` with the core
  --check [PAGE.html]      exit 1 when that block differs from the core
                           (default: assets/starter.html and assets/showcase.html)

Standard library only, Python 3.8+.
"""
import argparse
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
CORE = SKILL / 'assets' / 'stretchy-core.js'
TYPES = SKILL / 'assets' / 'stretchy-core.d.ts'
DEFAULT_PAGES = [SKILL / 'assets' / 'starter.html', SKILL / 'assets' / 'showcase.html']
START = '/* CORE START'
END = '/* CORE END */'
DECL = ('const ', 'let ', 'function ', 'class ')
NAME = re.compile(r'^(?:const|let|function|class)\s+([A-Za-z_$][\w$]*)')


def fail(msg, code=2):
    print(msg)
    sys.exit(code)


def read(path):
    with open(str(path), encoding='utf-8', newline='') as f:
        return f.read()


def write(path, text):
    with open(str(path), 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def core_lf():
    return read(CORE).replace('\r\n', '\n').rstrip('\n') + '\n'


def core_text(eol):
    """The core with exactly one trailing line break, in the given line-ending style."""
    return core_lf().replace('\n', eol)


def top_names(text):
    return [m.group(1) for m in (NAME.match(line) for line in text.split('\n')) if m]


def to_module(text):
    out, n = [], 0
    for line in text.split('\n'):
        if line.startswith(DECL):
            line = 'export ' + line
            n += 1
        out.append(line)
    return '\n'.join(out), n


def to_script(text):
    """Wrap the core so that its names stay private and only window.Stretchy is defined."""
    names = top_names(text)
    plain = [n for n in names if n != 'dampingScale']          # a `let`: exposed through a getter
    head = ('/* stretchy-core.js as one global, window.Stretchy (written by python scripts/add_core.py --script).\n'
            '   Use it inside your own block:  const { Spring, edgePair, makeSegmented } = Stretchy;\n'
            '   Nothing else becomes global, so jQuery\'s $ and the page\'s own helpers are untouched.\n'
            '   Loaded twice, the first copy is kept. API: references/core-api.md. */\n')
    body = '(function (root) {\n' + text.rstrip('\n') + '\n\n'
    body += 'const api = { ' + ', '.join(plain) + ' };\n'
    if 'dampingScale' in names:
        body += "Object.defineProperty(api, 'dampingScale', { get: () => dampingScale, enumerable: true });\n"
    body += 'if (!root.Stretchy) root.Stretchy = api;\n'
    body += "})(typeof window !== 'undefined' ? window : globalThis);\n"
    return head + body, len(names)


def types_path(dest):
    return dest.with_name(dest.name[:-4] + '.d.mts') if dest.name.endswith('.mjs') else dest.with_suffix('.d.ts')


def find_block(lines, name):
    """Return (start, end) line indexes of the marker lines, or exit 2 with one line."""
    starts = [i for i, ln in enumerate(lines) if ln.startswith(START)]
    if not starts:
        fail('no `/* CORE START` marker line in %s' % name)
    if len(starts) > 1:
        fail('CORE START appears %d times in %s (expected once)' % (len(starts), name))
    s = starts[0]
    ends = [i for i in range(s + 1, len(lines)) if lines[i].rstrip() == END]
    if not ends:
        fail('no `/* CORE END */` marker line after CORE START in %s' % name)
    return s, ends[0]


def page_parts(page_path):
    """Split a page into (lines, start, end, eol, current block text)."""
    text = read(page_path)
    eol = '\r\n' if '\r\n' in text else '\n'
    lines = text.split('\n')
    s, e = find_block(lines, page_path)
    block = '\n'.join(lines[s + 1:e]) + ('\n' if e > s + 1 else '')
    return lines, s, e, eol, block


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--module', metavar='DEST.js', help='write the core as an ES module (and DEST.d.ts)')
    g.add_argument('--script', metavar='DEST.js', help='write the core as a plain script defining only window.Stretchy')
    g.add_argument('--inline', metavar='PAGE.html', help='replace the marked block in PAGE with the core')
    g.add_argument('--check', nargs='?', const='', metavar='PAGE.html',
                   help='compare the marked block with the core (default: the starter and the showcase)')
    p.add_argument('--force', action='store_true', help='with --module / --script: overwrite existing files')
    args = p.parse_args()

    if not CORE.is_file():
        fail('core not found: %s' % CORE)

    try:
        if args.module or args.script:
            dest = Path(args.module or args.script)
            targets = [dest] + ([types_path(dest)] if args.module else [])
            taken = [str(t) for t in targets if t.exists()]
            if taken and not args.force:
                fail('refused: %s exists (use --force to overwrite)' % ', '.join(taken))
            dest.parent.mkdir(parents=True, exist_ok=True)
            if args.module:
                body, n = to_module(core_lf())
                write(dest, body)
                write(types_path(dest), read(TYPES).replace('\r\n', '\n'))
                print('wrote ES module: %s (%d exports, %d bytes) and its types: %s'
                      % (dest, n, len(body.encode('utf-8')), types_path(dest).name))
            else:
                body, n = to_script(core_lf())
                write(dest, body)
                print('wrote plain script: %s (window.Stretchy with %d names, %d bytes)'
                      % (dest, n, len(body.encode('utf-8'))))
            return 0

        if args.inline is not None:
            page = Path(args.inline)
            if not page.is_file():
                fail('page not found: %s' % args.inline)
            lines, s, e, eol, block = page_parts(page)
            want = core_text(eol)
            if block == want:
                print('already up to date: %s' % args.inline)
                return 0
            new = '\n'.join(lines[:s + 1]) + '\n' + want + '\n'.join(lines[e:])
            write(page, new)
            print('inlined core into %s (%d bytes of core)' % (args.inline, len(want.encode('utf-8'))))
            return 0

        pages = [Path(args.check)] if args.check else DEFAULT_PAGES
        bad = 0
        for page in pages:
            if not page.is_file():
                fail('page not found: %s' % page)
            lines, s, e, eol, block = page_parts(page)
            if block == core_text(eol):
                print('in sync: %s' % page)
            else:
                bad += 1
                print('OUT OF SYNC: %s (run: python scripts/add_core.py --inline %s)' % (page, page))
        return 1 if bad else 0
    except OSError as err:
        fail('file error: %s' % err)


if __name__ == '__main__':
    sys.exit(main())
