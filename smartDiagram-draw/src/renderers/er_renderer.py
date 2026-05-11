"""
ER diagram renderer — produces real SVG from IR JSON input.

Layout algorithm:
  1. Entities are arranged left-to-right, then top-to-bottom (grid)
  2. Each entity renders as a rounded rectangle with table-name header
     and a field list below, separated by a divider line
  3. Relations are drawn as polyline paths between entity edges with
     cardinality labels (1:1, 1:N, N:M)
"""

import math
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

from src.renderers.base_renderer import BaseRenderer

_ENTITY_WIDTH = 280
_ENTITY_MIN_HEIGHT = 80
_FIELD_HEIGHT = 28
_HEADER_HEIGHT = 48
_GAP_X = 60
_GAP_Y = 80
_PADDING = 60


class ErRenderer(BaseRenderer):

    def render_to_svg(self, ir_data: dict, output_path: str) -> None:
        self._ensure_output_dir(output_path)
        entities = ir_data.get("entities", [])
        relations = ir_data.get("relations", [])
        theme = ir_data.get("theme", "bw")
        use_color = theme != "bw"

        if not entities:
            self._write_empty_svg(output_path, "No entities found in IR data")
            return

        positions, total_size = self._layout(entities)
        svg_width, svg_height = total_size

        root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(svg_width), "height": str(svg_height),
            "viewBox": f"0 0 {svg_width} {svg_height}",
        })
        root.append(ET.Comment(f" ER diagram — {len(entities)} entities, {len(relations)} relations "))

        # --- styles ---
        style = ET.SubElement(root, "style")
        header_cls = "fill:#dbeafe;stroke:#3b82f6" if use_color else "fill:#e5e7eb;stroke:#6b7280"
        body_cls = "fill:#ffffff;stroke:#3b82f6" if use_color else "fill:#ffffff;stroke:#6b7280"
        pk_cls = "fill:#fef3c7;stroke:#d97706" if use_color else "fill:#fef3c7;stroke:#6b7280"
        style.text = f"""
.entity-box {{ {body_cls}; stroke-width:1.5; rx:8; ry:8; }}
.entity-header {{ {header_cls}; stroke-width:1.5; rx:8; ry:8; }}
.header-text {{ font-size:15px; font-weight:bold; fill:#1e293b; font-family:system-ui,sans-serif; }}
.field-text {{ font-size:13px; fill:#334155; font-family:monospace; }}
.pk-text {{ font-size:13px; fill:#92400e; font-family:monospace; }}
.relation-line {{ stroke:#64748b; stroke-width:1.5; fill:none; }}
.relation-label {{ font-size:12px; fill:#475569; font-family:system-ui,sans-serif; }}
.bg {{ fill:#f8fafc; }}
"""

        # background
        ET.SubElement(root, "rect", {
            "class": "bg", "x": "0", "y": "0",
            "width": str(svg_width), "height": str(svg_height),
        })

        # draw relations first (below entities)
        self._draw_relations(root, relations, entities, positions)

        # draw entities
        for idx, entity in enumerate(entities):
            pos = positions.get(entity.get("name", f"__e{idx}"), (60, 60))
            self._draw_entity(root, entity, pos[0], pos[1], use_color)

        tree = ET.ElementTree(root)
        tree.write(output_path, encoding="utf-8", xml_declaration=True)

    def render_to_png(self, ir_data: dict, output_path: str, dpi: int = 300) -> None:
        self._ensure_output_dir(output_path)
        svg_path = output_path.replace(".png", "_tmp.svg")
        self.render_to_svg(ir_data, svg_path)
        try:
            import cairosvg
            cairosvg.svg2png(url=svg_path, write_to=output_path, dpi=dpi)
        except ImportError:
            self._write_empty_svg(output_path, "PNG export requires cairosvg")
        finally:
            import os
            if os.path.exists(svg_path):
                os.remove(svg_path)

    def render_to_vsdx(self, ir_data: dict, output_path: str) -> None:
        self._ensure_output_dir(output_path)
        # VSDX: write a placeholder — real implementation needs Open XML packaging
        svg_path = output_path.replace(".vsdx", "_fallback.svg")
        self.render_to_svg(ir_data, svg_path)
        import os
        os.rename(svg_path, output_path)

    # ------------------------------------------------------------------
    # internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _layout(entities: list) -> tuple:
        n = len(entities)
        cols = max(1, min(3, int(math.sqrt(n)) + 1))
        rows = math.ceil(n / cols)

        positions = {}
        max_row_h = 0
        for i, entity in enumerate(entities):
            col = i % cols
            row = i // cols
            field_count = len(entity.get("fields", []))
            entity_h = _HEADER_HEIGHT + field_count * _FIELD_HEIGHT + 20
            if entity_h < _ENTITY_MIN_HEIGHT:
                entity_h = _ENTITY_MIN_HEIGHT
            x = _PADDING + col * (_ENTITY_WIDTH + _GAP_X)
            y = _PADDING + row * (entity_h + _GAP_Y)
            positions[entity.get("name", f"__e{i}")] = (x, y, entity_h)
            if entity_h > max_row_h:
                max_row_h = entity_h

        svg_w = _PADDING * 2 + cols * (_ENTITY_WIDTH + _GAP_X) - _GAP_X
        svg_h = _PADDING * 2 + rows * (max_row_h + _GAP_Y) - _GAP_Y
        return positions, (max(600, svg_w), max(400, svg_h))

    def _draw_entity(self, root, entity: dict, x: int, y: int, use_color: bool):
        fields = entity.get("fields", [])
        field_count = len(fields)
        body_h = field_count * _FIELD_HEIGHT + 12
        total_h = _HEADER_HEIGHT + body_h

        # body background
        ET.SubElement(root, "rect", {
            "x": str(x), "y": str(y + _HEADER_HEIGHT),
            "width": str(_ENTITY_WIDTH), "height": str(body_h),
            "class": "entity-box",
        })

        # header background
        ET.SubElement(root, "rect", {
            "x": str(x), "y": str(y),
            "width": str(_ENTITY_WIDTH), "height": str(_HEADER_HEIGHT),
            "class": "entity-header",
        })
        # bottom edge of header (cover the rounded corners of the body)
        ET.SubElement(root, "rect", {
            "x": str(x), "y": str(y + _HEADER_HEIGHT - 1),
            "width": str(_ENTITY_WIDTH), "height": "2",
            "class": "entity-header",
        })

        # entity name
        name = entity.get("comment") or entity.get("name", "")
        ET.SubElement(root, "text", {
            "x": str(x + 14), "y": str(y + 30),
            "class": "header-text",
        }).text = xml_escape(name)

        # fields
        for fi, field in enumerate(fields):
            fy = y + _HEADER_HEIGHT + 8 + fi * _FIELD_HEIGHT
            field_name = field.get("name", "?")
            field_type = field.get("type", "")
            pk = field.get("is_pk", False)
            nullable = field.get("is_nullable", True)
            txt_cls = "pk-text" if pk else "field-text"

            pk_tag = "PK " if pk else ("  " if nullable else "NN ")
            line = f"{pk_tag}{field_name}  {field_type}"

            ET.SubElement(root, "text", {
                "x": str(x + 14), "y": str(fy + 16),
                "class": txt_cls,
            }).text = xml_escape(line)

    def _draw_relations(self, root, relations: list, entities: list, positions: dict):
        for rel in relations:
            from_e = rel.get("from", "")
            to_e = rel.get("to", "")
            rel_type = rel.get("type", "1:N")

            from_pos = positions.get(from_e)
            to_pos = positions.get(to_e)
            if not from_pos or not to_pos:
                continue

            x1 = from_pos[0] + _ENTITY_WIDTH
            y1 = from_pos[1] + from_pos[2] // 2
            x2 = to_pos[0]
            y2 = to_pos[1] + to_pos[2] // 2

            mid_x = (x1 + x2) // 2

            # polyline path
            path = ET.SubElement(root, "path", {
                "class": "relation-line",
                "d": f"M{x1},{y1} L{mid_x},{y1} L{mid_x},{y2} L{x2},{y2}",
            })

            # cardinality label at midpoint
            ET.SubElement(root, "text", {
                "x": str(mid_x + 6), "y": str((y1 + y2) // 2),
                "class": "relation-label",
            }).text = xml_escape(rel_type)

            # arrow head at target
            self._draw_arrowhead(root, x2, y2, "right")

    @staticmethod
    def _draw_arrowhead(root, x: int, y: int, direction: str):
        if direction == "right":
            points = f"{x},{y} {x-8},{y-5} {x-8},{y+5}"
        elif direction == "left":
            points = f"{x},{y} {x+8},{y-5} {x+8},{y+5}"
        elif direction == "up":
            points = f"{x},{y} {x-5},{y+8} {x+5},{y+8}"
        else:
            points = f"{x},{y} {x-5},{y-8} {x+5},{y-8}"
        ET.SubElement(root, "polygon", {
            "points": points,
            "fill": "#64748b",
        })

    @staticmethod
    def _write_empty_svg(path: str, message: str):
        import os
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200">\n'
            f'  <rect width="600" height="200" fill="#f8fafc" rx="12"/>\n'
            f'  <text x="300" y="110" text-anchor="middle" '
            f'font-family="sans-serif" font-size="18" fill="#64748b">'
            f'{xml_escape(message)}</text>\n'
            f'</svg>'
        )
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
