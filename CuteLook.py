#!/usr/bin/env python3

import sys

from pathlib import Path
from platformdirs import user_config_dir

# from ReferenceImageView import *
from PyQt5.QtWidgets import QApplication
from ReferenceBoardView import ReferenceBoardView
from ReferenceBoard import ReferenceBoard
from ReferenceBoardModels import ReferenceBoardModel
from CuteLookConfig import CuteLookConfig, RefBoard


class CuteLook:
    _boards: dict[int, ReferenceBoard] = {}
    _app_config: CuteLookConfig = CuteLookConfig()
    _app_config_path: Path = Path("~/.config/CuteLook.conf")
    _next_board_id = 0

    def __init__(self, board_path: str = "") -> None:
        super().__init__()
        # print("Loading Configuration")
        config_dir = Path(user_config_dir())
        self._app_config_path = config_dir / "CuteLook.conf"
        if self._app_config_path.exists() and self._app_config_path.is_file():
            self.loadConfig()
        else:
            config_dir.mkdir(parents=True, exist_ok=True)
            self.updateConfigFile()

        # print(f"board_path: {board_path}")
        self.openBoard(board_path)

    def boardFactory(self, path: str):
        # print(f"CuteLook - boardFactory ({path})")
        # 1. create the model
        board_model = None
        board_path = Path(path).resolve()
        is_new = True
        has_name = False

        if board_path.exists() and board_path.is_file():
            # print(f"Opening board: {board_path}")
            with open(board_path, "r", encoding="utf-8") as f:
                json_board = f.read()
            board_model = ReferenceBoardModel.model_validate_json(json_board)
            is_new = False
            has_name = True
        else:
            # print("Creating new empty board")
            board_model = ReferenceBoardModel()
            board_path = Path(
                str(Path.home()) + "/" + board_model.board_name + ".refboard"
            )

        # 1. get board id
        # board ids are per session and incremental
        new_board_id = self._next_board_id
        self._next_board_id += 1

        # 2. create the view
        board_view = ReferenceBoardView(new_board_id)

        # 3. create the controller
        new_board = ReferenceBoard(new_board_id, board_model, board_view)
        new_board.is_new = is_new
        new_board.has_name = has_name
        new_board.board_path = board_path

        # 4. connect relevant view's signals to manager (this)
        # print("CuteLook - connect signals")
        board_view.close_board.connect(self.closeBoard)
        board_view.new_board.connect(self.openBoard)

        # 5. store the board
        self._boards[new_board_id] = new_board

        if not new_board.is_new:
            self.addBoardToRecent(new_board)

    def closeBoard(self, board_id: int) -> None:
        print(f"CuteLook - close board: {board_id}")
        try:
            if self._boards[board_id].canBeClosed():
                # print(f"Storing state for board {board_id}")
                self.storeBoardState(board_id)
                self._boards[board_id].close()
                # print(f"removing board {board_id}")
                del self._boards[board_id]
                # print("...removed")

            if not len(self._boards):
                print("Last board closed: exit")

        except Exception as e:
            print(f'Excepltion cought while closing board "{board_id}":\n\t{e}')

    # callback for UI open_board action
    def openBoard(self, board_path: str) -> None:
        print(f"CuteLook - openBoard ({board_path})")
        print(f"num of open boards: {len(self._boards)}")
        if len(self._boards) == 1:
            first_board_key = next(iter(self._boards))
            if self._boards[first_board_key].is_new:
                self.closeBoard(self._boards[first_board_key].board_id)
        self.boardFactory(board_path)
        self.updateConfigFile()

    def storeBoardState(self, board_id: int) -> None:
        # print("storeBoardState")
        board_view_state = self._boards[board_id].getViewState()
        board_path = self._boards[board_id].board_path
        for saved_board in self._app_config.recent_boards:
            if board_path == saved_board.path:
                # update existing board
                # print("update existing board")
                saved_board.view_state = board_view_state
                break
        self.updateConfigFile()

    def updateConfigFile(self) -> None:
        # print("updateConfigFile")
        with open(self._app_config_path, "w", encoding="utf-8") as f:
            json_output = self._app_config.model_dump_json(indent=4)
            f.write(json_output)

    def loadConfig(self) -> None:
        with open(self._app_config_path, "r", encoding="utf-8") as f:
            json_cfg = f.read()
        self._app_config = CuteLookConfig.model_validate_json(json_cfg)

    def addBoardToRecent(self, board: ReferenceBoard) -> None:
        is_recent = False
        for i, saved_board in enumerate(self._app_config.recent_boards):
            # check if the board is already in the recent list
            if board.board_path == saved_board.path:
                # view state is stored only for recents boards
                board.restoreViewState(saved_board.view_state)
                # move on to the top of recent boards list
                self._app_config.recent_boards.pop(i)
                self._app_config.recent_boards.insert(0, saved_board)
                # confirm the board is already in the recent list
                is_recent = True
                break
        if not is_recent:
            board_list_entry = RefBoard()
            board_list_entry.path = board.board_path
            board_list_entry.view_state = board.getViewState()  # FIXME review needed
            self._app_config.recent_boards.insert(0, board_list_entry)


if __name__ == "__main__":
    # QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)

    ref_board = ""
    if len(sys.argv) > 1:
        ref_board = sys.argv[1]
        # print(f"Loading reference board: {ref_board}")
    cl = CuteLook(ref_board)
    sys.exit(app.exec_())
