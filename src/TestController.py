# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import queue
from pathlib import Path
from pynput import keyboard
from types import SimpleNamespace

from src.Catalogs import Catalogs
from src.ControllerTemplate import ControllerTemplate
from src.models.TestConfigModel import TestConfigModel
from src.viewmodels.TestViewModel import TestViewModel

class TestController(ControllerTemplate):
    def __init__(self, work_dir: Path, base_pid: int, logger_name: str) -> None:
        super().__init__(work_dir, base_pid, logger_name)
        self._setup_controller(Catalogs.ModelCatalog.TestConfigModel.value, Catalogs.ViewModelCatalog.TestViewModel.value)
        if not self.is_ready:
            self.logger.error("Initialize failed")

    def _setup_controller(self, initial_model: str, initial_view_model: tuple[str, str]) -> None:
        """初始化 Controller"""
        self.current_model = initial_model
        if self._activate_model(self.current_model) and self._check_model_is_ready(self.current_model):
            self.current_view_model = initial_view_model
            self.previous_view_model = self.current_view_model
            if self._activate_view_model(self.current_view_model):
                current_view_model = self.current_view_model[0]
                self._check_di_models_is_ready(current_view_model)
                if self._check_view_model_is_ready(current_view_model):
                    self.should_render = True
                    self.active_view_models[current_view_model].enable()
                    self.edit_mode = False
                    self.active_keys = set()
                    self.input_buffer = ""
                    self.current_command = ""
                    self.system_message = ""
                    self.keyboard_listener.start()
                    if hasattr(self, "keyboard_listener") and self.keyboard_listener.is_alive():
                        self.is_ready = True

    def _setup_model_map(self) -> None:
        self.model_map = {
            Catalogs.ModelCatalog.TestConfigModel.value: TestConfigModel
        }

    def _setup_view_model_map(self) -> None:
        self.view_model_map = {
            Catalogs.ViewModelCatalog.TestViewModel.value[0]: TestViewModel
        }

    def get_tps(self) -> None:
        self.current_model = Catalogs.ModelCatalog.TestConfigModel.value
        if self._check_model_is_ready(self.current_model):
            return self.active_models[self.current_model].get_tps()
        else:
            self.logger.error(f"{self.current_model} is not ready")
            self.is_ready = False
            return None

    def get_fps(self) -> None:
        self.current_model = Catalogs.ModelCatalog.TestConfigModel.value
        if self._check_model_is_ready(self.current_model):
            return self.active_models[self.current_model].get_fps()
        else:
            self.logger.error(f"{self.current_model} is not ready")
            self.is_ready = False
            return None

    def tick(self) -> None:
        while not self.input_queue.empty():
            try:
                input_type, key = self.input_queue.get_nowait()
                if self.edit_mode:
                    if input_type == "P" and key not in self.active_keys:
                        self.active_keys.add(key)
                        if hasattr(key, "char") and key.char:
                            self.input_queue += key.char
                        elif key == keyboard.Key.space:
                            self.input_buffer += " "
                        elif key == keyboard.Key.backspace:
                            self.input_buffer = self.input_buffer[:-1]
                            self.active_keys.discard(key)
                        elif key in [keyboard.Key.enter, keyboard.Key.esc]:
                            self.current_command = self.input_buffer if key == keyboard.Key.enter else "cmd_esc"
                            self.input_buffer = ""
                            while not self.input_queue.empty():
                                try:
                                    self.input_queue.get_nowait()
                                    self.input_queue.task_done()
                                except queue.Empty:
                                    break
                            self.input_queue.put(("R", key))
                            self._action_tick()
                        self.should_render = True
                    else:
                        if key != keyboard.Key.backspace:
                            self.active_keys.discard(key)
                else:
                    if input_type == "P" and key not in self.active_keys:
                        self.active_keys.add(key)
                        if hasattr(key, "char") and key.char:
                            self.current_command = key.char
                        elif key == keyboard.Key.up:
                            self.current_command = "cmd_up"
                        elif key == keyboard.Key.down:
                            self.current_command = "cmd_down"
                        elif key == keyboard.Key.left:
                            self.current_command = "cmd_left"
                        elif key == keyboard.Key.right:
                            self.current_command = "cmd_right"
                        elif key == keyboard.Key.enter:
                            self.current_command = "cmd_enter"
                        if self.current_command:
                            self._action_tick()
                            if self.current_view_model[0] != Catalogs.ViewModelCatalog.Quit.value[0]:
                                self.should_render = True
                    else:
                        self.active_keys.discard(key)
            except queue.Empty:
                break

    def _action_tick(self) -> None:
        current_view_model = self.current_view_model[0]
        if self._check_view_model_is_ready(current_view_model):
            request = SimpleNamespace(
                edit_mode = self.edit_mode,
                current_command = self.current_command
            )
            response = self.active_view_models[current_view_model].tick(request)
            if self._check_view_model_is_ready(current_view_model):
                self.edit_mode = response.edit_mode
                if self.edit_mode:
                    self.input_buffer = response.input_buffer
                if response.next_view_model != self.current_view_model:
                    next_view_model = response.next_view_model[0]
                    if next_view_model == Catalogs.ViewModelCatalog.Quit.value[0]:
                        self.active_view_models[current_view_model].disable()
                        self.previous_view_model, self.current_view_model = self.current_view_model, response.next_view_model
                        self.is_ready = False
                        self.logger.info("Quit")
                    elif next_view_model in self.view_model_map:
                        if self._activate_view_model(response.next_view_model):
                            self._check_di_models_is_ready(next_view_model)
                            if self._check_view_model_is_ready(next_view_model):
                                self.active_view_models[current_view_model].disable()
                                self.previous_view_model, self.current_view_model = self.current_view_model, response.next_view_model
                                self.active_view_models[self.current_view_model[0]].enable()
                                self.logger.info(f"Switch {self.previous_view_model[0]} to {self.current_view_model[0]}")
                            else:
                                self.logger.warning(f"{next_view_model} is not ready")
                                self.system_message = "Switch view failed"
                        else:
                            self.system_message = "Switch view failed"
                    else:
                        self.logger.error(f"Unexpected next_view_model: {response.next_view_model}")
                        self.is_ready = False
                self.current_command = ""
            else:
                self.is_ready = False
        else:
            self.logger.error(f"{current_view_model} is not ready")
            self.is_ready = False

    def frame(self) -> None:
        current_view_model = self.current_view_model[0]
        if self._check_view_model_is_ready(current_view_model):
            request = SimpleNamespace(
                should_render = self.should_render,
                edit_mode = self.edit_mode,
                input_buffer = self.input_buffer,
                system_message = self.system_message
            )
            self.active_view_models[current_view_model].frame(request)
            if not self._check_view_model_is_ready(current_view_model):
                self.is_ready = False
            self.system_message = ""
            self.should_render = False
        else:
            self.logger.error(f"{current_view_model} is not ready")
            self.is_ready = False

if __name__ == "__main__":
    pass
