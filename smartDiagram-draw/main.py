import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from src.services.renderer_factory import get_renderer


def load_ir(input_path: str) -> dict[str, Any]:
    with Path(input_path).open("r", encoding="utf-8") as file:
        return json.load(file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="smartDiagram rendering engine")
    parser.add_argument("--input", required=True, help="Input IR JSON file path")
    parser.add_argument("--output", required=True, help="Output file path")
    parser.add_argument("--format", default="svg", choices=["svg", "png", "vsdx"], help="Output format")
    parser.add_argument("--dpi", type=int, default=300, help="PNG output DPI")
    parser.add_argument("--theme", default="bw", choices=["bw", "color"], help="Render theme")
    return parser.parse_args()


def _build_structured_ir(ir_data: dict[str, Any]) -> dict[str, Any]:
    """
    If IR data contains raw text input (no structured fields yet),
    run the appropriate parser to convert it into structured IR.
    """
    chart_type = ir_data.get("type", "")
    raw_input = ir_data.get("input", "")

    if not raw_input:
        return ir_data

    # Check if structured data already exists
    if chart_type == "er" and ir_data.get("entities"):
        return ir_data
    if chart_type == "flow" and ir_data.get("nodes"):
        return ir_data
    if chart_type == "class" and ir_data.get("classes"):
        return ir_data

    # Run parser
    if chart_type == "er":
        from src.parsers.sql_parser import SqlParser
        parser = SqlParser()
        entities = parser.parse(raw_input)
        if entities:
            ir_data["entities"] = [
                {
                    "name": e.name,
                    "comment": e.comment,
                    "fields": [
                        {
                            "name": f.name,
                            "type": f.type,
                            "is_pk": f.is_pk,
                            "is_nullable": f.is_nullable,
                            "default": f.default,
                            "comment": f.comment,
                        }
                        for f in e.fields
                    ],
                }
                for e in entities
            ]
            ir_data["relations"] = []

    elif chart_type == "flow":
        from src.parsers.flow_text_parser import parse as parse_flow
        nodes, edges = parse_flow(raw_input)
        if nodes:
            ir_data["nodes"] = nodes
            ir_data["edges"] = edges

    elif chart_type == "class":
        from src.parsers.java_parser import parse_java
        classes, relations = parse_java(raw_input)
        if classes:
            ir_data["classes"] = classes
            ir_data["relations"] = relations

    # Remove raw input now that we've parsed it
    ir_data.pop("input", None)
    return ir_data


def render(ir_data: dict[str, Any], output_path: str, output_format: str, dpi: int) -> None:
    # Build structured IR from raw input if needed
    ir_data = _build_structured_ir(ir_data)

    renderer = get_renderer(ir_data.get("type"))
    if output_format == "svg":
        renderer.render_to_svg(ir_data, output_path)
        return
    if output_format == "png":
        renderer.render_to_png(ir_data, output_path, dpi=dpi)
        return
    renderer.render_to_vsdx(ir_data, output_path)


def main() -> int:
    args = parse_args()
    try:
        ir_data = load_ir(args.input)
        ir_data["theme"] = args.theme
        render(ir_data, args.output, args.format, args.dpi)
        print(f"Render completed: {args.output}")
        return 0
    except Exception as error:  # noqa: BLE001
        print(f"Render failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
