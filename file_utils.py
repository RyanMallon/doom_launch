import tempfile
import zipfile
import fnmatch
import os
import re
import io

def find_file(filename):
    dirname, basename = os.path.split(filename)
    for f in os.listdir(dirname):
        if f.lower() == basename.lower():
            return os.path.join(dirname, f)

    return None

def find_files(dirname, pattern):
    filenames = []

    for root, _, files in os.walk(dirname):
        for filename in files:
            if re.match(fnmatch.translate(pattern), filename, re.IGNORECASE):
                filenames.append(os.path.join(root, filename))

    return filenames

def unzip_mem(zip_data, dst_path=None):
    if not dst_path:
        dst_path = tempfile.TemporaryDirectory().name

    zippy = zipfile.ZipFile(io.BytesIO(zip_data))
    zippy.extractall(dst_path)
    
    return dst_path
