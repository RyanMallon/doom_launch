class DialogWadSelect(QDialog):
    def __init__(self, wad_db):
        super().__init__()
        self.setWindowTitle('WAD Select')
        self.wad_db = wad_db

        self.build_table()
        self.layout = QVBoxLayout()
        self.layout.addWidget(self.widget_wad_table)
        self.setLayout(self.layout)
        self.show()

    def wad_title(self, wad):
        title = wad.title
        if not title:
            title = wad.wad_file[:-4]
        
        return title

    def wad_author(self, wad):
        author = wad.author
        if not author:
            author = 'Unknown'

        return author

    def wad_year(self, wad):
        year = wad.release_year
        if not year:
            return 'Unknown'

    def wad_num_maps(self, wad):
        return len(wad.maps)

    def wad_engine(self, wad):
        engine = wad.engine
        if not engine:
            engine = 'Unknown'

        return engine

    def build_table(self):
        columns = {
            'Title'  : self.wad_title,
            'Author' : self.wad_author,
            'Year'   : self.wad_year,
            'Maps'   : self.wad_num_maps,
            'Engine' : self.wad_engine,
        }
        
        wads = self.wad_db.wads

        self.widget_wad_table = QTableWidget()
        self.widget_wad_table.setRowCount(len(wads))
        self.widget_wad_table.setSortingEnabled(True)
        self.widget_wad_table.setSelectionBehavior(QAbstractItemView.SelectRows)

        self.widget_wad_table.setColumnCount(len(columns))
        self.widget_wad_table.setHorizontalHeaderLabels(columns.keys())

        for i, wad in enumerate(wads):
            for j, (column_name, column_func) in enumerate(columns.items()):
                value = column_func(wad)
                self.widget_wad_table.setItem(i, j, QTableWidthItem(value))

        self.widget_wad_table.resizeColumnsToContents()
        self.widget_wad_table.resizeRowsToContents()
