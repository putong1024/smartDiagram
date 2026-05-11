"""
渲染器基类
所有图表渲染器继承此类，实现统一的渲染接口
"""

import os
from abc import ABC, abstractmethod


class BaseRenderer(ABC):
    """渲染器基类"""

    def __init__(self):
        self.fig_width = 10
        self.fig_height = 8
        self.dpi = 100

    @abstractmethod
    def render_to_svg(self, ir_data: dict, output_path: str):
        """渲染为 SVG"""
        pass

    @abstractmethod
    def render_to_png(self, ir_data: dict, output_path: str, dpi: int = 300):
        """渲染为 PNG"""
        pass

    @abstractmethod
    def render_to_vsdx(self, ir_data: dict, output_path: str):
        """渲染为 VSDX (Visio 格式)"""
        pass

    def _ensure_output_dir(self, output_path: str):
        """确保输出目录存在"""
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
