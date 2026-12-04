import sys

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QCompleter, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QPushButton, QSizeGrip, QSizePolicy, QVBoxLayout, QWidget,
)

from ProcessMonitor import Monitor  

BG = "#0c0c13"
CARD = "#13131d"
BORDER = "#24243a"
TEXT = "#f2f2f7"
MUTED = "#9a9ab0"
PURPLE = "#6d4aff"
PURPLE_DARK = "#2c1f68"
GREEN = "#3ddc84"
VIOLET = "#a855f7"
RED = "#f87171"

STYLE = f"""
* {{ font-family: 'Segoe UI', 'Inter', 'Helvetica Neue', sans-serif; color: {TEXT}; }}
QLabel {{ background: transparent; }}
#root {{ background: {BG}; border: 1px solid {BORDER}; border-radius: 16px; }}
#titlebar {{ background: {BG}; border-top-left-radius: 16px; border-top-right-radius: 16px;
             border-bottom: 1px solid {BORDER}; }}
#winbtn {{ background: transparent; border: none; font-size: 16px; }}
#winbtn:hover {{ background: #22222f; }}
#closebtn {{ background: transparent; border: none; font-size: 16px;
             border-top-right-radius: 16px; }}
#closebtn:hover {{ background: #c42b3a; }}

#card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; }}
#vs {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px;
       font-weight: 700; font-size: 16px; }}
#divider {{ background: {BORDER}; }}
#badge {{ background: rgba(239,68,68,0.16); color: {RED}; border-radius: 6px;
          padding: 3px 8px; font-size: 12px; font-weight: 600; }}

QComboBox {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px;
             padding: 0 0 0 20px; min-height: 58px; combobox-popup: 0; }}
QComboBox:hover {{ border-color: #3a3a5a; }}
QComboBox:focus {{ border-color: {PURPLE}; }}
QComboBox::drop-down {{ border: none; width: 46px; }}
QComboBox::down-arrow {{ image: none; }}
QComboBox QLineEdit {{ background: transparent; border: none; padding: 0;
                       font-size: 16px; font-weight: 600; selection-background-color: {PURPLE}; }}

QAbstractItemView {{ background: {CARD}; border: 1px solid {BORDER}; outline: none;
                     selection-background-color: {PURPLE_DARK}; padding: 4px; }}
QAbstractItemView::item {{ padding: 6px 12px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #34344d; border-radius: 4px; min-height: 24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

#goBtn {{ background: {PURPLE}; border: none; border-radius: 10px; padding: 0 34px;
          font-size: 15px; font-weight: 600; }}
#goBtn:hover {{ background: #7d5cff; }}
#goBtn:disabled {{ background: #23233a; color: #6a6a85; }}
"""


def css(size=14, weight=400, color=TEXT):
    return f"font-size:{size}px; font-weight:{weight}; color:{color}; background:transparent;"


def pretty(name):
    return name[:-4] if name.lower().endswith(".exe") else name


class Icon(QWidget):
    def __init__(self, kind, size=24, color=TEXT):
        super().__init__()
        self.kind, self.color = kind, color
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(self.width() / 24, self.height() / 24)
        pen = QPen(QColor(self.color), 1.7)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        getattr(self, f"_{self.kind}")(p)

    def _pulse(self, p):
        pts = ((2, 12), (7, 12), (10, 5), (14, 19), (17, 12), (22, 12))
        p.drawPolyline(QPolygonF([QPointF(x, y) for x, y in pts]))


class Dot(QLabel):
    def __init__(self, color, size=10):
        super().__init__()
        self.setFixedSize(size, size)
        self.setStyleSheet(f"background:{color}; border-radius:{size // 2}px;")


