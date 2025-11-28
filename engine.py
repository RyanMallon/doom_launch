import subprocess

class DoomEngine(object):
    def __init__(self, name, path):
        self.name = name
        self.path = path

    def serialize(self):
        return {
            'name' : self.name,
            'path' : self.path,
        }

    def deserialize(self, dictionary):
        self.name = dictionary.get(name)
        self.path = dictionary.get(path)

    def launch(self, doom_dir, pwad_list, extra_args):
        args = [self.path]
        if pwad_list and len(pwad_list) > 0:
            args.append('-file')
            args.extend(pwad_list)
        args.extend(extra_args)

        subprocess.run(args, cwd=doom_dir)
