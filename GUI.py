import sys
from ProcessMonitor import Monitor
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget)

class MainWindow(QMainWindow):
    
    app = QApplication(sys.argv)

    p = Monitor()

    processes = p.get_processes()
    for process in processes:
        self.comboBox.addItem(process)
