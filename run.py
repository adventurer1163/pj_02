# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import os
import sys
import traceback
from pathlib import Path

if __name__ == "__main__":
    #   --------------------------------------------------
    #   檢測執行環境
    if getattr(sys, "frozen", False):
        base_dir = Path(sys._MEIPASS)
        work_dir = Path(sys.executable).parent
        base_pid = os.getpid()
    else:
        base_dir = Path(__file__).resolve().parent
        work_dir = base_dir
        base_pid = None
    #   --------------------------------------------------
    if work_dir.exists():
        dir = str(work_dir)
        if dir not in sys.path:
            sys.path.insert(0, dir)
        try:
            from src.MyApp import MyApp
            with MyApp(work_dir, base_pid) as app:
                app.engine()
                #app.engine2()
        except Exception:
            traceback.print_exc()
            input("MyApp run failed, press [Enter] to exit.")
    else:
        input("work_dir does not exist, press [Enter] to exit.")
    #   --------------------------------------------------
