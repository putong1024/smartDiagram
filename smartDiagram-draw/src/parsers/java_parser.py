"""
Java code parser — converts Java source code into structured IR for class diagrams.

Parses basic Java class constructs:
  - Class declarations (with extends/implements)
  - Fields with visibility and type
  - Methods with parameters and return types
  - Interface declarations
"""

import re
from typing import Optional

from src.models.ir_models import ClassEntity, ClassAttribute, ClassMethod, ClassRelation


_VISIBILITY = {
    "public": "public",
    "private": "private",
    "protected": "protected",
}

_REL_PATTERNS = {
    "extends": "inheritance",
    "implements": "implements",
}


def _parse_visibility(modifiers: str) -> str:
    if "public" in modifiers:
        return "public"
    if "private" in modifiers:
        return "private"
    if "protected" in modifiers:
        return "protected"
    return "package"


def _strip_generics(name: str) -> str:
    return re.sub(r'<.*?>', '', name).strip()


def _parse_field(line: str) -> Optional[ClassAttribute]:
    # Pattern: [modifiers] type name [= default] ;
    m = re.match(
        r'^\s*((?:public|private|protected|static|final|volatile|transient)\s+)*'
        r'(\w+(?:\[\])?(?:<[^>]*>)?)\s+'
        r'(\w+)\s*'
        r'(?:=\s*[^;]+)?\s*;',
        line, re.IGNORECASE
    )
    if not m:
        return None

    modifiers = m.group(1) or ""
    field_type = _strip_generics(m.group(2))
    field_name = m.group(3)

    vis = _parse_visibility(modifiers)
    return ClassAttribute(name=field_name, attr_type=field_type, visibility=vis)


def _parse_method(line: str) -> Optional[ClassMethod]:
    # Pattern: [modifiers] returnType name(params) [throws ...] {
    m = re.match(
        r'^\s*((?:public|private|protected|static|final|abstract|synchronized)\s+)*'
        r'(\w+(?:\[\])?)\s+'
        r'(\w+)\s*'
        r'\(([^)]*)\)',
        line, re.IGNORECASE
    )
    if not m:
        return None

    # Skip if it looks like a field (contains = or ends with ; without ())
    if '=' in line or (';' in line and '(' not in line):
        return None

    modifiers = m.group(1) or ""
    return_type = _strip_generics(m.group(2))
    method_name = m.group(3)
    params_str = m.group(4)

    vis = _parse_visibility(modifiers)
    params = []
    if params_str.strip():
        for param in params_str.split(","):
            param = param.strip()
            pm = re.match(r'(\w+(?:\[\])?(?:<[^>]*>)?)\s+(\w+)', param)
            if pm:
                params.append({"name": pm.group(2), "type": _strip_generics(pm.group(1))})

    return ClassMethod(
        name=method_name,
        return_type=return_type,
        visibility=vis,
        params=params,
    )


def _clean_comment(line: str) -> str:
    """Remove inline comments from a line."""
    line = re.sub(r'//.*$', '', line)
    line = re.sub(r'/\*.*?\*/', '', line)
    return line.strip()


def parse_java(code: str) -> tuple[list[dict], list[dict]]:
    """
    Parse Java source code into class and relation dicts.
    Returns (classes, relations) compatible with ClassRenderer.
    """
    classes: list[ClassEntity] = []
    relations: list[ClassRelation] = []
    name_to_class: dict[str, ClassEntity] = {}

    # Remove block comments first
    code = re.sub(r'/\*[\s\S]*?\*/', '', code)

    # Split into lines
    lines = code.split("\n")

    current_class: Optional[ClassEntity] = None
    brace_depth = 0
    in_class_body = False
    extends = ""
    implements = ""
    package_name = ""

    for raw_line in lines:
        line = _clean_comment(raw_line)
        if not line:
            continue

        # Package declaration
        pm = re.match(r'^\s*package\s+([\w.]+)\s*;', line)
        if pm:
            package_name = pm.group(1)
            continue

        # Import lines — skip
        if re.match(r'^\s*import\s+', line):
            continue

        # Class/interface declaration
        cm = re.match(
            r'^\s*(public\s+)?(class|interface|abstract\s+class|final\s+class)\s+'
            r'(\w+)(?:\s*<[^>]*>)?'
            r'(?:\s+extends\s+(\w+))?'
            r'(?:\s+implements\s+([\w,\s]+))?'
            r'\s*\{',
            line, re.IGNORECASE
        )
        if cm:
            class_name = cm.group(3)
            extends = cm.group(4) or ""
            implements = cm.group(5) or ""
            current_class = ClassEntity(name=class_name, package=package_name)
            name_to_class[class_name] = current_class

            if extends:
                relations.append(ClassRelation(
                    from_class=class_name,
                    to_class=extends.strip(),
                    rel_type="inheritance",
                ))
            if implements:
                for iface in implements.split(","):
                    relations.append(ClassRelation(
                        from_class=class_name,
                        to_class=iface.strip(),
                        rel_type="implements",
                    ))

            in_class_body = True
            brace_depth = 1
            continue

        # Track brace depth within class body
        if in_class_body:
            brace_depth += line.count("{") - line.count("}")
            if brace_depth <= 0:
                # Class body ended
                if current_class is not None:
                    classes.append(current_class)
                    current_class = None
                in_class_body = False
                brace_depth = 0
                continue

        if not in_class_body or current_class is None:
            continue

        # Try parsing as field
        field = _parse_field(line)
        if field:
            current_class.attributes.append(field)
            continue

        # Try parsing as method
        method = _parse_method(line)
        if method:
            current_class.methods.append(method)
            continue

    # Close any unclosed class
    if current_class is not None:
        classes.append(current_class)

    classes_dict = [{
        "name": c.name,
        "package": c.package,
        "attributes": [{"name": a.name, "type": a.type, "visibility": a.visibility}
                        for a in c.attributes],
        "methods": [{"name": m.name, "return_type": m.return_type,
                      "visibility": m.visibility,
                      "params": [{"name": p["name"], "type": p["type"]} for p in m.params]}
                     for m in c.methods],
    } for c in classes]

    relations_dict = [{
        "from": r.from_class,
        "to": r.to_class,
        "type": r.type,
    } for r in relations]

    return classes_dict, relations_dict
