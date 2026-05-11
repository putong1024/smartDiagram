"""
VSDX 导出器
生成兼容 Visio 2016+ 的 VSDX 文件

VSDX 基于 Open XML 格式，实质是 ZIP 包内的 XML 文件集合。
"""

import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


class VsdxExporter:
    """VSDX 导出器 — 创建单页 Visio 文档"""

    def export(self, ir_data: dict, output_path: str) -> None:
        """Export IR data to a VSDX file.

        Builds a minimal single-page VSDX with shapes derived from the IR,
        then packages everything into a ZIP archive.
        """
        chart_type = ir_data.get("type", "")

        if chart_type == "er":
            shapes = self._er_shapes(ir_data)
        elif chart_type == "flow":
            shapes = self._flow_shapes(ir_data)
        elif chart_type == "class":
            shapes = self._class_shapes(ir_data)
        else:
            shapes = []

        self._write_package(shapes, output_path)

    # ------------------------------------------------------------------
    # Shape builders
    # ------------------------------------------------------------------

    def _er_shapes(self, ir_data: dict) -> list[dict]:
        """Build VSDX shapes for an ER diagram."""
        shapes: list[dict] = []
        entities = ir_data.get("entities", [])
        x, y, w, h = 100, 100, 200, 80

        for i, entity in enumerate(entities):
            name = entity.get("name", f"Entity{i}")
            fields = entity.get("fields", [])
            row_h = 24
            body_h = max(len(fields), 1) * row_h + 20
            total_h = h + body_h

            shapes.append({
                "id": i + 1,
                "type": "group",
                "x": x,
                "y": y + i * (total_h + 40),
                "w": w,
                "h": total_h,
                "label": name,
                "children": [
                    {"type": "rect", "x": 0, "y": 0, "w": w, "h": 36, "fill": "#4472C4", "label": name},
                    *[
                        {"type": "rect", "x": 0, "y": 36 + j * row_h, "w": w, "h": row_h,
                         "fill": "#D9E2F3", "label": f.get("name", "") + " : " + f.get("type", "")}
                        for j, f in enumerate(fields)
                    ],
                ],
            })

        return shapes

    def _flow_shapes(self, ir_data: dict) -> list[dict]:
        """Build VSDX shapes for a flow diagram."""
        shapes: list[dict] = []
        nodes = ir_data.get("nodes", [])

        for i, node in enumerate(nodes):
            nid = node.get("id", f"n{i}")
            label = node.get("label", nid)
            shape_type = node.get("shape", "rect")

            shape: dict = {"id": i + 1, "label": label}

            if shape_type == "ellipse":
                shape.update({"type": "ellipse", "x": 100 + i * 150, "y": 80, "w": 120, "h": 50})
            elif shape_type == "diamond":
                shape.update({"type": "diamond", "x": 100 + i * 150, "y": 60, "w": 100, "h": 80})
            else:
                shape.update({"type": "rect", "x": 100 + i * 150, "y": 60, "w": 100, "h": 60})

            shapes.append(shape)

        # Add edges as connectors
        edges = ir_data.get("edges", [])
        for j, edge in enumerate(edges):
            from_id = self._find_shape_id(shapes, edge.get("from", ""), nodes)
            to_id = self._find_shape_id(shapes, edge.get("to", ""), nodes)
            if from_id and to_id:
                shapes.append({
                    "id": len(nodes) + j + 1,
                    "type": "connector",
                    "from": from_id,
                    "to": to_id,
                    "label": edge.get("label", ""),
                })

        return shapes

    def _class_shapes(self, ir_data: dict) -> list[dict]:
        """Build VSDX shapes for a class diagram."""
        shapes: list[dict] = []
        classes = ir_data.get("classes", [])
        x, w = 100, 240

        for i, cls in enumerate(classes):
            name = cls.get("name", f"Class{i}")
            fields = cls.get("fields", [])
            methods = cls.get("methods", [])
            row_h = 22
            fields_h = len(fields) * row_h + 10
            methods_h = len(methods) * row_h + 10
            total_h = 36 + fields_h + methods_h

            children: list[dict] = [
                {"type": "rect", "x": 0, "y": 0, "w": w, "h": 36, "fill": "#4472C4", "label": name},
            ]

            for j, f in enumerate(fields):
                vis = "+" if f.get("visibility") == "public" else "-"
                children.append({
                    "type": "rect", "x": 0, "y": 36 + j * row_h, "w": w, "h": row_h,
                    "fill": "#D9E2F3",
                    "label": f"{vis} {f.get('name', '')}: {f.get('type', '')}",
                })

            offset = 36 + fields_h
            for j, m in enumerate(methods):
                vis = "+" if m.get("visibility") == "public" else "-"
                params = ", ".join(p.get("name", "") for p in m.get("params", []))
                children.append({
                    "type": "rect", "x": 0, "y": offset + j * row_h, "w": w, "h": row_h,
                    "fill": "#E8D4F0",
                    "label": f"{vis} {m.get('name', '')}({params})",
                })

            shapes.append({
                "id": i + 1,
                "type": "group",
                "x": x,
                "y": 60 + i * (total_h + 40),
                "w": w,
                "h": total_h,
                "label": name,
                "children": children,
            })

        return shapes

    @staticmethod
    def _find_shape_id(shapes: list[dict], name: str, nodes: list[dict]) -> int | None:
        """Match a node name (label) back to a shape ID, or fall back to node index."""
        for s in shapes:
            if s.get("label") == name:
                return s["id"]
        for idx, n in enumerate(nodes):
            if n.get("id") == name:
                return idx + 1
        return None

    # ------------------------------------------------------------------
    # VSDX package assembly
    # ------------------------------------------------------------------

    def _write_package(self, shapes: list[dict], output_path: str) -> None:
        """Assemble and write the VSDX ZIP package."""
        page_content = self._build_page_xml(shapes)
        content_types = self._build_content_types_xml()
        rels = self._build_rels()
        document_rels = self._build_document_rels()
        document_xml = self._build_document_xml()

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", rels)
            zf.writestr("visio/document.xml", document_xml)
            zf.writestr("visio/_rels/document.xml.rels", document_rels)
            zf.writestr("visio/pages/page1.xml", page_content)
            zf.writestr("visio/pages/_rels/page1.xml.rels",
                        self._build_page_rels())

    def _build_page_xml(self, shapes: list[dict]) -> str:
        """Build the Visio page XML with all shapes."""
        ns = "http://schemas.microsoft.com/visio/2006/03/visio"
        ET.register_namespace("", ns)

        page = ET.Element(f"{{{ns}}}Page")
        title = ET.SubElement(page, f"{{{ns}}}PageSheet")
        name = ET.SubElement(title, f"{{{ns}}}PageName")
        name.text = "Page-1"

        contents = ET.SubElement(page, f"{{{ns}}}PageContents")
        shapes_elem = ET.SubElement(contents, f"{{{ns}}}Shapes")

        for s in shapes:
            self._shape_to_xml(shapes_elem, s, ns)

        return ET.tostring(page, encoding="unicode", xml_declaration=False)

    def _shape_to_xml(self, parent: ET.Element, s: dict, ns: str) -> None:
        """Convert a shape dict to Visio XML."""
        shape_el = ET.SubElement(parent, f"{{{ns}}}Shape")
        shape_el.set("ID", str(s["id"]))

        if s.get("type") == "connector":
            shape_el.set("Type", "Connector")
            # Connector geometry
            geom = ET.SubElement(shape_el, f"{{{ns}}}Geom")
            ET.SubElement(geom, f"{{{ns}}}MoveTo", {"X": "0", "Y": "0"})
            ET.SubElement(geom, f"{{{ns}}}LineTo", {"X": "1", "Y": "1"})
        else:
            # Shape text
            if s.get("label"):
                text_el = ET.SubElement(shape_el, f"{{{ns}}}Text")
                para = ET.SubElement(text_el, f"{{{ns}}}Para")
                ET.SubElement(para, f"{{{ns}}}HorizontalAlign").text = "1"
                cp = ET.SubElement(text_el, f"{{{ns}}}CP")
                cp.set("IX", "0")
                pp = ET.SubElement(text_el, f"{{{ns}}}PP")
                pp.set("IX", "0")
                fld = ET.SubElement(text_el, f"{{{ns}}}Fld")
                fld.set("IX", "0")
                ET.SubElement(text_el, f"{{{ns}}}Value").text = s.get("label", "")

        # Children (for groups)
        for child in s.get("children", []):
            child_el = ET.SubElement(shape_el, f"{{{ns}}}Shape")
            child_el.set("ID", str(child.get("id", s["id"] * 100 + 1)))

            if child.get("label"):
                text_el2 = ET.SubElement(child_el, f"{{{ns}}}Text")
                ET.SubElement(text_el2, f"{{{ns}}}Value").text = child.get("label", "")

            # Geometry
            geom2 = ET.SubElement(child_el, f"{{{ns}}}Geom")
            ct = child.get("type", "rect")
            if ct == "ellipse":
                ET.SubElement(geom2, f"{{{ns}}}Ellipse", {"CX": "0.5", "CY": "0.5", "RX": "0.5", "RY": "0.5"})
            else:
                ET.SubElement(geom2, f"{{{ns}}}MoveTo", {"X": "0", "Y": "0"})
                ET.SubElement(geom2, f"{{{ns}}}LineTo", {"X": str(child.get("w", 100)), "Y": "0"})
                ET.SubElement(geom2, f"{{{ns}}}LineTo", {
                    "X": str(child.get("w", 100)),
                    "Y": str(child.get("h", 60)),
                })
                ET.SubElement(geom2, f"{{{ns}}}LineTo", {"X": "0", "Y": str(child.get("h", 60))})
                ET.SubElement(geom2, f"{{{ns}}}LineTo", {"X": "0", "Y": "0"})

    @staticmethod
    def _build_content_types_xml() -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
            '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
            '  <Default Extension="xml" ContentType="application/xml"/>\n'
            '  <Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>\n'
            '  <Override PartName="/visio/pages/page1.xml" ContentType="application/vnd.ms-visio.page+xml"/>\n'
            '</Types>'
        )

    @staticmethod
    def _build_rels() -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            '  <Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>\n'
            '</Relationships>'
        )

    @staticmethod
    def _build_document_xml() -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<VisioDocument xmlns="http://schemas.microsoft.com/visio/2006/03/visio">\n'
            '  <DocumentSheet>\n'
            '  </DocumentSheet>\n'
            '</VisioDocument>'
        )

    @staticmethod
    def _build_document_rels() -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            '  <Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/page1.xml"/>\n'
            '</Relationships>'
        )

    @staticmethod
    def _build_page_rels() -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            '</Relationships>'
        )
