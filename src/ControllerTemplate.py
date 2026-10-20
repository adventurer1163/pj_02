# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import ctypes
import logging
import queue
from pathlib import Path
from pynput import keyboard
from typing import Self

class ControllerTemplate():
    def __init__(self, work_dir: Path, base_pid: int, logger_name: str) -> None:
        self.work_dir = work_dir
        self.base_pid = base_pid
        self.logger_name = logger_name
        self.logger = logging.getLogger(f"{self.logger_name}.{self.__class__.__name__}")
        self.logger.debug("__init__")
        self.is_ready = False
        self._setup_model_map()
        self._setup_view_model_map()
        self._setup_di_models()
        self._setup_keyboard_listener()
        self.active_models = {}
        self.active_view_models = {}

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if hasattr(self, "keyboard_listener") and self.keyboard_listener.is_alive():
            self.keyboard_listener.stop()
            self.keyboard_listener.join(timeout=1)
        for model in self.active_models.keys():
            try:
                self.active_models[model].__exit__(exc_type, exc, tb)
            except Exception as e:
                self.logger.warning(f"Close {model} failed: {e}")
        for view_model in self.active_view_models.keys():
            try:
                self.active_view_models[view_model].__exit__(exc_type, exc, tb)
            except Exception as e:
                self.logger.warning(f"Close {view_model} failed: {e}")
        kernel32 = ctypes.windll.kernel32
        hStdin = kernel32.GetStdHandle(-10)
        kernel32.FlushConsoleInputBuffer(hStdin)
        self.is_ready = False
        self.logger.debug("__exit__")

    def _setup_model_map(self) -> None:
        self.model_map = {}

    def _setup_view_model_map(self) -> None:
        self.view_model_map = {}

    def _setup_di_models(self) -> None:
        self.di_models = {}

    def _setup_keyboard_listener(self) -> None:
        """初始化 keyboard_listener"""
        self.user32 = ctypes.windll.user32
        self.input_queue = queue.Queue()
        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self.keyboard_listener.daemon = True

    def _on_press(self, key) -> None:
        """偵測按下按鍵"""
        current_pid = self._get_active_window_pid()
        if current_pid == self.base_pid or (not self.base_pid and current_pid):
            try:
                self.input_queue.put(("P", key))
            except Exception:
                self.logger.debug("Unexpected error")

    def _on_release(self, key) -> None:
        """偵測放開按鍵"""
        current_pid = self._get_active_window_pid()
        if current_pid == self.base_pid or (not self.base_pid and current_pid):
            try:
                self.input_queue.put(("R", key))
            except Exception:
                self.logger.debug("Unexpected error")

    def _get_active_window_pid(self) -> int|None:
        """偵測視窗PID"""
        try:
            hwnd = self.user32.GetForegroundWindow()
            if hwnd:
                pid = ctypes.c_ulong()
                self.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                return pid.value
        except Exception:
            return None

    def _activate_model(self, target: str):
        """啟動 Model"""
        if target in self.model_map and target not in self.active_models:
            try:
                self.active_models[target] = self.model_map[target](self.work_dir, self.logger_name)
            except Exception:
                self.logger.exception(f"Activate {target} failed")
        model = self.active_models.get(target, None)
        if model:
            for view_model in self.di_models.keys():
                if target in self.di_models[view_model]:
                    self.di_models[view_model][target] = model
        return model

    def _activate_view_model(self, target: tuple[str, str]):
        """啟動 ViewModel"""
        view_model = target[0]
        if view_model in self.view_model_map and view_model not in self.active_view_models:
            if view_model in self.di_models:
                for model in self.di_models[view_model].keys():
                    if not self.di_models[view_model][model] and not self._activate_model(model):
                        return None
                try:
                    self.active_view_models[view_model] = self.view_model_map[view_model](self.work_dir, self.logger_name, target, self.di_models[view_model])
                except Exception:
                    self.logger.exception(f"Activate {view_model} failed")
            else:
                try:
                    self.active_view_models[view_model] = self.view_model_map[view_model](self.work_dir, self.logger_name, target)
                except Exception:
                    self.logger.exception(f"Activate {view_model} failed")
        return self.active_view_models.get(view_model, None)

    def _check_model_is_ready(self, target: str) -> bool:
        if target in self.active_models and self.active_models[target].is_ready:
            return True
        else:
            return False

    def _check_view_model_is_ready(self, target: str) -> bool:
        if target in self.active_view_models and self.active_view_models[target].is_ready:
            return True
        else:
            return False

    def _check_di_models_is_ready(self, target: str) -> None:
        if target in self.di_models:
            for model in self.di_models[target].keys():
                if not self._check_model_is_ready(model):
                    self.active_view_models[target].is_ready = False
                    break

if __name__ == "__main__":
    pass
