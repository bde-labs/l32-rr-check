"""Check project files for unsupported content."""

import os
import sys


def survey(root, walk=os.walk, islink=os.path.islink, isdir=os.path.isdir, inspect_files=True):
    for directory, dirs, files in walk(root, followlinks=False):
        for name in dirs + files:
            path = os.path.join(directory, name)
            if islink(path):
                return False
            if name == '__pycache__':
                return False
        if '.git' in dirs and isdir(os.path.join(directory, '.git')):
            dirs.remove('.git')
        if inspect_files:
            for name in files:
                try:
                    with open(os.path.join(directory, name), 'rb') as source:
                        data = source.read()
                    if b'\x00' in data:
                        return False
                    data.decode('utf-8')
                except (OSError, UnicodeDecodeError):
                    return False
    return True


if __name__ == '__main__':
    if not survey('.'):
        sys.stderr.write('Project survey failed\n')
        sys.exit(1)
