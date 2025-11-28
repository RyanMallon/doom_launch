from bs4 import BeautifulSoup
from dsda_demo import DSDADemo

import requests
import json
import io
import re
import os

class DSDAWad(object):
    def __init__(self, dsda, name):
        self.dsda = dsda
        self.name = name
        self.prefix = None

    def url(self):
        return '{}/wads/{}'.format(self.dsda.base_url, self.name)

    def download(self):
        response = requests.get(self.url())
        if response.status_code != 200:
            raise Exception('Server returned {}'.format(response.status_code))

        wad_url = None
        soup = BeautifulSoup(response.content, 'html.parser')
        for a in soup.find_all('a', href=True):
            if a['href'].startswith('/files/wads/'):
                wad_url = '{}{}'.format(self.dsda.base_url, a['href'])
                break

        if not wad_url:
            raise Exception('File not found')

        if not self.prefix:
            # Try to resolve the demo prefix
            for a in soup.find_all('a', href=True):
                if a['href'].startswith('/files/demos'):
                    name = os.path.basename(a['href'])
                    tokens = re.split('[0-9]{2}', name)
                    if len(tokens) > 0:
                        self.prefix = tokens[0]
                        break

        response = requests.get(wad_url)
        if response.status_code != 200:
            raise Exception('Server returned {}'.format(response.status_code))

        return response.content

    def map_num_to_dsda_format(self, value):
        value = str(value).lower()
        m = re.match('map.*([0-9]{2})', value)
        if m:
            return 'Map {}'.format(m.group(1))

        return None

    def search_demo(self, map_num, category):
        params = {
            'wad'      : self.name,
            'level'    : self.map_num_to_dsda_format(map_num),
            'category' : category.dsda_name,
            }

        response = requests.get('{}/api/demos/records'.format(self.dsda.base_url), params=params)

        if response.status_code != 200:
            raise Exception('Server returned {}'.format(response.status_code))

        dictionary = json.loads(response.content)
        err = dictionary.get('error')
        if err is not None:
            return None

        return DSDADemo(self.dsda, self, response.content)

