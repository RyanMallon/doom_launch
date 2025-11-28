import json

class SourcePort(object):
    def __init__(self):
        self.fields = {
            'name'   : None,
            'path'   : None,
            'binary' : None,
            }

    def serialize(self):
        return self.fields

    def deserialize(self, json_data):
        self.fields = json.loads(json_data)

    
        
