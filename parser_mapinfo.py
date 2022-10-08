from lump_parser import LumpParser
from mapinfo import MapInfo

import re

class ParserMapInfo(LumpParser):
    def parse(self, lump):
        for line in lump.decode('utf-8').split('\n'):

            # Match map entries
            m = re.match('^map (MAP[0-9][0-9]) "([^"]*)"', line)
            if m:
                lump_name = m.groups(1)[0]
                mapinfo = self.wadinfo.get_map(lump_name)
                if mapinfo:
                    mapinfo.title = MapInfo.fixup_title(m.groups(1)[1])
