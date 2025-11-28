from collections import namedtuple
from bs4 import BeautifulSoup
import requests
import json
import re
import os

from dsda_demo import DSDADemo
from dsda_wad import DSDAWad

class DSDA(object):
    Category = namedtuple('Category', 'dsda_name file_code flags')
    categories = {
        'uv-max'   : Category('UV Max',   '-', []),
        'uv-speed' : Category('UV Speed', '-', []),
        'pacifist' : Category('Pacifist', 'p', []),
    }

    def __init__(self, base_url='https://dsdarchive.com'):
        self.base_url = base_url

    @staticmethod
    def get_category(name):
        return DSDA.categories[name]

    def search_wad_by_name(self, name):
        #
        # DSDA doesn't currently have a search API so do a basic parsing of
        # of the HTML instead. If a search results in a single result it will
        # go to the wad page, otherwise it will return a list of possible
        # results.
        #
        params = {
            'utf8'   : '%E2%9C%93',
            'search' : name,
            'commit' : 'Search',
        }

        response = requests.get('{}/search'.format(self.base_url), params=params)
        if response.status_code != 200:
            raise Exception('Server returned {}'.format(response.status_code))

        wads = []

        soup = BeautifulSoup(response.content, 'html.parser')
        if response.url.startswith('{}/search'.format(self.base_url)):
            for a in soup.find_all('a', href=True):
                if a['href'].startswith('/wads/'):
                    dsda_wad_name = os.path.basename(a['href'])
                    wad_name = a.text
                    try:
                        index = wad_name.rindex(' (')
                        wad_name = wad_name[0:index]
                    except:
                        pass
                    
                    wads.append(DSDAWad(self, dsda_wad_name))
        else:
            dsda_wad_name = os.path.basename(response.url)
            title = soup.find('title')
            wad_name = title.text
            if title.text.endswith(' | DSDA'):
                wad_name = wad_name[:-7]

            wads.append(DSDAWad(self, dsda_wad_name))

        return wads
