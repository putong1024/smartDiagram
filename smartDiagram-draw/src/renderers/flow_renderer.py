"""
Flow diagram renderer — produces real SVG from IR JSON input.

Layout algorithm:
  1. Nodes are arranged top-to-bottom in layers; each layer gets a y-coordinate.
  2. Nodes in the same layer are spread horizontally.
  3. Shapes: ellipse (start/end), rect (process/task), diamond (decision).
  4. Edges are drawn as polylines with arrowheads and optional condition labels.
"""

import math
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

from src.renderers.base_renderer import BaseRenderer

_NODE_W = 200
_NODE_H = 56
_DIAMOND_W = 240
_DIAMOND_H = 80
_GAP_X = 50
_GAP_Y = 70
_PADDING = 50


class FlowRenderer(BaseRenderer):

    def render_to_svg(self, ir_data: dict, output_path: str) -> None:
        self._ensure_output_dir(output_path)
        nodes = ir_data.get("nodes", [])
        edges = ir_data.get("edges", [])
        theme = ir_data.get("theme", "bw")
        use_color = theme != "bw"

        if not nodes:
            self._write_empty_svg(output_path, "No nodes found in IR data")
            return

        positions, total_size = self._layout(nodes, edges)
        svg_w, svg_h = total_size

        root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(svg_w), "height": str(svg_h),
            "viewBox": f"0 0 {svg_w} {svg_h}",
        })
        root.append(ET.Comment(f" Flow diagram — {len(nodes)} nodes, {len(edges)} edges "))

        style = ET.SubElement(root, "style")
        rect_cls = "fill:#ffffff;stroke:#3b82f6" if use_color else "fill:#ffffff;stroke:#6b7280"
        diamond_cls = "fill:#fef3c7;stroke:#d97706" if use_color else "fill:#f5f5f5;stroke:#6b7280"
        ellipse_cls = "fill:#dbeafe;stroke:#3b82f6" if use_color else "fill:#e5e7eb;stroke:#6b7280"
        style.text = f"""
.node-rect {{ {rect_cls}; stroke-width:1.5; rx:6; ry:6; }}
.node-diamond {{ {diamond_cls}; stroke-width:1.5; }}
.node-ellipse {{ {ellipse_cls}; stroke-width:1.5; }}
.node-text {{ font-size:14px; fill:#1e293b; font-family:system-ui,sans-serif; text-anchor:middle; dominant-baseline:central; }}
.edge-line {{ stroke:#64748b; stroke-width:1.5; fill:none; }}
.edge-label {{ font-size:12px; fill:#475569; font-family:system-ui,sans-serif; text-anchor:middle; }}
.bg {{ fill:#f8fafc; }}
"""

        ET.SubElement(root, "rect", {
            "class": "bg", "x": "0", "y": "0",
            "width": str(svg_w), "height": str(svg_h),
        })

        # draw edges first (below nodes)
        self._draw_edges(root, edges, positions)

        # draw nodes
        for nd in nodes:
            node_id = nd.get("id", "")
            pos = positions.get(node_id)
            if not pos:
                continue
            shape = nd.get("shape", "rect")
            label = nd.get("label", node_id)
            self._draw_node(root, shape, label, pos[0], pos[1], pos[2], pos[3])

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
    def _layout(nodes: list, edges: list):
        deps = {nd["id"]: set() for nd in nodes}
        for e in edges:
            fn = e.get("from", "")
            tn = e.get("to", "")
            if fn in deps and tn in deps:
                deps[tn].add(fn)

        layers = {}

        def assign_layer(nid: str, visiting: set = None) -> int:
            if nid in layers:
                return layers[nid]
            if visiting is None:
                visiting = set()
            if nid in visiting:
                # Cycle detected — assign minimum depth
                return 0
            if not deps.get(nid):
                layers[nid] = 0
                return 0
            visiting.add(nid)
            max_d = 0
            for dep in deps[nid]:
                max_d = max(max_d, assign_layer(dep, visiting) + 1)
            visiting.discard(nid)
            layers[nid] = max_d
            return max_d

        for nd in nodes:
            assign_layer(nd["id"])

        max_layer = max(layers.values()) if layers else 0
        layer_nodes = {}
        for nd in nodes:
            l = layers.get(nd["id"], 0)
            layer_nodes.setdefault(l, []).append(nd)

        positions = {}
        y = _PADDING
        svg_w = 600
        for l in range(max_layer + 1):
            nds = layer_nodes.get(l, [])
            if not nds:
                continue
            count = len(nds)
            row_w = count * (_NODE_W + _GAP_X) - _GAP_X
            start_x = max(_PADDING, (800 - row_w) // 2)
            for ni, nd in enumerate(nds):
                shape = nd.get("shape", "rect")
                if shape == "diamond":
                    w, h = _DIAMOND_W, _DIAMOND_H
                elif shape == "ellipse":
                    w, h = 160, 56
                else:
                    w, h = _NODE_W, _NODE_H
                x = start_x + ni * (w + _GAP_X)
                positions[nd["id"]] = (x, y, w, h)
                if x + w > svg_w:
                    svg_w = x + w + _PADDING
            y += _GAP_Y + max(
                (_DIAMOND_H if nd.get("shape") == "diamond" else
                 56 if nd.get("shape") == "ellipse" else _NODE_H)
                for nd in nds
            )

        return positions, (max(800, svg_w), max(400, y + _PADDING))

    # ------------------------------------------------------------------
    # drawing
    # ------------------------------------------------------------------

    @staticmethod
    def _draw_node(root, shape: str, label: str, x: int, y: int, w: int, h: int):
        cx = x + w // 2
        cy = y + h // 2

        if shape == "ellipse":
            rx = w // 2
            ry = h // 2
            ET.SubElement(root, "ellipse", {
                "class": "node-ellipse",
                "cx": str(cx), "cy": str(cy),
                "rx": str(rx), "ry": str(ry),
            })
        elif shape == "diamond":
            pts = f"{cx},{y} {x+w},{cy} {cx},{y+h} {x},{cy}"
            ET.SubElement(root, "polygon", {
                "class": "node-diamond",
                "points": pts,
            })
        else:
            ET.SubElement(root, "rect", {
                "class": "node-rect",
                "x": str(x), "y": str(y),
                "width": str(w), "height": str(h),
            })

        # label
        ET.SubElement(root, "text", {
            "x": str(cx), "y": str(cy),
            "class": "node-text",
        }).text = xml_escape(label) if label else ""

    @staticmethod
    def _draw_edges(root, edges: list, positions: dict):
        for e in edges:
            fn = e.get("from", "")
            tn = e.get("to", "")
            fp = positions.get(fn)
            tp = positions.get(tn)
            if not fp or not tp:
                continue

            x1 = fp[0] + fp[2] // 2
            y1 = fp[1] + fp[3]
            x2 = tp[0] + tp[2] // 2
            y2 = tp[1]

            mid_y = (y1 + y2) // 2
            path = f"M{x1},{y1} L{x1},{mid_y} L{x2},{mid_y} L{x2},{y2}"
            ET.SubElement(root, "path", {"class": "edge-line", "d": path})

            # arrow
            ET.SubElement(root, "polygon", {
                "points": f"{x2},{y2} {x2-5},{y2-8} {x2+5},{y2-8}",
                "fill": "#64748b",
            })

            # label on edge
            label = e.get("label", "")
            if label:
                ET.SubElement(root, "text", {
                    "x": str((x1 + x2) // 2),
                    "y": str(mid_y - 6),
                    "class": "edge-label",
                }).text = xml_escape(label)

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
