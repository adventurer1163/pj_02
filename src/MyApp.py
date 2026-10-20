# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import ctypes
import logging
import queue
import time
from datetime import datetime
from logging.handlers import QueueListener, QueueHandler
from pathlib import Path
from typing import Self

from src.Catalogs import Catalogs

class MyApp():
    def __init__(self, work_dir: Path, base_pid: int) -> None:
        self.work_dir = work_dir
        self.base_pid = base_pid
        self._setup_logger()
        self._enable_ansi_escape_sequences()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.logger.debug("__exit__")
        if hasattr(self, "queue_listener"):
            self.queue_listener.stop()

    def _setup_logger(self) -> None:
        """初始化 logger"""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        log_dir = self.work_dir / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        if self.base_pid:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            log_file = log_dir / f"log_{timestamp}.log"
            file_handler = logging.FileHandler(log_file, "a", encoding="utf-8", delay=True)
        else:
            log_file = log_dir / "log.log"
            file_handler = logging.FileHandler(log_file, "w", encoding="utf-8", delay=True)
        formatter = logging.Formatter(
            "[%(asctime)s][%(levelname)s][%(name)s] %(message)s (%(filename)s:%(funcName)s:%(lineno)d)",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)
        log_queue = queue.Queue()
        self.queue_listener = QueueListener(log_queue, file_handler)
        self.queue_listener.start()
        queue_handler = QueueHandler(log_queue)
        queue_handler.setLevel(logging.DEBUG)
        self.logger.addHandler(queue_handler)
        self.logger.debug("__init__")

    def _enable_ansi_escape_sequences(self) -> None:
        """啟用 ANSI Escape Sequences"""
        kernel32 = ctypes.windll.kernel32
        hOut = kernel32.GetStdHandle(-11)
        if hOut:
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(hOut, ctypes.byref(mode))
            mode.value |= 0x0004
            kernel32.SetConsoleMode(hOut, mode)

    def engine(self) -> None:
        """Fixed Timestep Loop"""
        current_controller = Catalogs.ControllerCatalog.TestController.value
        while current_controller:
            if current_controller == Catalogs.ControllerCatalog.TestController.value:
                try:
                    from src.TestController import TestController
                    with TestController(self.work_dir, self.base_pid, self.logger.name) as controller:
                        if controller.is_ready:
                            tps = controller.get_tps()
                            fps = controller.get_fps()
                        if controller.is_ready:
                            tick_interval = int(1e9) // tps
                            frame_interval = int(1e9) // fps
                            last_tick_at = time.time_ns()
                            last_frame_at = last_tick_at
                            accumulator = 0
                            while controller.is_ready:
                                current_time = time.time_ns()
                                dt = current_time - last_tick_at
                                last_tick_at = current_time
                                accumulator += dt
                                while controller.is_ready and accumulator >= tick_interval:
                                    controller.tick()
                                    accumulator -= tick_interval
                                if controller.should_render and (current_time - last_frame_at) >= frame_interval:
                                    controller.frame()
                                    last_frame_at = current_time
                                next_event_at = tick_interval - accumulator
                                next_event_at = min(next_event_at, frame_interval - (current_time - last_frame_at)) if controller.should_render else next_event_at
                                if controller.is_ready and next_event_at > int(2e6):
                                    sleep_time = max(0, (next_event_at - int(1e6)) / 1e9)
                                    time.sleep(sleep_time)
                except ImportError:
                    self.logger.exception(f"Import {current_controller} failed")
                except Exception:
                    self.logger.exception(f"Unexpected error in {current_controller}")
                finally:
                    current_controller = ""
            else:
                current_controller = ""

if __name__ == "__main__":
    pass
