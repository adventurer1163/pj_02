# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

from enum import Enum

class Catalogs():
    class ControllerCatalog(Enum):
        TestController = "TestController"

    class ModelCatalog(Enum):
        TestConfigModel = "TestConfigModel"

    class ViewModelCatalog(Enum):
        TestViewModel = ("TestViewModel", "TestView")
        Quit = ("Quit", "")

if __name__ == "__main__":
    pass
