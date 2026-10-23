# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import logging
from pathlib import Path
from types import SimpleNamespace
from typing import Self

from src.Catalogs import Catalogs
from src.ViewTemplate import ViewTemplate

class ViewModelTemplate():
    view = ViewTemplate

    def __init__(self, work_dir: Path, logger_name: str, current_view_model: tuple[str, str], di_models: dict|None=None) -> None:
        self.work_dir = work_dir
        self.logger_name = logger_name
        self.logger = logging.getLogger(f"{self.logger_name}.{self.__class__.__name__}")
        self.logger.debug("__init__")
        self.current_view_model = current_view_model
        self.di_models = di_models
        self.is_ready = False
        self._setup_page_map()
        try:
            self.current_view = self.view(self.logger_name, self.current_view_model[1])
            self._setup_view_model()
            self.is_ready = self.current_view.is_ready
        except Exception:
            self.logger.exception("Initialize failed")

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            self.current_view.__exit__(exc_type, exc, tb)
        except Exception as e:
            self.logger.warning(f"Exit {self.current_view_model[1]} failed: {e}")
        self.is_ready = False
        self.logger.debug("__exit__")

    def _setup_page_map(self) -> None:
        self.page_map = {
            "home": (self._action_tick_home, self._action_frame_home)
        }

    def _setup_view_model(self) -> None:
        self._new_function_menu()
        self.hello_world_item = "Hello World!"

    def enable(self) -> None:
        self.current_page = "home"
        self.edit_mode = False
        self.system_message = ""
        self.logger.debug("Enabled")

    def disable(self) -> None:
        self.logger.debug("Disabled")

    def tick(self, request: SimpleNamespace) -> SimpleNamespace|None:
        if self.current_page in self.page_map:
            return self.page_map[self.current_page][0](request)
        else:
            self.logger.error(f"Unexpected page: {self.current_page}")
            self.is_ready = False
            return None

    def frame(self, request: SimpleNamespace) -> None:
        if self.current_page in self.page_map:
            self.page_map[self.current_page][1](request)
        else:
            self.logger.error(f"Unexpected page: {self.current_page}")
            self.is_ready = False

    def _action_tick_home(self, request: SimpleNamespace) -> SimpleNamespace|None:
        if self.is_ready:
            self.edit_mode = request.edit_mode
            current_command = request.current_command
            next_view_model = self.current_view_model
            if self.edit_mode:
                if self.hello_world_item != current_command and current_command != "cmd_esc":
                    self.hello_world_item = current_command
                    self.system_message = f"Edit text to \"{current_command}\""
                else:
                    self.system_message = ""
                self.edit_mode = False
            else:
                current_command = current_command.lower()
                if current_command in self.function_menu:
                    target = self.function_menu[current_command]
                    if target.is_active:
                        next_view_model = target.target
                        self.system_message = ""
                else:
                    if current_command == "cmd_enter":
                        self.system_message = "Switch to edit mode"
                        self.edit_mode = True
                    elif current_command in [f"cmd_{key}" for key in ["up", "down", "left", "right"]]:
                        self.system_message = "Coming soon"
                    else:
                        message = f"Unexpected command: {request.current_command}"
                        self.logger.debug(message)
                        self.system_message = message
            return SimpleNamespace(
                next_view_model = next_view_model,
                edit_mode = self.edit_mode,
                input_buffer = self.hello_world_item
            )
        else:
            return None

    def _action_frame_home(self, request: SimpleNamespace) -> None:
        if self.is_ready:
            if request.should_render:
                page_contents = SimpleNamespace(
                    input_buffer = (">>>", request.input_buffer) if self.edit_mode else ("", ""),
                    system_message = request.system_message if request.system_message else self.system_message,
                    hello_world_item = self.hello_world_item,
                    function_menu = list(self.function_menu.values()) if not self.edit_mode else list(self.function_menu_edit.values())
                )
                if self.current_view.is_ready:
                    self.current_view.render(self.current_page, page_contents)
                else:
                    self.logger.error(f"{self.current_view_model[0]} not ready")
                self.is_ready = self.current_view.is_ready

    def _new_function_menu(self) -> None:
        #   --------------------------------------------------
        items = [
            self._new_function_menu_item("Enter", "編輯"),
            self._new_function_menu_item("1", "結束程式", Catalogs.ViewModelCatalog.Quit.value)
        ]
        self.function_menu = {item.command.lower(): item for item in items}
        #   --------------------------------------------------
        items = [
            self._new_function_menu_item("Enter", "確認編輯"),
            self._new_function_menu_item("Esc", "取消編輯")
        ]
        self.function_menu_edit = {item.command.lower(): item for item in items}
        #   --------------------------------------------------

    def _new_function_menu_item(self, command: str="", text: str="", target: tuple[str, str]=Catalogs.ViewModelCatalog.TestViewModel.value) -> SimpleNamespace:
        return SimpleNamespace(
            command = command,
            text = text,
            target = target
        )

if __name__ == "__main__":
    pass
