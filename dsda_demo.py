import requests
import json
import io
import os

class DSDADemo(object):
    def __init__(self, dsda, dsda_wad, json_search_result):
        self.dsda = dsda
        self.dsda_wad = dsda_wad

        dictionary = json.loads(json_search_result)
        self.player   = dictionary.get('player')
        self.time     = dictionary.get('time')
        self.category = dictionary.get('category')
        self.map_num  = dictionary.get('level')
        self.wad      = dictionary.get('wad')
        self.engine   = dictionary.get('engine')
        self.date     = dictionary.get('date')
        self.notes    = dictionary.get('notes')
        self.url      = dictionary.get('file')

    def download(self):
        response = requests.get(self.url)
        return response.content

    def basename(self):
        name = os.path.basename(self.url)
        name = os.path.splitext(name)[0]

        return name.lower()
