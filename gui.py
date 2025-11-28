from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
import json
import sys
import os

from waddb import WadDB
from launcher_db import LauncherDatabase
import json_helper

class WADInfo(object):
    def __init__(self, data):
        self.data = data
    def filename(self):
        return os.path.basename(self.data['wad-filename'])

    def year(self):
        try:
            return '{}'.format(self.data['release-date'])
        except:
            return 'Unknown'

    def title(self):
        try:
            return self.data['title']
        except:
            return os.path.splitext(self.filename())[0]

    def num_maps(self):
        try:
            return len(self.data['maps'])
        except:
            return 0

class DialogAddSourcePort(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('Add source port')

        # TODO: validate fields before accepting dialog
        buttons = QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        self.widget_button_box = QDialogButtonBox(buttons)
        self.widget_button_box.accepted.connect(self.accept)
        self.widget_button_box.rejected.connect(self.reject)

        self.widget_name = QLineEdit()

        self.widget_binary = QLineEdit()
        self.widget_binary_button = QPushButton('...')
        self.widget_binary_button.clicked.connect(self.on_binary_button_clicked)

        self.widget_path = QLineEdit()
        self.widget_path_button = QPushButton('...')
        self.widget_path_button.clicked.connect(self.on_path_button_clicked)

        self.layout = QGridLayout()
        self.layout.addWidget(QLabel('Name:'), 1, 1)
        self.layout.addWidget(self.widget_name, 1, 2)
        self.layout.addWidget(QLabel('Binary:'), 2, 1)
        self.layout.addWidget(self.widget_binary, 2, 2)
        self.layout.addWidget(self.widget_binary_button, 2, 3)
        self.layout.addWidget(QLabel('Path:'), 3, 1)
        self.layout.addWidget(self.widget_path, 3, 2)
        self.layout.addWidget(self.widget_path_button, 3, 3)        
        self.layout.addWidget(self.widget_button_box, 4, 1)
        self.setLayout(self.layout)

    def name(self):
        return self.widget_name.text()

    def binary(self):
        return self.widget_binary.text()

    def path(self):
        return self.widget_path.text()

    def on_binary_button_clicked(self):
        filename, _ =  QFileDialog.getOpenFileName(parent=self, caption='Source port binary')
        if filename:
            self.widget_binary.setText(filename)
            if not self.widget_path.text():
                self.widget_path.setText(os.path.dirname(filename))

    def on_path_button_clicked(self):
        path, _ =  QFileDialog.getExistingDirectory(parent=self, caption='Source port path')
        if path:
            self.widget_path.setText(path)

class LauncherApp(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        
        self.app.aboutToQuit.connect(self.on_exit)

        self.wad_db = WadDB()
        self.wad_db.load_json(sys.argv[1])
        
        self.db = LauncherDatabase()

        # Build the GUI
        self.build_wad_table()

        self.widget_add_source_port_button = QPushButton('Add source port')
        self.widget_add_source_port_button.clicked.connect(self.on_add_source_port_button_clicked)

        self.layout = QVBoxLayout()
        self.layout.addWidget(self.widget_wad_table)
        self.layout.addWidget(self.widget_add_source_port_button)
        self.setLayout(self.layout)
        self.show()

    def on_exit(self):
        json_helper.to_file(self.db, 'launcher.json')

    def on_add_source_port_button_clicked(self):
        dialog = DialogAddSourcePort()
        if dialog.exec():
            self.db.add_source_port(dialog.name(), dialog.binary(), dialog.path())

    def ignore_wad(self, wad):
        #
        # TODO: this should be configurable to allow players to choose how
        # to filter wads.
        #
        if len(wad.maps) == 0:
            return True

        return False

    def build_wad_table(self):
        filtered_wads = []
        for wad in self.wad_db.wads:
            if not self.ignore_wad(wad):
                filtered_wads.append(wad)

        self.widget_wad_table = QTableWidget()
        self.widget_wad_table.setRowCount(len(filtered_wads))
        self.widget_wad_table.setSortingEnabled(True)
        self.widget_wad_table.setSelectionBehavior(QAbstractItemView.SelectRows)

        # FIXME - window size?
        self.widget_wad_table.setMinimumWidth(1024)
        self.widget_wad_table.setMinimumHeight(768)

        self.widget_wad_table.setColumnCount(3)
        self.widget_wad_table.setHorizontalHeaderLabels(['Title',
                                                         'Release year',
                                                         'Maps'])

        for i, wad in enumerate(filtered_wads):
            title = wad.title
            if not title:
                title = wad.wad_file[:-4]

            year = wad.release_year
            if not year:
                year = 'Unknown'
            else:
                year = '{}'.format(year)
            
            self.widget_wad_table.setItem(i, 0, QTableWidgetItem(title))
            self.widget_wad_table.setItem(i, 1, QTableWidgetItem(year))

            item = QTableWidgetItem()
            item.setData(Qt.DisplayRole, len(wad.maps))
            self.widget_wad_table.setItem(i, 2, item)

        self.widget_wad_table.resizeColumnsToContents()
        self.widget_wad_table.resizeRowsToContents()


if __name__ == '__main__':
    app = QApplication([])
    ex = LauncherApp(app)
    sys.exit(app.exec_())
