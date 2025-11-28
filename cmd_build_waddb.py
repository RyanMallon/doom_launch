from waddb_builder import WadDBBuilder
from dsda import DSDA

import argparse
import sys
import os

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build wad database')
    parser.add_argument('db_filename', help='Database filename')
    parser.add_argument('--scan-dirs', dest='dir_names', default=[], nargs='+',
                        help='Scan directories for wads')
    parser.add_argument('--dsda-resolve', action='append', default=[],
                        help='Resolve DSDA link for the given wad')

    args = parser.parse_args()
    
    dsda = DSDA()
    
    builder = WadDBBuilder()

    if os.path.exists(args.db_filename):
        builder.db.load(args.db_filename)

    for dir_name in args.dir_names:
        builder.scan_local_dir(dir_name)

    for wad_name in args.dsda_resolve:
        print('DSDA resolve {:s}: '.format(wad_name), end='', flush=True)
        local_wad = builder.db.get_wad_by_filename(wad_name)
        dsda_wad = builder.resolve_wad_on_dsda(dsda, local_wad)
        if dsda_wad:
            print(dsda_wad.url())
        else:
            print('Not found')

    builder.db.save(args.db_filename)
