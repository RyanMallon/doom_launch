import dateutil
import re

class TxtParser(object):
    def __init__(self, filename, wadinfo):
        self.filename = filename
        self.wadinfo  = wadinfo

    def parse(self):
        keys = [
            ('title',                  'title',        None),
            ('release date',           'release_year', self.fixup_field_release_year),
            ('date of release',        'release_year', self.fixup_field_release_year),
            ('author',                 'author',       None),
            ('advanced engine needed', 'engine',       self.fixup_field_engine),
        ]

        lines = open(self.filename, 'r', errors='ignore').readlines()

        for line in lines:
            for txt_key, db_key, fixup in keys:
                try:
                    line_key, line_value = line.split(':')
                    line_value = line_value.strip()
                except:
                    continue

                m = re.match('^{}[ \t]+$'.format(txt_key), line_key.lower())
                if m:
                    if fixup:
                        line_value = fixup(line_value)
                        if line_value is None:
                            continue

                    setattr(self.wadinfo, db_key, line_value)

    def engine_required_vanilla(self, value):
        return value.startswith('none') or value.startswith('no')

    def engine_required_limit_removing(self, value):
        m = re.search('limit[ -]removing', value)
        if m:
            return True

        m = re.search('extended[ -]nodes', value)
        if m:
            return True

        return False

    def engine_required_boom(self, value):
        m = re.search('boom[ -]compatible', value)
        if m:
            return True

        m = re.search('dsda[ -]doom', value)
        if m:
            return True

        return 'boom' in value

    def engine_required_mbf21(self, value):
        if 'mbf21' in value:
            return True

        return False

    def engine_required_mbf(self, value):
        if 'mbf' in value:
            return True

        m = re.search('marine\'?s[ -]best[ -]friend', value)
        if m:
            return True

        return False

    def fixup_field_engine(self, value):
        #
        # These are ordered so that if a WAD lists something like
        # 'limit-removing or boom' the required engine will be the lowest
        # common denomintor of 'limit-removing'.
        #
        fixups = [
            ('vanilla',        self.engine_required_vanilla),
            ('limit-removing', self.engine_required_limit_removing),
            ('boom',           self.engine_required_boom),
            ('mbf21',          self.engine_required_mbf21),
            ('mbf',            self.engine_required_mbf),
        ]

        for new_value, func in fixups:
            if func(value.lower()) == True:
                return new_value

        return 'unknown ({})'.format(value)

    def fixup_field_release_year(self, value):
        #
        # Only try to extract the release year since DD/MM and MM/DD are
        # ambiguous in some cases. Year is fine grained enough.
        #
        year = None

        try:
            year = int(dateutil.parser.parse(value).strftime('%Y'), 10)
        except:
            m = re.search('199[3-9]', value)
            if m:
                year = int(m.group(0), 10)

            else:
                m = re.search('(20[0-9][0-9])', value)
                if m:
                    year = int(m.group(0), 10)

        return year
