from dateutil import parser
import dateutil
import datetime
import fnmatch
import struct
import json
import sys
import os
import re

class DoomedJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if hasattr(obj, 'serialize'):
            return obj.serialize()
        else:
            print("obj {}, {}".format(obj, type(obj)))
            return super().default(obj)

class Database(object):
    def __init__(self, filename):
        self.filename = filename
        self.wads = []

    def find_files(self, dirname, pattern):
        filenames = []

        for root, _, files in os.walk(dirname):
            for filename in files:
                if re.match(fnmatch.translate(pattern), filename, re.IGNORECASE):
                    filenames.append(os.path.join(root, filename))

        return filenames

    def find_file(self, filename):
        dirname, basename = os.path.split(filename)
        for f in os.listdir(dirname):
            if f.lower() == basename.lower():
                return os.path.join(dirname, f)

        return None

    def parse_wad(self, filename):
        wadinfo = WADInfo(filename)
        print('Parsing {}'.format(filename))
        self.parse_txt_file(filename, wadinfo)
        self.parse_wad_file(filename, wadinfo)
        self.wads.append(wadinfo)

    def parse_wad_dir(self, name):
        if os.path.isfile(name):
            self.parse_wad(name)
        else:
            for filename in self.find_files(name, '*.wad'):
                self.parse_wad(filename)

    def parse_txt_file(self, wad_filename, wadinfo):
        #
        # Find the corresponding text file if it exists.
        # Check in the same directory first, then sub-directories.
        #
        dirname, basename = os.path.split(wad_filename)

        txt_filename = self.find_file('{}.txt'.format(wad_filename[:-4]))
        if txt_filename == None:
            txt_filenames = self.find_files(dirname, '{}.txt'.format(basename[:-4]))
            if len(txt_filenames) > 1:
                txt_filename = txt_filenames[0]

        if txt_filename != None:
            parser = TXTParser(txt_filename)
            parser.parse(wadinfo)

    def parse_wad_file(self, wad_filename, wadinfo):
        parser = WADParser(wad_filename)
        parser.parse(wadinfo)

    def export_json(self, filename):
        dictionary = {
            'wads' : self.wads
            }

        string = json.dumps(dictionary, cls=DoomedJSONEncoder, ensure_ascii=False, indent=4)
        open(filename, 'w').write(string)

class MapInfo(object):
    def __init__(self, lump_name):
        self.fields = {}

    def serialize(self):
        return self.fields

    def set_field(self, key, value):
        self.fields[key] = value

class WADInfo(object):
    def __init__(self, wad_filename):
        self.fields = {
            'wad-filename' : wad_filename,
        }
        self.maps = {}

    def serialize(self):
        d = self.fields
        d['maps'] = self.maps
        return d

    def set_field(self, key, value):
        self.fields[key] = value

    def add_map(self, lump_name):
        self.maps[lump_name] = MapInfo(lump_name)

    def set_map_field(self, lump_name, key, value):
        try:
            mapinfo = self.maps[lump_name]
            mapinfo.set_field(key, value)
        except:
            pass

class TXTParser(object):
    def __init__(self, filename):
        self.filename = filename
        self.lines = open(filename, 'r', errors='ignore').readlines()

    def engine_required_vanilla(self, value):
        return value.startswith('none') or value.startswith('no')

    def engine_required_limit_removing(self, value):
        m = re.search('limit[ -]removing', value)
        if m:
            return True

        m = re.search('extended[ -]nodes', value)
        if m:
            return True

        return False

    def engine_required_boom(self, value):
        m = re.search('boom[ -]compatible', value)
        if m:
            return True

        m = re.search('dsda[ -]doom', value)
        if m:
            return True

        return 'boom' in value

    def engine_required_mbf(self, value):
        if 'mbf' in value:
            return True

        m = re.search('marine\'?s[ -]best[ -]friend', value)
        if m:
            return True

        return False

    def fixup_field_release_date(self, value):
        #
        # Only try to extract the release year since DD/MM and MM/DD are
        # ambiguous in some cases. Year is fine grained enough.
        #
        year = 0

        try:
            year = int(dateutil.parser.parse(value).strftime('%Y'), 10)
        except:
            m = re.search('199[3-9]', value)
            if m:
                year = int(m.group(0), 10)

            else:
                m = re.search('(20[0-9][0-9])', value)
                if m:
                    year = int(m.group(0), 10)

        return year

    def fixup_field_engine(self, value):
        #
        # These are ordered so that if a WAD lists something like
        # 'limit-removing or boom' the required engine will be the lowest
        # common denomintor of 'limit-removing'.
        #
        fixups = [
            ('vanilla',        self.engine_required_vanilla),
            ('limit-removing', self.engine_required_limit_removing),
            ('boom',           self.engine_required_boom),
            ('mbf',            self.engine_required_mbf),
        ]

        for new_value, func in fixups:
            if func(value.lower()) == True:
                return new_value

        return 'unknown ({})'.format(value)

    def parse(self, wadinfo):
        wadinfo.set_field('txt-filename', self.filename)

        keys = [
            ('title',                  'title',        None),
            ('release date',           'release-date', self.fixup_field_release_date),
            ('date of release',        'release-date', self.fixup_field_release_date),
            ('author',                 'author',       None),
            ('advanced engine needed', 'engine',       self.fixup_field_engine),
            ]

        for line in self.lines:
            for txt_key, db_key, fixup in keys:
                try:
                    line_key, line_value = line.split(':')
                    line_value = line_value.strip()
                except:
                    continue

                m = re.match('^{}[ \t]+$'.format(txt_key), line_key.lower())
                if m:
                    if fixup:
                        line_value = fixup(line_value)
                    wadinfo.set_field(db_key, line_value)

