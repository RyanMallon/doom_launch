from wad_db import WadDB
from wadinfo import WadInfo
from dsda import DSDA
from dsda_wad import DSDAWad

import file_utils
from json_helper import DoomedJSONEncoder

import hashlib
import zipfile
import json
import os
import io

class WadDBBuilder(object):
    def __init__(self):
        self.db = WadDB()

    def scan_local_dir(self, dir_name):
        print('Scanning {} for wads:'.format(dir_name))
        for filename in file_utils.find_files(dir_name, '*.wad'):
            try:
                if self.db.get_wad_by_filename(os.path.basename(filename)):
                    print('  Skip  {}'.format(filename))
                    continue

                wadinfo = WadInfo(filename=filename)
                wadinfo.parse()
                self.db.wads.append(wadinfo)
                print('  Added {}'.format(filename))
            except Exception as e:
                print('  Failed to load wad {}'.format(filename))

    def dsda_wad_match_local_wad(self, dsda_wad, local_wad_filename, local_wad_hash):
        dsda_wad_data = dsda_wad.download()
        dsda_wad_zip = zipfile.ZipFile(io.BytesIO(dsda_wad_data))

        for dsda_wad_filename in dsda_wad_zip.namelist():
            filename = os.path.basename(dsda_wad_filename).lower()

            if filename == local_wad_filename.lower():
                dsda_wad_data = dsda_wad_zip.read(dsda_wad_filename)
                dsda_wad_hash = hashlib.md5(dsda_wad_data).hexdigest()
                if dsda_wad_hash == local_wad_hash:
                    return True

        return False

    def resolve_wad_on_dsda(self, dsda, local_wad):
        # Names to try searching for
        names = (
            os.path.splitext(local_wad.wad_file)[0],
            local_wad.title,
        )

        local_wad_data = open(local_wad.fullpath(), 'rb').read()
        local_wad_hash = hashlib.md5(local_wad_data).hexdigest()

        for name in names:
            if not name:
                continue

            dsda_wads = dsda.search_wad_by_name(name)
            for dsda_wad in dsda_wads:
                if self.dsda_wad_match_local_wad(dsda_wad, local_wad.wad_file, local_wad_hash):
                    local_wad.set_dsda_wad(dsda_wad)
                    return dsda_wad

        return None
