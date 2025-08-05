import sys
import sqlite3
from PyQt5 import QtCore, QtGui, QtWidgets

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(900, 675)
        MainWindow.setStyleSheet("background-color: rgb(192, 200, 104);")

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.verticalLayout = QtWidgets.QVBoxLayout(self.centralwidget)

        # Team name input
        self.nameLayout = QtWidgets.QHBoxLayout()
        self.nameLabel = QtWidgets.QLabel("Team Name:")
        self.nameEdit = QtWidgets.QLineEdit()
        self.nameEdit.textChanged.connect(self.set_team_name)
        self.nameLayout.addWidget(self.nameLabel)
        self.nameLayout.addWidget(self.nameEdit)
        self.verticalLayout.addLayout(self.nameLayout)

        # Top layout for player counts
        self.topLayout = QtWidgets.QHBoxLayout()
        self.label_bat = QtWidgets.QLabel("Batsmen")
        self.e1 = QtWidgets.QLineEdit(); self.e1.setReadOnly(True)
        self.label_bwl = QtWidgets.QLabel("Bowlers")
        self.e2 = QtWidgets.QLineEdit(); self.e2.setReadOnly(True)
        self.label_ar = QtWidgets.QLabel("All Rounders")
        self.e3 = QtWidgets.QLineEdit(); self.e3.setReadOnly(True)
        self.label_wk = QtWidgets.QLabel("Wicketkeepers")
        self.e4 = QtWidgets.QLineEdit(); self.e4.setReadOnly(True)
        for widget in [self.label_bat, self.e1, self.label_bwl, self.e2, self.label_ar, self.e3, self.label_wk, self.e4]:
            self.topLayout.addWidget(widget)
        self.verticalLayout.addLayout(self.topLayout)

        # Player category selection
        self.categoryBox = QtWidgets.QGroupBox("Player Categories")
        self.radioLayout = QtWidgets.QHBoxLayout(self.categoryBox)
        self.rb1 = QtWidgets.QRadioButton("BAT")
        self.rb2 = QtWidgets.QRadioButton("BOWL")
        self.rb3 = QtWidgets.QRadioButton("AR")
        self.rb4 = QtWidgets.QRadioButton("WK")
        for rb in [self.rb1, self.rb2, self.rb3, self.rb4]:
            self.radioLayout.addWidget(rb)
            rb.toggled.connect(self.ctg)
        self.verticalLayout.addWidget(self.categoryBox)

        # List widgets for available and selected players
        self.mainLayout = QtWidgets.QHBoxLayout()
        self.list1 = QtWidgets.QListWidget()
        self.list1.itemDoubleClicked.connect(self.removelist1)
        self.list2 = QtWidgets.QListWidget()
        self.list2.itemDoubleClicked.connect(self.removelist2)
        self.mainLayout.addWidget(self.list1)
        self.mainLayout.addWidget(self.list2)
        self.verticalLayout.addLayout(self.mainLayout)

        # Point tracking
        self.btn1 = QtWidgets.QPushButton("Available Points : 1000")
        self.btn2 = QtWidgets.QPushButton("Points used : 0")
        self.verticalLayout.addWidget(self.btn1)
        self.verticalLayout.addWidget(self.btn2)

        # Team name display
        self.team_name_label = QtWidgets.QLabel("???")
        self.verticalLayout.addWidget(self.team_name_label)

        MainWindow.setCentralWidget(self.centralwidget)

        # Initialize state
        self.bat = 0
        self.bwl = 0
        self.ar = 0
        self.wk = 0
        self.avl = 1000
        self.used = 0

    def set_team_name(self, name):
        self.team_name_label.setText(name)

    def ctg(self):
        ctgr = ''
        if self.rb1.isChecked(): ctgr = 'BAT'
        elif self.rb2.isChecked(): ctgr = 'BWL'
        elif self.rb3.isChecked(): ctgr = 'AR'
        elif self.rb4.isChecked(): ctgr = 'WK'
        self.fillList(ctgr)

    def fillList(self, ctgr):
        if self.team_name_label.text() == '???' or self.team_name_label.text().strip() == "":
            self.showdlg("Please enter a team name.")
            return
        self.list1.clear()
        selected = [self.list2.item(i).text() for i in range(self.list2.count())]
        for row in conn.execute("SELECT player FROM stats WHERE ctg=?", (ctgr,)):
            if row[0] not in selected:
                self.list1.addItem(row[0])

    def removelist1(self, item):
        ctgr = self.get_category()
        if self.criteria(ctgr, item.text()):
            self.list1.takeItem(self.list1.row(item))
            self.list2.addItem(item.text())
            self.showstatus()

    def removelist2(self, item):
        name = item.text()
        row = conn.execute("SELECT player, value, ctg FROM stats WHERE player=?", (name,)).fetchone()
        self.avl += row[1]
        self.used -= row[1]
        if row[2] == "BAT": self.bat -= 1
        elif row[2] == "BWL": self.bwl -= 1
        elif row[2] == "AR": self.ar -= 1
        elif row[2] == "WK": self.wk -= 1
        self.list2.takeItem(self.list2.row(item))
        if self.get_category() == row[2]:
            self.list1.addItem(row[0])
        self.showstatus()

    def get_category(self):
        if self.rb1.isChecked(): return 'BAT'
        if self.rb2.isChecked(): return 'BWL'
        if self.rb3.isChecked(): return 'AR'
        if self.rb4.isChecked(): return 'WK'
        return ''

    def criteria(self, ctgr, name):
        msg = ''
        if ctgr == "BAT" and self.bat >= 5: msg = "Maximum 5 batsmen allowed"
        elif ctgr == "BWL" and self.bwl >= 5: msg = "Maximum 5 bowlers allowed"
        elif ctgr == "AR" and self.ar >= 3: msg = "Maximum 3 all-rounders allowed"
        elif ctgr == "WK" and self.wk >= 1: msg = "Only 1 wicketkeeper allowed"
        if msg:
            self.showdlg(msg)
            return False
        value = conn.execute("SELECT value FROM stats WHERE player=?", (name,)).fetchone()[0]
        if self.avl < value:
            self.showdlg("Not enough points")
            return False
        self.avl -= value
        self.used += value
        if ctgr == "BAT": self.bat += 1
        elif ctgr == "BWL": self.bwl += 1
        elif ctgr == "AR": self.ar += 1
        elif ctgr == "WK": self.wk += 1
        return True

    def showstatus(self):
        self.e1.setText(str(self.bat))
        self.e2.setText(str(self.bwl))
        self.e3.setText(str(self.ar))
        self.e4.setText(str(self.wk))
        self.btn1.setText(f"Available Points : {self.avl}")
        self.btn2.setText(f"Points used : {self.used}")

    def showdlg(self, msg):
        QtWidgets.QMessageBox.information(None, "Dream Team Selector", msg)

if __name__ == "__main__":
    conn = sqlite3.connect("fantasy.db")
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    MainWindow.show()
    sys.exit(app.exec_())
