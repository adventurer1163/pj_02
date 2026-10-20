# -*- coding: utf-8 -*-

"""
Python: 3.12.13
"""

import logging
import unicodedata
from types import SimpleNamespace
from typing import Self

class ViewTemplate():
    def __init__(self, logger_name: str, current_view: str) -> None:
        self.logger = logging.getLogger(f"{logger_name}.{self.__class__.__name__}")
        self.logger.debug("__init__")
        self.current_view = current_view
        self._setup_page_map()
        self.max_text_width = 100
        self.is_ready = True

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.is_ready = False
        self.logger.debug("__exit__")

    def _setup_page_map(self) -> None:
        self.page_map = {
            "home": self._page_home
        }

    def render(self, current_page: str, page_contents: SimpleNamespace) -> None:
        if current_page in self.page_map:
            self.page_map[current_page](page_contents)
        else:
            self.logger.error(f"Unexpected page: {current_page}")
            self.is_ready = False

    def _page_home(self, page_contents: SimpleNamespace) ->None:
        try:
            sections = []
            sections.append([self.current_view])
            sections.append([page_contents.hello_world_item])
            lines = []
            for item in page_contents.function_menu:
                if item.is_active:
                    lines.append(f"{item.command}: {item.text}")
            if lines:
                sections.append(lines)
            if page_contents.system_message:
                sections.append([f"{page_contents.system_message}"])
            sections.append([f"{page_contents.input_buffer[0]} {self._truncate_and_pad_edit_line(page_contents.input_buffer[1], self.max_text_width)}"])
            sections = self._format_sections(sections)
            print("\033[K\n".join(sections) + f"\033[J", end="", flush=True)
        except Exception:
            self.logger.exception("Render failed")
            self.is_ready = False

    def _format_sections(self, sections: list[list[str]]) -> list[str]:
        tmp = "=" * (self.max_text_width + 4)
        formatted_sections = [f"\033[H{tmp}"]
        for i in range(0, len(sections) - 1):
            for line in sections[i]:
                formatted_sections.append(f"| {self._truncate_and_pad(line, self.max_text_width)} |")
            formatted_sections.append(tmp)
        formatted_sections.extend(sections[-1])
        return formatted_sections

    def _truncate_and_pad(self, text: str, target_width: int, reverse: bool=False) -> str:
        if text:
            current_width = 0
            safe_cut_index = 0
            safe_cut_width = 0
            limit_width = target_width - 3
            if reverse:
                text = text[::-1]
                for i, char in enumerate(text):
                    char_width = 2 if unicodedata.east_asian_width(char) in ("F", "W") else 1
                    if current_width + char_width <= limit_width:
                        safe_cut_index = i + 1
                        safe_cut_width = current_width + current_width
                    if current_width + char_width > target_width:
                        truncated_text = text[:safe_cut_index]
                        pad = target_width - (safe_cut_width + 3)
                        return f"{' ' * pad}...{truncated_text[::-1]}"
                    current_width += char_width
                return f"{text[::-1]}{' ' * (target_width - current_width)}"
            else:
                for i, char in enumerate(text):
                    char_width = 2 if unicodedata.east_asian_width(char) in ("F", "W") else 1
                    if current_width + char_width <= limit_width:
                        safe_cut_index = i + 1
                        safe_cut_width = current_width + char_width
                    if current_width + char_width > target_width:
                        truncated_text = text[:safe_cut_index]
                        pad = target_width - (safe_cut_width + 3)
                        return f"{truncated_text}...{' ' * pad}"
                    current_width += char_width
                return f"{text}{' ' * (target_width - current_width)}"
        else:
            return " " * target_width

    def _truncate_and_pad_edit_line(self, text: str, target_width: int) -> str:
        if text:
            current_width = 0
            safe_cut_index = 0
            safe_cut_width = 0
            limit_width = target_width - 3
            text = text[::-1]
            for i, char in enumerate(text):
                char_width = 2 if unicodedata.east_asian_width(char) in ("F", "W") else 1
                if current_width + char_width <= limit_width:
                    safe_cut_index = i + 1
                    safe_cut_width = current_width + char_width
                if current_width + char_width > target_width:
                    truncated_text = text[:safe_cut_index]
                    pad = target_width - (safe_cut_width + 3)
                    return f"{' ' * pad}...{truncated_text[::-1]}"
            return f"{text[::-1]}"
        else:
            return text

if __name__ == "__main__":
    pass
