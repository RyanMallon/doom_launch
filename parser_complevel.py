from lump_parser import LumpParser
from mapinfo import MapInfo

import re

class ParserComplevel(LumpParser):
    def parse(self, lump):
        complevels = {
            'vanilla' : 2,
            'boom'    : 9,
            'mbf'     : 11,
            'mbf21'   : 21,
            }
        
        for line in lump.decode('utf-8').split('\n'):
            for key, value in complevels.items():
                if key in line:
                    self.wadinfo.complevel = value
                    return
