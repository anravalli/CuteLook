import sys
import typing
from PyQt5.QtWidgets import (QWidget, QAction, QMenu,
                             QFileDialog, QMessageBox, QListWidget, QListWidgetItem,
                             QWidgetAction, QAbstractItemView, QToolTip)
from PyQt5.QtCore import Qt, QPoint
from CuteLookConfig import RefBoard

DARK_THEME = """
            QMenu {
                background-color: #2b2b2b;
                border: 1px solid #454545;
                padding: 4px 0px;
            }
            QMenu::item {
                background-color: transparent;
                color: #e0e0e0;
                padding: 6px 14px;
            }
            QMenu::item:selected {
                background-color: #0d6efd;
                color: #ffffff;
            }
            QMenu::separator {
                height: 1px;
                background-color: #454545;
                margin: 4px 0px;
            }

            QListWidget {
                background-color: #2b2b2b;
                border: none;
                outline: none;
            }
            QListWidget::item {
                color: #e0e0e0;
                padding: 6px 14px;
            }
            QListWidget::item:hover, QListWidget::item:selected {
                background-color: #0d6efd;
                color: #ffffff;
            }

            /* Nasconde le barre di scorrimento */
            QScrollBar:vertical, QScrollBar:horizontal {
                width: 0px;
                height: 0px;
                background: transparent;
            }

            /* Stile opzionale per rendere il Tooltip scuro e leggibile */
            QToolTip {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #555555;
                padding: 4px;
            }
        """

class RecentBoardMenu(QMenu):
    #__action_open: QAction = None
    #__open_menu: QMenu = None
    __open_dialog_action: QAction = None
    __recent_callback: typing.Callable[[str], None] = None
    def __init__(self,
                 open_callback: typing.Callable[[], None],
                 open_recent_callback: typing.Callable[[str], None],
                 parent=None):
        super().__init__(parent)

        self.setStyleSheet(DARK_THEME)

        # A. Standard "Open" entry"
        self.__open_dialog_action = self.addAction("Open Board")
        self.__recent_callback = open_recent_callback

        # B. Separator
        self.addSeparator()

        # C. Set up the list widget for recents boards
        self.list_widget = QListWidget()

        self.list_widget.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerItem)
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Compute the list_widget height to show only the first 5 items
        dummy_item = QListWidgetItem("dummy")
        self.list_widget.addItem(dummy_item)
        row_height = self.list_widget.sizeHintForRow(0) + self.list_widget.spacing() * 2
        #print(f"row height: {row_height}")
        margins = self.list_widget.viewportMargins()
        #print(f"margins: {margins.bottom()} - {margins.top()}")
        widget_frame_height = self.list_widget.frameWidth() * 2
        #print(f"frame: {widget_frame_height}")
        visible_items = 8 # 5 plus a bit of magic :-)
        self.list_widget.setFixedHeight((row_height + widget_frame_height) * visible_items + margins.top() + margins.bottom())
        self.list_widget.setFixedWidth(200)
        print(f"list height: {self.list_widget.height()}")

        # Configure tooltips to showup also with keyboard navigation
        self.list_widget.currentItemChanged.connect(self.show_keyboard_tooltip)

        # Add list to menu
        widget_action = QWidgetAction(self)
        widget_action.setDefaultWidget(self.list_widget)
        self.addAction(widget_action)

        # Automatically focus on the recent list at menu opening
        self.aboutToShow.connect(self.set_list_focus)

        # open files
        self.list_widget.itemClicked.connect(self.select_file)
        self.__open_dialog_action.triggered.connect(open_callback)


    def update_recent_list(self, board_list: list[RefBoard]) -> None:
        if not board_list:
            return
        # clear the list
        self.list_widget.clear()
        for board in board_list:
            str_file_path = str(board.path)
            # set up new item
            item = QListWidgetItem(board.name)
            item.setToolTip(str_file_path)
            item.setData(Qt.ItemDataRole.UserRole, str_file_path)

            #add new item to the list
            self.list_widget.addItem(item)

    def set_list_focus(self):
        self.list_widget.setFocus()
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def show_keyboard_tooltip(self, current_item, previous_item):
        if current_item and self.list_widget.hasFocus():
            rect = self.list_widget.visualItemRect(current_item)

            # set the tooltip position at right of the selected item
            global_pos = self.list_widget.mapToGlobal(QPoint(rect.width(), rect.top()))
            QToolTip.showText(global_pos, current_item.toolTip(), self.list_widget)

    def select_file(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        QToolTip.hideText()  # hide tooltip on selection
        self.close()
        self.__recent_callback(path)

    def keyPressEvent(self, event):
        if self.list_widget.hasFocus() and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            current_item = self.list_widget.currentItem()
            if current_item:
                self.select_file(current_item)
        super().keyPressEvent(event)
