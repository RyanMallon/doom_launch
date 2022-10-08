from lump_parser import LumpParser
from mapinfo import MapInfo

import re

class ParserUMapInfo(LumpParser):
    def parse(self, lump):
        lump_name = None
        for line in lump.decode('utf-8').split('\n'):

            m = re.match('^MAP[ \t]+(MAP[0-9][0-9]).*$', line)
            if m:
                lump_name = m.groups(1)[0]
                continue

            m = re.match('^[ \t]*levelname[ \t]*=[ \t]*"([^"]*)"[ \t]*', line)
            if m and lump_name:
                mapinfo = self.wadinfo.get_map(lump_name)
                if mapinfo:
                    mapinfo.title = MapInfo.fixup_title(m.groups(1)[0])

                lump_name = None
