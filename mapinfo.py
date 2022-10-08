import re

class MapInfo(object):
    def __init__(self, lump_name):
        self.lump_name = lump_name
        self.title = None

    def serialize(self):
        return {
            'title' : self.title
        }

    def deserialize(self, dictionary):
        self.title = dictionary['title']

    @staticmethod
    def fixup_title(title):
        #
        # Remove prefixes like 'level xx' or 'mapxx'. The map number can
        # already be determined from the lump name.
        #
        prefixes = [
            '[Ll][Ee][Vv][Ee][Ll] [0-9]{1,2}',
            '[Mm][Aa][Pp] ?[0-9]{1,2}',
            '[Mm] ?[0-9]{1,2}',
            '[0-9]{1,2}',
            '[Ee][0-9][Mm][0-9]{1,2}',
        ]

        name = title.strip().replace('\\r', '')

        for prefix in prefixes:
            m = re.match('^{} ?[:.-]+ ?([^$]*)$'.format(prefix), name)
            if m:
                name = m.groups(1)[0]

        return name

