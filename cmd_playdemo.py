from dsda import DSDA
from dsda_wad import DSDAWad
from dsda_demo import DSDADemo
from wad_db import WadDB
from engine import DoomEngine
import file_utils

import argparse
import sys
import os
import re

def get_demo_file(path, basename, ext):
    filenames = file_utils.find_files(path, '*.{}'.format(ext))

    # Check for just a single file with the correct extension
    if len(filenames) == 1:
        return filenames[0]

    # Check for file matching the demo name
    for filename in filenames:
        name = os.path.basename(filename)
        name = os.path.splitext(name)[0].lower()

        if name == basename:
            return filename

    # Some people do demo packs, try to find a matching map number/prefix
    for filename in filenames:
        name = os.path.basename(filename)
        name = os.path.splitext(name)[0].lower()
        
        re.search('[0-9]{2}', name)
        

    return None

def get_demo_lmp_and_txt(path, basename):
    lmp_filename = get_demo_file(path, basename, 'lmp')
    txt_filename = get_demo_file(path, basename, 'txt')

    return (lmp_filename, txt_filename)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Play DSDA demo')
    parser.add_argument('db_filename', help='Database filename')
    parser.add_argument('wad_filename', help='WAD filename')
    parser.add_argument('map_num', help='Map number')
    parser.add_argument('category', help='Speedrun category')

    args = parser.parse_args()

    dsda = DSDA()

    db = WadDB()
    db.load(args.db_filename)

    wad = db.get_wad_by_filename(args.wad_filename)
    if not wad.dsda_name:
        print('DSDA name for {} not set'.format(args.wad_filename))
        sys.exit(1)

    category = DSDA.get_category(args.category)
    if not category:
        print('Unknown category')
        sys.exit(1)
    
    dsda_wad = DSDAWad(dsda, wad.dsda_name)
    demo = dsda_wad.search_demo(args.map_num, category)
    if not demo:
        print('No demo found')
        sys.exit(1)

    print('Wad:      {}'.format(demo.wad))
    print('Map:      {}'.format(demo.map_num))
    print('Category: {}'.format(demo.category))
    print('Player:   {}'.format(demo.player))
    print('Time:     {}'.format(demo.time))

    demo_data = demo.download()
    tmp_path = file_utils.unzip_mem(demo_data)
    print('PATH: {}'.format(tmp_path))

    lmp_filename, txt_filename = get_demo_lmp_and_txt(tmp_path, demo.basename())

    lines = open(txt_filename, 'r').readlines()
    print(''.join(lines))

    # HACK
    engine = DoomEngine('dsda-doom', '/local/games/doom/dsda-doom')
    engine.launch('/local/games/doom',
                  [wad.fullpath()],
                  ['-config', '/local/games/doom/playback.cfg',
                   '-playdemo', lmp_filename])
