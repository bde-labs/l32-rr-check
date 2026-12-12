"""Check the presentation of one saved L32 line."""

import os
import sys


def ascii_digits(value):
    return bool(value) and all('0' <= char <= '9' for char in value)


def check_bytes(data):
    if len(data) > 2048:
        return 'error too-large\n', 1
    if b'\x00' in data:
        return 'error bad-encoding\n', 1
    try:
        line = data.decode('utf-8')
    except UnicodeDecodeError:
        return 'error bad-encoding\n', 1
    if '\r' in line or line.count('\n') > 1 or ('\n' in line and not line.endswith('\n')):
        return 'error extra-line\n', 1
    if line.endswith('\n'):
        line = line[:-1]

    tokens = []
    token = ''
    for char in line:
        if char in ' \t':
            if token:
                tokens.append(token)
                token = ''
        else:
            token += char
    if token:
        tokens.append(token)

    if tokens:
        first = tokens[0]
        letters = any('a' <= char <= 'z' or 'A' <= char <= 'Z' for char in first)
        alphanumeric = all('a' <= char <= 'z' or 'A' <= char <= 'Z' or '0' <= char <= '9' for char in first)
        if letters and alphanumeric:
            if first.lower() != 'l32':
                return 'error bad-type\n', 1
            tokens = tokens[1:]
    if len(tokens) != 2 or '(' in line or ')' in line:
        return 'error bad-shape\n', 1
    preference, locator = tokens
    if len(preference) > 5 or not ascii_digits(preference) or int(preference) > 65535:
        return 'error bad-preference\n', 1
    if not all('0' <= char <= '9' or char == '.' for char in locator):
        return 'error bad-locator\n', 1
    octets = locator.split('.')
    if len(octets) != 4 or any(len(part) > 5 or not ascii_digits(part) or int(part) > 255 for part in octets):
        return 'error bad-locator\n', 1
    return 'preference: {}\nlocator: {}\n'.format(int(preference), '.'.join(str(int(part)) for part in octets)), 0


def main():
    args = sys.argv[1:]
    if len(args) == 1 and args[0] in ('-h', '--help'):
        print('usage: l32-rr-check <file>')
        return 0
    if (len(args) != 1 or not args[0] or args[0].startswith('-')
            or any(char in args[0] for char in ('\n', '\r', '\x00'))):
        sys.stderr.write('l32-rr-check: usage error\n')
        return 2
    try:
        fd = os.open(args[0], os.O_RDONLY)
        try:
            data = os.read(fd, 2049)
        finally:
            os.close(fd)
    except OSError:
        sys.stderr.write('l32-rr-check: unreadable\n')
        return 2
    output, status = check_bytes(data)
    sys.stdout.write(output)
    return status


if __name__ == '__main__':
    sys.exit(main())