class Card(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("card")


class Bar(QWidget):
    def __init__(self, color):
        super().__init__()
        self.color = QColor(color)
        self.fraction = 0.0
        self.setFixedHeight(6)

    def set_fraction(self, f):
        self.fraction = max(0.0, min(1.0, f))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        r = QRectF(self.rect())
        p.setBrush(QColor("#1d1d2e"))
        p.drawRoundedRect(r, 3, 3)
        if self.fraction > 0:
            p.setBrush(self.color)
            w = max(r.height(), r.width() * self.fraction)
            p.drawRoundedRect(QRectF(0, 0, w, r.height()), 3, 3)


class AppCombo(QComboBox):
    def __init__(self):
        super().__init__()
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.setMaxVisibleItems(12)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.lineEdit().setPlaceholderText("Search or select an application…")
        c = self.completer()
        c.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        c.setFilterMode(Qt.MatchFlag.MatchContains)
        c.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self._names = []
        self._pending = None
        self.setCurrentIndex(-1)

    def set_names(self, names):
        self._pending = list(names)
        if self.view().isVisible() or self.completer().popup().isVisible():
            return
        self._apply()

    def _apply(self):
        names, self._pending = self._pending, None
        if names is None or names == self._names:
            return
        text = self.lineEdit().text()
        self.blockSignals(True)
        self.clear()
        self.addItems(names)
        self.setCurrentIndex(-1)
        self.lineEdit().setText(text)
        self.blockSignals(False)
        self._names = names

    def hidePopup(self):
        super().hidePopup()
        self._apply()

    def selected(self):
        i = self.findText(self.currentText().strip(), Qt.MatchFlag.MatchFixedString)
        return self.itemText(i) if i >= 0 else None

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(MUTED), 2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        x, y = self.width() - 26, self.height() / 2
        p.drawPolyline(QPolygonF([QPointF(x - 5, y - 2.5), QPointF(x, y + 2.5),
                                  QPointF(x + 5, y - 2.5)]))


class ResultCard(Card):
    def __init__(self, title):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 18)
        lay.setSpacing(16)

        head = QHBoxLayout()
        t = QLabel(title)
        t.setStyleSheet(css(15, 600))
        self.badge = QLabel()
        self.badge.setObjectName("badge")
        self.badge.hide()
        head.addWidget(t)
        head.addStretch()
        head.addWidget(self.badge)
        lay.addLayout(head)

        self.name_lbls, self.val_lbls, self.bars = [], [], []
        for color in (GREEN, VIOLET):
            block = QVBoxLayout()
            block.setSpacing(7)
            row = QHBoxLayout()
            row.setSpacing(10)
            n = QLabel()
            n.setStyleSheet(css(13, 400, MUTED))
            v = QLabel("—")
            v.setStyleSheet(css(14, 700))
            row.addWidget(Dot(color))
            row.addWidget(n)
            row.addStretch()
            row.addWidget(v)
            bar = Bar(color)
            block.addLayout(row)
            block.addWidget(bar)
            lay.addLayout(block)
            self.name_lbls.append(n)
            self.val_lbls.append(v)
            self.bars.append(bar)
        self.set_names("App A", "App B")

    def set_names(self, a, b):
        for lbl, n in zip(self.name_lbls, (a, b)):
            lbl.setText(pretty(n))

    def reset(self):
        for v, b in zip(self.val_lbls, self.bars):
            v.setText("—")
            b.set_fraction(0)
        self.badge.hide()

    def set_values(self, a_text, b_text, a_value=None, b_value=None, badge=""):
        self.val_lbls[0].setText(a_text)
        self.val_lbls[1].setText(b_text)
        if a_value is not None and b_value is not None and max(a_value, b_value) > 0:
            mx = max(a_value, b_value)
            self.bars[0].set_fraction(a_value / mx)
            self.bars[1].set_fraction(b_value / mx)
        else:
            for b in self.bars:
                b.set_fraction(0)
        self.badge.setText(badge)
        self.badge.setVisible(bool(badge))


