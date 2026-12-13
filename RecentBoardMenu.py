import sys
import typing
from PyQt5.QtWidgets import (QWidget, QAction, QMenu,
                             QFileDialog, QMessageBox, QListWidget, QListWidgetItem,
                             QWidgetAction, QAbstractItemView, QToolTip)
from PyQt5.QtCore import Qt, QPoint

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
    def __init__(self, board_list,
                 open_callback: typing.Callable[[], None],
                 open_recent_callback: typing.Callable[[], None],
                 parent=None):
        super().__init__(parent)

        self.setStyleSheet(DARK_THEME)

        # A. Voce standard: "Apri file..."
        self.__open_dialog_action = self.addAction("Apri file...")
        self.__recent_callback = open_recent_callback

        # B. Separatore
        self.addSeparator()

        # C. QListWidget per i 10 file recenti
        self.list_widget = QListWidget()

        self.list_widget.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerItem)
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.__populate_list_widget()

        # Calcolo dell'altezza per 5 elementi esatti
        #ALTEZZA_RIGA = 29
        #ELEMENTI_VISIBILI = 5
        #self.list_widget.setFixedHeight(ALTEZZA_RIGA * ELEMENTI_VISIBILI)
        #self.list_widget.setFixedWidth(200)

        # Mostra il Tooltip anche durante la navigazione con tastiera (frecce)
        self.list_widget.currentItemChanged.connect(self.show_keyboard_tooltip)

        # Inserisci la lista nel menu
        widget_action = QWidgetAction(self)
        widget_action.setDefaultWidget(self.list_widget)
        self.addAction(widget_action)

        # Focus automatico alla lista all'apertura del menu
        self.aboutToShow.connect(self.set_list_focus)

        # open files
        self.list_widget.itemClicked.connect(self.select_file)
        self.__open_dialog_action.triggered.connect(open_callback)


    def __populate_list_widget(self) -> None:
        file_recenti = [f"/percorso/molto/lungo/del/documento_{i}.txt" for i in range(1, 11)]

        for i, file_path in enumerate(file_recenti, start=1):
            # Nel testo visibile mostriamo solo il nome generico
            item = QListWidgetItem(f"Recente {i}")

            # Impostiamo il percorso come ToolTip nativo (funziona al passaggio del mouse)
            item.setToolTip(file_path)

            # Salviamo comunque il path nei dati utente per poterlo aprire al click/enter
            item.setData(Qt.ItemDataRole.UserRole, file_path)

            self.list_widget.addItem(item)

    def set_list_focus(self):
        self.list_widget.setFocus()
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def show_keyboard_tooltip(self, current_item, previous_item):
        """Mostra il tooltip di fianco al menu quando l'utente naviga con le frecce"""
        if current_item and self.list_widget.hasFocus():
            rect = self.list_widget.visualItemRect(current_item)
            # Calcola la posizione globale a destra dell'elemento selezionato
            global_pos = self.list_widget.mapToGlobal(QPoint(rect.width(), rect.top()))
            QToolTip.showText(global_pos, current_item.toolTip(), self.list_widget)

    def select_file(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        QToolTip.hideText()  # Nasconde il tooltip alla selezione
        self.close()
        self.__recent_callback(path)

    def keyPressEvent(self, event):
        if self.list_widget.hasFocus() and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            current_item = self.list_widget.currentItem()
            if current_item:
                self.select_file(current_item)
        super().keyPressEvent(event)

    # @property
    # def open_file_dialog_action(self) -> QAction:
    #     return self.__act_open_dialog

    # def connect_recent_list_items(self, callback: typing.Callable[[], None]):
    #     # Eventi della lista
    #     self.list_widget.itemClicked.connect(callback)
    #
    # def connect_open_file_dialog(self, callback: typing.Callable[[], None]):
    #     self.__open_dialog_action.triggered.connect(callback)

