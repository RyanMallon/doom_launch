from wadinfo import WadInfo
import json_helper

class WadDB(object):
    def __init__(self):
        self.wads = []

    def serialize(self):
        return {
            'wads' : self.wads
        }

    def deserialize(self, dictionary):
        for wad_dict in dictionary['wads']:
            wadinfo = WadInfo()
            wadinfo.deserialize(wad_dict)
            self.wads.append(wadinfo)

    def load(self, filename):
        self.deserialize(json_helper.json_load(filename))

    def save(self, filename):
        json_helper.json_save(filename, self.serialize())

    def get_wad_by_filename(self, filename):
        for wad in self.wads:
            if wad.wad_file.lower() == filename.lower():
                return wad

        return None
