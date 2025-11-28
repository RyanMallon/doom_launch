import json

class DoomedJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if hasattr(obj, 'serialize'):
            return obj.serialize()
        else:
            return super().default(obj)

    def to_string(dictionary):
        return json.dumps(dictionary, cls=DoomedJSONEncoder, ensure_ascii=False, indent=4)

    def to_file(dictionary, filename):
        open(filename, 'w').write(to_string(dictionary))

def json_load(filename):
    fd = open(filename, 'r')
    return json.load(fd)

def json_save(filename, dictionary):
    string = json.dumps(dictionary, cls=DoomedJSONEncoder,
                        ensure_ascii=False, indent=4)
    open(filename, 'w').write(string)
