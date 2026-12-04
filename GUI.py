import sys

from PyQt6.QtWidgets import QApplication, QListWidget, QMainWindow, QVBoxLayout, QWidget, QPushButton
from PyQt6.QtCore import QTimer, Qt

from ProcessMonitor import Monitor


class MainWindow(QMainWindow):
    
    def refresh_processes(self):
        processes = sorted(set(Monitor().get_processes()), key=str.casefold)

        for widget in [self.process_list1, self.process_list2]:

            # Save current scroll position
            scroll_position = widget.verticalScrollBar().value()

            # Save selected item
            current = widget.currentItem().text() if widget.currentItem() else None

            widget.clear()
            widget.addItems(processes)

            # Restore selection
            if current:
                items = widget.findItems(current, Qt.MatchFlag.MatchExactly)
                if items:
                    widget.setCurrentItem(items[0])

            # Restore scroll position
            widget.verticalScrollBar().setValue(scroll_position)
                    
                    
    def on_selection_changed(self, text):
        print("selected:", text)
        
        
    def start_comparison(self, app1, app2):
        Monitor().compare_processes(app1, app2)
        
    def __init__(self):
        super().__init__()
        self.setWindowTitle("App")
        self.setFixedSize(1440, 900)

        self.process_list1 = QListWidget()
        self.process_list2 = QListWidget()

        
        # Fill Combo Boxes
        self.refresh_processes()

        # Automatically refresh every 5 seconds
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_processes)
        self.timer.start(5000)

        self.start_button = QPushButton("Start Comparison")
        
        # React to button press,
        # Retrieves applications from comboboxes for comparison
        self.start_button.clicked.connect(
            lambda: self.start_comparison(
                app1 = self.process_list1.currentItem().text(),
                app2 = self.process_list2.currentItem().text()
            )
        )



        layout = QVBoxLayout()
        layout.addWidget(self.process_list1)
        layout.addWidget(self.process_list2)
        layout.addWidget(self.start_button)


        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
