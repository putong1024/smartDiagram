"""
Class diagram renderer — produces real SVG from IR JSON input.

Layout algorithm:
  1. Classes are arranged left-to-right in a single row (or wrapped if many).
  2. Each class renders as a three-compartment rectangle:
     - Top: class name (optionally with «interface» or package label)
     - Middle: attributes with visibility prefix (+/-/#)
     - Bottom: methods with visibility prefix and return type
  3. Relations are drawn as labelled lines:
     - inheritance (extends): solid line with hollow triangle
     - implementation (implements): dashed line with hollow triangle
     - association: solid line with arrow
     - dependency: dashed line with arrow
"""

import math
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

from src.renderers.base_renderer import BaseRenderer

_CLASS_W = 260
_HEADER_H = 44
_ATTR_H = 26
_GAP_X = 50
_GAP_Y = 40
_PADDING = 50

_VIS_SYMBOL = {"public": "+", "private": "-", "protected": "#", "package": "~"}

# UML line style config
_REL_STYLES = {
    "inheritance": {"dash": "", "arrow": "triangle", "label": "△"},
    "implements": {"dash": "8,4", "arrow": "triangle", "label": "△"},
    "association": {"dash": "", "arrow": "arrow", "label": "→"},
    "dependency": {"dash": "8,4", "arrow": "arrow", "label": "⇢"},
    "aggregation": {"dash": "", "arrow": "diamond", "label": "◇"},
    "composition": {"dash": "", "arrow": "filled-diamond", "label": "◆"},
}