class InsightRow(QWidget):
    def __init__(self, text, muted=False):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        if not muted:
            dot = Dot(PURPLE, 7)
            dot.setContentsMargins(0, 6, 0, 0)
            lay.addWidget(dot, 0, Qt.AlignmentFlag.AlignTop)
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setStyleSheet(css(14, 400, MUTED if muted else TEXT))
        lay.addWidget(lbl, 1)


class InsightsPanel(Card):
    EMPTY = "Select two applications and press Start Comparison."

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 20)
        lay.setSpacing(14)
        t = QLabel("Key Insights")
        t.setStyleSheet(css(16, 600))
        lay.addWidget(t)
        self.rows = QVBoxLayout()
        self.rows.setSpacing(12)
        lay.addLayout(self.rows)
        lay.addStretch()
        self.set_lines([])

    def set_lines(self, lines, placeholder=None):
        while self.rows.count():
            w = self.rows.takeAt(0).widget()
            if w:
                w.deleteLater()
        if not lines:
            self.rows.addWidget(InsightRow(placeholder or self.EMPTY, muted=True))
            return
        for text in lines:
            self.rows.addWidget(InsightRow(text))


class SummaryColumn(QWidget):
    def __init__(self):
        super().__init__()
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(4)
        self.name = QLabel("—")
        self.name.setStyleSheet(css(15, 600))
        self.sub = QLabel()
        self.sub.setStyleSheet(css(12, 400, MUTED))
        col.addWidget(self.name)
        col.addWidget(self.sub)
        col.addSpacing(8)
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(12)
        self.grid.setVerticalSpacing(8)
        self.grid.setColumnStretch(2, 1)
        col.addLayout(self.grid)
        col.addStretch()
        self._widgets = []

    def set_data(self, name="—", rows=(), subtitle=""):
        self.name.setText(pretty(name))
        self.sub.setText(subtitle)
        for w in self._widgets:
            w.deleteLater()
        self._widgets = []
        for r, (label, value) in enumerate(rows):
            k = QLabel(f"{label}:")
            k.setStyleSheet(css(14, 400, MUTED))
            v = QLabel(value)
            v.setStyleSheet(css(14))
            self.grid.addWidget(k, r, 0)
            self.grid.addWidget(v, r, 1)
            self._widgets += [k, v]


class SummaryPanel(Card):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 20)
        lay.setSpacing(14)
        t = QLabel("Summary")
        t.setStyleSheet(css(16, 600))
        lay.addWidget(t)
        body = QHBoxLayout()
        body.setSpacing(24)
        self.left, self.right = SummaryColumn(), SummaryColumn()
        div = QFrame()
        div.setObjectName("divider")
        div.setFixedWidth(1)
        body.addWidget(self.left, 1)
        body.addWidget(div)
        body.addWidget(self.right, 1)
        lay.addLayout(body, 1)


class TitleBar(QFrame):
    def __init__(self, window):
        super().__init__()
        self.win = window
        self.setObjectName("titlebar")
        self.setFixedHeight(46)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 0, 0, 0)
        lay.setSpacing(12)
        lay.addWidget(Icon("pulse", 28, PURPLE))
        name = QLabel("AppScope")
        name.setStyleSheet(css(14, 600))
        lay.addWidget(name)
        lay.addStretch()
        for sym, slot, obj in (("—", window.showMinimized, "winbtn"),
                               ("☐", self.toggle_max, "winbtn"),
                               ("✕", window.close, "closebtn")):
            b = QPushButton(sym)
            b.setObjectName(obj)
            b.setFixedSize(56, 46)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(slot)
            lay.addWidget(b)

    def toggle_max(self):
        self.win.showNormal() if self.win.isMaximized() else self.win.showMaximized()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and self.win.windowHandle():
            self.win.windowHandle().startSystemMove()

    def mouseDoubleClickEvent(self, _):
        self.toggle_max()


