import sys

from dsda import DSDA

def dsda_find_wad(self, dsda, wadinfo, verify_hash=False):
    # Names to try searching for
    names = (
        os.path.splitext(wadinfo.wad_file)[0],
        wadinfo.title,
        )

    for name in names:
        dsda_wads = dsda.search_wad_by_name(name)
        if len(dsda_wads) == 1:
            if verify_hash and not match_local_wad_hash(wadinfo.fullpath()):
                continue

            return dsda_wads[0]

    return None

if __name__ == '__main__':
    dsda = DSDA()

    x = dsda.search_wad_by_name(sys.argv[1])
    for w in x:
        print("{}, {}".format(w.dsda.base_url, w.name))
    
