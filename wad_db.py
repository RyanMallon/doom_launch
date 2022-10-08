import json

from wadinfo import WadInfo
from file_utils import FileUtils
from json_helper import DoomedJSONEncoder

class WadDB(object):
    def __init__(self):
        self.wads     = []

    def scan_dir(self, path):
        for filename in FileUtils.find_files(path, '*.wad'):
            try:
                wadinfo = WadInfo(filename=filename)
                wadinfo.parse()
                self.wads.append(wadinfo)
                print('Loaded {}'.format(filename))
            except Exception as e:
                print('Failed to load wad {}'.format(filename))
                print(e)

    def serialize(self):
        dictionary = {
            'wads' : self.wads
            }

        return dictionary

    def deserialize(self, dictionary):
        for wad_dict in dictionary['wads']:
            wadinfo = WadInfo()
            wadinfo.deserialize(wad_dict)
            self.wads.append(wadinfo)

    def load_json(self, filename):
        fd = open(filename, 'r')
        dictionary = json.load(fd)
        self.deserialize(dictionary)

    def save_json(self, filename):
        string = json.dumps(self.serialize(), cls=DoomedJSONEncoder, ensure_ascii=False, indent=4)
        open(filename, 'w').write(string)