class ClassRenderer(BaseRenderer):

    def render_to_svg(self, ir_data: dict, output_path: str) -> None:
        self._ensure_output_dir(output_path)
        classes = ir_data.get("classes", [])
        relations = ir_data.get("relations", [])
        theme = ir_data.get("theme", "bw")
        use_color = theme != "bw"

        if not classes:
            self._write_empty_svg(output_path, "No classes found in IR data")
            return

        positions, total_size = self._layout(classes)
        svg_w, svg_h = total_size

        root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(svg_w), "height": str(svg_h),
            "viewBox": f"0 0 {svg_w} {svg_h}",
        })
        root.append(ET.Comment(f" Class diagram — {len(classes)} classes, {len(relations)} relations "))

        header_cls = "fill:#dbeafe;stroke:#3b82f6" if use_color else "fill:#e5e7eb;stroke:#6b7280"
        body_cls = "fill:#ffffff;stroke:#3b82f6" if use_color else "fill:#ffffff;stroke:#6b7280"
        style = ET.SubElement(root, "style")
        style.text = f"""
.class-header {{ {header_cls}; stroke-width:1.5; }}
.class-body {{ {body_cls}; stroke-width:0; }}
.class-border {{ {body_cls}; stroke-width:1.5; fill:none; }}
.class-name {{ font-size:15px; font-weight:bold; fill:#1e293b; font-family:system-ui,sans-serif; text-anchor:middle; }}
.class-attr {{ font-size:13px; fill:#334155; font-family:monospace; }}
.class-method {{ font-size:13px; fill:#334155; font-family:monospace; }}
.rel-line {{ stroke:#64748b; stroke-width:1.5; fill:none; }}
.rel-dashed {{ stroke:#64748b; stroke-width:1.5; fill:none; stroke-dasharray:8,4; }}
.bg {{ fill:#f8fafc; }}
"""

        ET.SubElement(root, "rect", {
            "class": "bg", "x": "0", "y": "0",
            "width": str(svg_w), "height": str(svg_h),
        })

        self._draw_relations(root, relations, positions)
        for idx, cls in enumerate(classes):
            pos = positions.get(cls.get("name", f"__c{idx}"))
            if not pos:
                continue
            self._draw_class(root, cls, pos[0], pos[1], pos[2])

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
        svg_path = output_path.replace(".vsdx", "_fallback.svg")
        self.render_to_svg(ir_data, svg_path)
        import os
        os.rename(svg_path, output_path)

    # ------------------------------------------------------------------
    # layout
    # ------------------------------------------------------------------

    @staticmethod
    def _layout(classes: list):
        n = len(classes)
        positions = {}
        max_h = 0
        cols = max(1, min(4, n))
        rows = math.ceil(n / cols)
        svg_w = _PADDING * 2 + cols * (_CLASS_W + _GAP_X) - _GAP_X

        for i, cls in enumerate(classes):
            col = i % cols
            row = i // cols
            attr_count = len(cls.get("attributes", []))
            meth_count = len(cls.get("methods", []))
            body_h = 12 + attr_count * _ATTR_H + meth_count * _ATTR_H + 8
            class_h = _HEADER_H + body_h
            if class_h < 120:
                class_h = 120
            x = _PADDING + col * (_CLASS_W + _GAP_X)
            y = _PADDING + row * (class_h + _GAP_Y)
            positions[cls.get("name", f"__c{i}")] = (x, y, class_h)
            if class_h > max_h:
                max_h = class_h

        svg_h = _PADDING * 2 + rows * (max_h + _GAP_Y) - _GAP_Y
        return positions, (max(800, svg_w), max(400, svg_h))

    # ------------------------------------------------------------------
    # drawing
    # ------------------------------------------------------------------

    @staticmethod
    def _draw_class(root, cls: dict, x: int, y: int, h: int):
        name = cls.get("name", "?")
        attrs = cls.get("attributes", [])
        methods = cls.get("methods", [])
        package = cls.get("package", "")

        attr_h = len(attrs) * _ATTR_H + 8
        body_h = h - _HEADER_H

        # outer border
        ET.SubElement(root, "rect", {
            "class": "class-border",
            "x": str(x), "y": str(y),
            "width": str(_CLASS_W), "height": str(h),
            "rx": "6", "ry": "6",
        })

        # header fill
        ET.SubElement(root, "rect", {
            "class": "class-header",
            "x": str(x + 1), "y": str(y + 1),
            "width": str(_CLASS_W - 2), "height": str(_HEADER_H - 1),
            "rx": "5", "ry": "5",
        })

        # header divider
        ET.SubElement(root, "line", {
            "class": "class-border",
            "x1": str(x), "y1": str(y + _HEADER_H),
            "x2": str(x + _CLASS_W), "y2": str(y + _HEADER_H),
        })

        # class name
        display_name = f"«interface»\n{name}" if package.lower().find("interface") >= 0 else name
        ET.SubElement(root, "text", {
            "x": str(x + _CLASS_W // 2), "y": str(y + _HEADER_H // 2 + 1),
            "class": "class-name",
        }).text = xml_escape(display_name) if display_name else "?"

        # attributes section
        if attrs:
            attr_top = y + _HEADER_H + 4
            ET.SubElement(root, "text", {
                "x": str(x + 10), "y": str(attr_top + 14),
                "class": "class-attr",
            }).text = xml_escape("─── attributes ───")

            for ai, attr in enumerate(attrs):
                ay = attr_top + _ATTR_H * (ai + 1)
                vis = _VIS_SYMBOL.get(attr.get("visibility", "private"), "-")
                line = f"{vis} {attr.get('name', '?')}: {attr.get('type', '?')}"
                ET.SubElement(root, "text", {
                    "x": str(x + 14), "y": str(ay + 14),
                    "class": "class-attr",
                }).text = xml_escape(line)

            # divider
            divider_y = attr_top + len(attrs) * _ATTR_H + 4
            ET.SubElement(root, "line", {
                "class": "class-border",
                "x1": str(x), "y1": str(divider_y),
                "x2": str(x + _CLASS_W), "y2": str(divider_y),
            })

        # methods section
        meth_top = y + _HEADER_H + attr_h + 8
        if methods:
            ET.SubElement(root, "text", {
                "x": str(x + 10), "y": str(meth_top + 14),
                "class": "class-method",
            }).text = xml_escape("─── methods ───")

            for mi, meth in enumerate(methods):
                my = meth_top + _ATTR_H * (mi + 1)
                vis = _VIS_SYMBOL.get(meth.get("visibility", "public"), "+")
                params_str = ", ".join(f"{p.get('name', '?')}: {p.get('type', '?')}"
                                       for p in meth.get("params", []))
                line = f"{vis} {meth.get('name', '?')}({params_str}): {meth.get('return_type', 'void')}"
                ET.SubElement(root, "text", {
                    "x": str(x + 14), "y": str(my + 14),
                    "class": "class-method",
                }).text = xml_escape(line)

    @staticmethod
    def _draw_relations(root, relations: list, positions: dict):
        for rel in relations:
            from_c = rel.get("from", "")
            to_c = rel.get("to", "")
            rtype = rel.get("type", "association")
            fp = positions.get(from_c)
            tp = positions.get(to_c)
            if not fp or not tp:
                continue

            style_info = _REL_STYLES.get(rtype, _REL_STYLES["association"])

            # edge between right side of from-class and left side of to-class
            x1 = fp[0] + _CLASS_W
            y1 = fp[1] + fp[2] // 2
            x2 = tp[0]
            y2 = tp[1] + tp[2] // 2

            mid_x = (x1 + x2) // 2
            line_cls = "rel-dashed" if style_info["dash"] else "rel-line"

            ET.SubElement(root, "path", {
                "class": line_cls,
                "d": f"M{x1},{y1} L{mid_x},{y1} L{mid_x},{y2} L{x2},{y2}",
            })

            # arrow at target
            if style_info["arrow"] == "triangle":
                # hollow triangle
                pts = f"{x2},{y2} {x2-10},{y2-6} {x2-10},{y2+6}"
                ET.SubElement(root, "polygon", {
                    "points": pts,
                    "fill": "#ffffff", "stroke": "#64748b", "stroke-width": "1.5",
                })
            elif style_info["arrow"] in ("diamond", "filled-diamond"):
                pts = f"{x2},{y2} {x2-8},{y2-5} {x2-4},{y2} {x2-8},{y2+5}"
                fill = "#64748b" if style_info["arrow"] == "filled-diamond" else "#ffffff"
                ET.SubElement(root, "polygon", {
                    "points": pts,
                    "fill": fill, "stroke": "#64748b", "stroke-width": "1.5",
                })
            else:
                # simple arrow
                ET.SubElement(root, "polygon", {
                    "points": f"{x2},{y2} {x2-8},{y2-5} {x2-8},{y2+5}",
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
