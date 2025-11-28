import json

from json_helper import DoomedJSONEncoder 

class LauncherDatabase(object):
    def __init__(self):
        self.fields = {
            'source-ports' : [],
            }

    def add_source_port(self, name, binary, path):
        sp = {
            'name'   : name,
            'binary' : binary,
            'path'   : path,
            }

        self.fields['source-ports'].append(sp)

    def serialize(self):
        return self.fields

    def deserialize(self, json_data):
        self.fields = json.loads(json_data)
