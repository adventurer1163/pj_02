# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import ctypes
import logging
import queue
from datetime import datetime
from logging.handlers import QueueListener, QueueHandler
from pathlib import Path
from typing import Self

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
            log_file = log_dir / f"log.log"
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

if __name__ == "__main__":
    pass
