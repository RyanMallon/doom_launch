import fnmatch
import os
import re

class FileUtils(object):
    def __init__(self):
        pass

    @staticmethod
    def find_file(filename):
        dirname, basename = os.path.split(filename)
        for f in os.listdir(dirname):
            if f.lower() == basename.lower():
                return os.path.join(dirname, f)

        return None

    @staticmethod
    def find_files(dirname, pattern):
        filenames = []

        for root, _, files in os.walk(dirname):
            for filename in files:
                if re.match(fnmatch.translate(pattern), filename, re.IGNORECASE):
                    filenames.append(os.path.join(root, filename))

        return filenames
