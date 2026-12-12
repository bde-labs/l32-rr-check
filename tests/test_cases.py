import json
import os
import subprocess
import sys
import unittest

from l32_rr_check import cli
from survey import survey


class Capture:
    def __init__(self):
        self.value = ''

    def write(self, value):
        self.value += value

    def flush(self):
        pass


def direct_main(args):
    old_argv, old_out, old_err = sys.argv, sys.stdout, sys.stderr
    out, err = Capture(), Capture()
    try:
        sys.argv, sys.stdout, sys.stderr = ['l32-rr-check'] + args, out, err
        status = cli.main()
    finally:
        sys.argv, sys.stdout, sys.stderr = old_argv, old_out, old_err
    return status, out.value, err.value


def run_module(module, *args):
    result = subprocess.run([sys.executable, '-B', '-m', module, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return result.returncode, result.stdout, result.stderr


class Cases(unittest.TestCase):
    def test_file_cases(self):
        with open('tests/cases.json', encoding='utf-8') as source:
            cases = json.load(source)
        for case in cases:
            with self.subTest(name=case['name']):
                path = os.path.join('samples', 'cases', case['name'] + '.txt')
                with open(path, 'rb') as fixture:
                    self.assertEqual(fixture.read(), case['input'].encode('utf-8'))
                self.assertEqual(run_module('l32_rr_check', path),
                                 (case['exit'], case['stdout'].encode(), case['stderr'].encode()))

    def test_memory_cases(self):
        cases = [
            ('too-large', b'A' * 2049, 'too-large'),
            ('exact-cap', b'A' * 2048, 'bad-type'),
            ('nul-byte', b'L32 10 198.51.100.20\x00\n', 'bad-encoding'),
            ('bad-utf8', b'\xff\x0a', 'bad-encoding'),
            ('vt-glued', b'L32 10\x0b198.51.100.20\n', 'bad-shape'),
            ('ff-glued', b'L32 10\x0c198.51.100.20\n', 'bad-shape'),
            ('u2028-glued', 'L32 10\u2028198.51.100.20\n'.encode(), 'bad-shape'),
            ('vt-after-type', b'L32\x0b10 198.51.100.20\n', 'bad-preference'),
            ('ff-after-type', b'L32\x0c10 198.51.100.20\n', 'bad-preference'),
            ('crlf', b'L32 10 198.51.100.20\r\n', 'extra-line'),
            ('lone-cr', b'\r', 'extra-line'),
            ('mid-cr', b'L32 10\r 198.51.100.20\n', 'extra-line'),
        ]
        for name, data, verdict in cases:
            with self.subTest(name=name):
                self.assertEqual(cli.check_bytes(data), ('error ' + verdict + '\n', 1))

    def test_cli_cases(self):
        cases = [
            ('help-long', ['--help'], 0, 'usage: l32-rr-check <file>\n', ''),
            ('help-short', ['-h'], 0, 'usage: l32-rr-check <file>\n', ''),
            ('usage-none', [], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-two', ['a', 'b'], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-unknown', ['--nope'], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-empty', [''], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-dash', ['-'], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-newline', ['a\nb'], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-cr', ['a\rb'], 2, '', 'l32-rr-check: usage error\n'),
            ('usage-nul', ['a\x00b'], 2, '', 'l32-rr-check: usage error\n'),
            ('unreadable-missing', ['samples/missing-file'], 2, '', 'l32-rr-check: unreadable\n'),
            ('unreadable-dir', ['.'], 2, '', 'l32-rr-check: unreadable\n'),
        ]
        for name, args, status, out, err in cases:
            with self.subTest(name=name):
                self.assertEqual(direct_main(args), (status, out, err))
                if name != 'usage-nul':
                    self.assertEqual(run_module('l32_rr_check', *args), (status, out.encode(), err.encode()))

    def test_modules(self):
        for name, path, status, output in [
            ('module-clean', 'samples/clean.txt', 0, b'preference: 10\nlocator: 198.51.100.20\n'),
            ('module-failing', 'samples/failing.txt', 1, b'error bad-locator\n'),
        ]:
            for module in ('l32_rr_check', 'l32_rr_check.cli'):
                with self.subTest(name=name, module=module):
                    self.assertEqual(run_module(module, path), (status, output, b''))

    def test_walk(self):
        for name, symlink, expected in [('walk-git-dir', False, True), ('walk-git-symlink', True, False)]:
            with self.subTest(name=name):
                visited = []
                def walk(root, followlinks=False):
                    dirs = ['.git']
                    yield root, dirs, ['ordinary.txt']
                    visited.extend(dirs)
                result = survey('root', walk=walk, islink=lambda path: symlink and path.endswith('.git'),
                                isdir=lambda path: True, inspect_files=False)
                self.assertEqual(result, expected)
                self.assertEqual(visited, [])


if __name__ == '__main__':
    unittest.main()