class ComparePage(QWidget):
    start_requested = pyqtSignal(str, str)

    METRICS = (("cpu", "CPU Usage"), ("memory", "Memory Usage"), ("disk", "Disk I/O"))
    IDLE_TEXT = "Pick two applications, then press Start Comparison."

    def __init__(self):
        super().__init__()

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 22)
        lay.setSpacing(18)

        h1 = QLabel("Application Comparison")
        h1.setStyleSheet(css(26, 700))
        self.status = QLabel(self.IDLE_TEXT)
        self.status.setStyleSheet(css(14, 400, MUTED))
        titles = QVBoxLayout()
        titles.setSpacing(2)
        titles.addWidget(h1)
        titles.addWidget(self.status)
        lay.addLayout(titles)

        row = QHBoxLayout()
        row.setSpacing(16)
        self.combo_a, self.combo_b = AppCombo(), AppCombo()
        vs = QLabel("VS")
        vs.setObjectName("vs")
        vs.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vs.setFixedSize(44, 44)
        self.btn = QPushButton("Start Comparison")
        self.btn.setObjectName("goBtn")
        self.btn.setFixedHeight(60)
        self.btn.setMinimumWidth(190)
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn.setEnabled(False)
        row.addWidget(self.combo_a, 1)
        row.addWidget(vs)
        row.addWidget(self.combo_b, 1)
        row.addWidget(self.btn)
        lay.addLayout(row)

        cards = QHBoxLayout()
        cards.setSpacing(16)
        self.cards = {key: ResultCard(title) for key, title in self.METRICS}
        for c in self.cards.values():
            cards.addWidget(c, 1)
        lay.addLayout(cards)

        bottom = QHBoxLayout()
        bottom.setSpacing(16)
        self.insights, self.summary = InsightsPanel(), SummaryPanel()
        bottom.addWidget(self.insights, 1)
        bottom.addWidget(self.summary, 1)
        lay.addLayout(bottom, 1)

        self.combo_a.editTextChanged.connect(self._update_button)
        self.combo_b.editTextChanged.connect(self._update_button)
        self.btn.clicked.connect(self._on_button)

    def set_names(self, names):
        self.combo_a.set_names(names)
        self.combo_b.set_names(names)

    def set_metric(self, key, a_text, b_text, a_value=None, b_value=None, badge=""):
        self.cards[key].set_values(a_text, b_text, a_value, b_value, badge)

    def set_insights(self, lines):
        self.insights.set_lines(lines)

    def set_summary(self, a_name, a_rows, b_name, b_rows, a_sub="", b_sub=""):
        self.summary.left.set_data(a_name, a_rows, a_sub)
        self.summary.right.set_data(b_name, b_rows, b_sub)

    def set_status(self, text):
        self.status.setText(text)

    def _update_button(self, *_):
        ok = self.combo_a.selected() is not None and self.combo_b.selected() is not None
        self.btn.setEnabled(ok)

    def _on_button(self):
        a, b = self.combo_a.selected(), self.combo_b.selected()
        if not (a and b):
            return
        for card in self.cards.values():
            card.set_names(a, b)
            card.reset()
        self.summary.left.set_data(a)
        self.summary.right.set_data(b)
        self.insights.set_lines([], "Comparing…")
        self.status.setText("Comparing…")
        self.start_requested.emit(a, b)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AppScope")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(1280, 820)
        self.setMinimumSize(1000, 680)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        root = QFrame()
        root.setObjectName("root")
        outer.addWidget(root)

        v = QVBoxLayout(root)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addWidget(TitleBar(self))
        self.page = ComparePage()
        v.addWidget(self.page, 1)

        self.grip = QSizeGrip(self)
        self.grip.setFixedSize(16, 16)

        self.page.start_requested.connect(self.start_comparison)

        self.refresh_processes()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_processes)
        self.timer.start(5000)

    def refresh_processes(self):
        self.page.set_names(Monitor().get_processes())

    def start_comparison(self, app1, app2):
        insights = Monitor().compare_processes(app1, app2)
        self.page.set_insights(insights)
        self.page.set_status("Comparison finished.")

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.grip.move(self.width() - 18, self.height() - 18)
        self.grip.raise_()


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
