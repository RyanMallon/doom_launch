import struct
import os
import re

from mapinfo import MapInfo
from parser_mapinfo import ParserMapInfo
from parser_umapinfo import ParserUMapInfo
from parser_dehacked import ParserDehacked
from parser_complevel import ParserComplevel
from txt_parser import TxtParser

import file_utils

class WadInfo(object):
    def __init__(self, filename=None):
        self.filename = filename

        self.lumps = {}
        self.maps = {}

        self.title        = None
        self.author       = None
        self.release_year = None
        self.engine       = None
        self.dsda_name    = None
        self.complevel    = None

        if filename:
            self.wad_dir  = os.path.dirname(filename)
            self.wad_file = os.path.basename(filename)
        else:
            self.wad_dir  = None
            self.wad_file = None

    def serialize(self):
        return {
            'wad-dir'      : self.wad_dir,
            'wad-file'     : self.wad_file,
            'dsda-name'    : self.dsda_name,
            'dsda-prefix'  : self.dsda_prefix,
            'title'        : self.title,
            'author'       : self.author,
            'release-year' : self.release_year,
            'engine'       : self.engine,
            'complevel'    : self.complevel,
            'maps'         : self.maps,
        }

    def deserialize(self, dictionary):
        self.wad_dir      = dictionary.get('wad-dir')
        self.wad_file     = dictionary.get('wad-file')
        self.dsda_name    = dictionary.get('dsda-name')
        self.dsda_prefix  = dictionary.get('dsda-prefix')
        self.title        = dictionary.get('title')
        self.author       = dictionary.get('author')
        self.release_year = dictionary.get('release-year')
        self.engine       = dictionary.get('engine')
        self.complevel    = dictionary.get('complevel')

        self.filename = os.path.join(self.wad_dir, self.wad_file)
        for lump_name, map_dict in dictionary['maps'].items():
            mapinfo = MapInfo(lump_name)
            mapinfo.deserialize(map_dict)
            self.maps[lump_name] = mapinfo

    def get_map(self, lump_name):
        try:
            return self.maps[lump_name]
        except:
            return None

    def parse(self):
        self.parse_lump_table()
        self.add_maps()
        self.parse_special_lumps()

        txt_filename = self.find_txt_file()
        if txt_filename:
            txt_parser = TxtParser(txt_filename, self)
            txt_parser.parse()

        if self.complevel is None:
            self.guess_complevel()

    def parse_special_lumps(self):
        lump_parser = {
            'MAPINFO'  : ParserMapInfo,
            'UMAPINFO' : ParserUMapInfo,
            'DEHACKED' : ParserDehacked,
            'COMPLVL'  : ParserComplevel,
            }
        lumps = {}

        for lump_name in lump_parser.keys():
            if lump_name in self.lumps:
                try:
                    lump = self.read_lump(lump_name)
                    parser = lump_parser[lump_name](self)
                    parser.parse(lump)
                except Exception as e:
                    print('Warning: Failed to parse {} lump'.format(lump_name))
                    print(e)

    def guess_complevel(self):
        engine_to_complevel = {
            'vanilla'        : 2,
            'limit-removing' : 2,
            'boom'           : 9,
            'mbf'            : 11,
            'mbf21'          : 21,
            }

        for key, value in engine_to_complevel.items():
            if self.engine == key:
                self.complevel = value
                break
                    
    def find_txt_file(self):
        #
        # Try to find the text file that corresponds to this wad.
        # First check for a .txt file in the same directory
        #
        txt_filename = file_utils.find_file('{}.txt'.format(self.filename[:-4]))
        if txt_filename:
            return txt_filename

        # Check sub-directories
        dirname, basename = os.path.split(self.filename)
        txt_filenames = file_utils.find_files(dirname, '{}.txt'.format(basename[:-4]))
        if len(txt_filenames) == 1:
            return txt_filenames[0]

        # Not found
        return None

    def parse_lump_table(self):
        fd = open(self.filename, 'rb')

        header = fd.read(12)
        wad_type, num_lumps, table_offset = struct.unpack('<4sII', header)

        fd.seek(table_offset)
        for i in range(num_lumps):
            lump_header = fd.read(16)
            lump_offset, lump_size, lump_name = struct.unpack('<II8s', lump_header)
            lump_name = lump_name.decode('utf-8').strip().strip('\x00')

            self.lumps[lump_name] = (lump_offset, lump_size)

        fd.close()

    def add_maps(self):
        for lump_name in self.lumps:
            if re.match('^MAP[0-9]{2}$', lump_name):
                self.maps[lump_name] = MapInfo(lump_name)

    def read_lump(self, lump_name):
        try:
            lump_offset, lump_size = self.lumps[lump_name]

            fd = open(self.filename, 'rb')
            fd.seek(lump_offset)
            lump = fd.read(lump_size)
            fd.close()

            return lump

        except:
            return None

    def fullpath(self):
        return os.path.join(self.wad_dir, self.wad_file)

    def set_dsda_wad(self, dsda_wad):
        self.dsda_name = dsda_wad.name
        self.dsda_prefix = dsda_wad.prefix
