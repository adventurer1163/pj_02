# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import json
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError
from typing import Literal, Self

class DefaultConfig(BaseModel):
    version: int = 0
    tps: Literal[20] = Field(default=20, frozen=True)
    fps: Literal[60] = Field(default=60, frozen=True)

class TestConfigModel():
    def __init__(self, work_dir: Path, logger_name: str) -> None:
        self.work_dir = work_dir
        self.logger = logging.getLogger(f"{logger_name}.{self.__class__.__name__}")
        self.logger.debug("__init__")
        self.is_ready = False
        self.config_file = self.work_dir / "config.json"
        self.config = DefaultConfig()
        self._load_config()
        if not self.is_ready:
            self.logger.error("Initialize failed")

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.is_ready = False
        self.logger.debug("__exit__")

    def _load_config(self) -> None:
        """載入 config.json"""
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                config = json.load(f)
            try:
                validated_config = self._validate_config(config)
                if validated_config:
                    self.config = validated_config
            except ValidationError as e:
                self.logger.warning("Config validate failed")
                self.logger.info("Reset config to defaults")
            self._save_config()
        except FileNotFoundError as e:
            self.logger.warning(f"Config does not found: {e}")
            self.logger.info("Build config with defaults")
            self._save_config()
        except json.JSONDecodeError:
            self.logger.exception("Decode config failed")
        except Exception:
            self.logger.exception("Load config failed")

    def _save_config(self) -> None:
        """儲存 config.json"""
        try:
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config.model_dump(), f, indent=4, ensure_ascii=False)
            self.is_ready = True
        except Exception:
            self.logger.exception("Save config failed")
            self.is_ready = False

    def _validate_config(self, config: dict) -> DefaultConfig|None:
        """驗證 config"""
        if "version" not in config:
            self.logger.warning("Config validate failed")
            self.logger.info("Reset config to defaults")
            return None
        else:
            return DefaultConfig.model_validate(config)

    def get_tps(self) -> None:
        return self.config.tps

    def get_fps(self) -> None:
        return self.config.fps

if __name__ == "__main__":
    pass
