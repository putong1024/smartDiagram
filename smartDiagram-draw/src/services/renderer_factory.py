from src.renderers.class_renderer import ClassRenderer
from src.renderers.er_renderer import ErRenderer
from src.renderers.flow_renderer import FlowRenderer


def get_renderer(chart_type: str):
    if chart_type == "er":
        return ErRenderer()
    if chart_type == "flow":
        return FlowRenderer()
    if chart_type == "class":
        return ClassRenderer()
    raise ValueError(f"Unsupported chart type: {chart_type}")