class WADParser(object):
    def __init__(self, filename):
        self.fd = open(filename, 'rb')

    def parse(self, wadinfo):
        header = self.fd.read(12)
        wad_type, num_lumps, table_offset = struct.unpack('<4sII', header)

        wadinfo.set_field('wad-type', wad_type.decode('utf-8'))

        lump_handlers = {
            'MAPINFO'  : self.parse_mapinfo,
            'UMAPINFO' : self.parse_umapinfo,
            'DEHACKED' : self.parse_dehacked,
            }
        lumps = {}

        self.fd.seek(table_offset)
        for i in range(num_lumps):
            try:
                entry_header = self.fd.read(16)
                entry_offset, entry_size, entry_name = struct.unpack('<II8s', entry_header)
                entry_name = entry_name.decode('utf-8').strip().strip('\x00')
            except:
                break

            # Read interesting lumps
            for lump_name in lump_handlers.keys():
                if entry_name == lump_name:
                    lumps[lump_name] = self.read_entry(entry_offset, entry_size)

            # Add maps
            m = re.match('MAP[0-9][0-9]', entry_name)
            if m:
                wadinfo.add_map(entry_name)

        # Parse any interesting lumps we found
        for lump_name, lump_handler in lump_handlers.items():
            if lump_name in lumps:
                lump_handler(wadinfo, lumps[lump_name])

    def fixup_map_title(self, value):
        #
        # Remove prefixes like 'level xx' or 'mapxx'. The map number is stored
        # separately.
        #
        prefixes = [
            '[Ll][Ee][Vv][Ee][Ll] [0-9]{1,2}',
            '[Mm][Aa][Pp] ?[0-9]{1,2}',
            '[Mm] ?[0-9]{1,2}',
            '[0-9]{1,2}',
            '[Ee][0-9][Mm][0-9]{1,2}',
        ]

        name = value.strip().replace('\\r', '')

        for prefix in prefixes:
            m = re.match('^{} ?[:.-]+ ?([^$]*)$'.format(prefix), name)
            if m:
                name = m.groups(1)[0]

        return name

    def parse_mapinfo(self, wadinfo, data):
        for line in data.decode('utf-8').split('\n'):
            m = re.match('^map (MAP[0-9][0-9]) "([^"]*)"', line)
            if m:
                lump_name = m.groups(1)[0]
                title = self.fixup_map_title(m.groups(1)[1])
                wadinfo.set_map_field(lump_name, 'title', title)

    def parse_umapinfo(self, wadinfo, data):
        lump_name = None
        for line in data.decode('utf-8').split('\n'):
            m = re.match('^MAP[ \t]+(MAP[0-9][0-9]).*$', line)
            if m:
                lump_name = m.groups(1)[0]
                print("FOUND UMAPINFO: {}".format(lump_name))
                continue

            m = re.match('^[ \t]*levelname[ \t]*=[ \t]*"([^"]*)"[ \t]*', line)
            if m:
                title = self.fixup_map_title(m.groups(1)[0])
                wadinfo.set_map_field(lump_name, 'title', title)

    def parse_dehacked(self, wadinfo, data):
        for line in data.decode('utf-8').split('\n'):
            m = re.match('^HUSTR_([0-9]+) = (.*)$', line)
            if m:
                lump_name = 'MAP{:02d}'.format(int(m.groups(1)[0], 10))
                title = self.fixup_map_title(m.groups(1)[1])
                wadinfo.set_map_field(lump_name, 'title', title)

    def read_entry(self, entry_offset, entry_size):
        old_offset = self.fd.tell()
        self.fd.seek(entry_offset)
        data = self.fd.read(entry_size)
        self.fd.seek(old_offset)

        return data

if __name__ == '__main__':
    d = Database('x')
    d.parse_wad_dir(sys.argv[1])
    d.export_json(sys.argv[2])
