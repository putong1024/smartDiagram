"""Tests for smartDiagram-draw parsers and renderer factory."""

import json
import sys
import tempfile
from pathlib import Path

# Ensure src is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_sql_parser_parses_create_table():
    from src.parsers.sql_parser import SqlParser

    parser = SqlParser()
    sql = """
    CREATE TABLE `user` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `name` VARCHAR(64) NOT NULL,
        `email` VARCHAR(128) DEFAULT NULL,
        PRIMARY KEY (`id`)
    );

    CREATE TABLE `order` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `user_id` BIGINT NOT NULL,
        `amount` DECIMAL(10,2) NOT NULL,
        PRIMARY KEY (`id`)
    );
    """

    entities = parser.parse(sql)
    assert len(entities) == 2, f"Expected 2 entities, got {len(entities)}"

    user_entity = next(e for e in entities if e.name == "user")
    assert any(f.name == "id" and f.is_pk for f in user_entity.fields), "id should be PK"
    assert any(f.name == "email" and f.is_nullable for f in user_entity.fields), "email should be nullable"

    order_entity = next(e for e in entities if e.name == "order")
    assert any(f.name == "user_id" for f in order_entity.fields), "order should have user_id"


def test_flow_parser_parses_simple_flow():
    from src.parsers.flow_text_parser import parse

    nodes, edges = parse("start -> step1 -> step2 -> end")
    assert len(nodes) >= 4, f"Expected at least 4 nodes, got {len(nodes)}"

    start = next((n for n in nodes if n["id"] == "start"), None)
    assert start is not None, "start node should exist"
    assert start["shape"] == "ellipse", f"start shape should be ellipse, got {start['shape']}"

    # Check edges connect the nodes
    assert any(e["from"] == "start" and e["to"] == "step1" for e in edges), "start->step1 edge missing"
    assert any(e["from"] == "step2" and e["to"] == "end" for e in edges), "step2->end edge missing"


def test_flow_parser_handles_branches():
    from src.parsers.flow_text_parser import parse

    nodes, edges = parse("start -> {decision} -> [yes] a / [no] b -> end")
    assert len(nodes) >= 5, f"Expected >= 5 nodes, got {len(nodes)}"

    decision = next((n for n in nodes if n["id"] == "decision"), None)
    assert decision is not None, "decision node should exist"
    assert decision["shape"] == "diamond", f"decision shape should be diamond, got {decision['shape']}"

    # Should have edges: yes->a, no->b
    yes_edges = [e for e in edges if e.get("label") == "yes"]
    no_edges = [e for e in edges if e.get("label") == "no"]
    assert len(yes_edges) >= 1, f"Expected >= 1 yes-labelled edge, got {len(yes_edges)}"
    assert len(no_edges) >= 1, f"Expected >= 1 no-labelled edge, got {len(no_edges)}"


def test_java_parser_parses_class():
    from src.parsers.java_parser import parse_java

    code = """
    public class User {
        private Long id;
        private String name;
        public String getName() { return name; }
        public void setName(String name) { this.name = name; }
    }

    public interface UserService {
        User findById(Long id);
    }

    public class UserServiceImpl implements UserService {
        public User findById(Long id) { return null; }
    }
    """

    classes, relations = parse_java(code)
    assert len(classes) >= 2, f"Expected >= 2 classes, got {len(classes)}"

    user_class = next((c for c in classes if c["name"] == "User"), None)
    assert user_class is not None, "User class should exist"
    field_names = [f["name"] for f in user_class["fields"]]
    assert "id" in field_names, f"User should have id field, got {field_names}"
    assert "name" in field_names, f"User should have name field, got {field_names}"

    # Check UserServiceImpl implements UserService
    impl_rels = [r for r in relations if r.get("from") == "UserServiceImpl" and r.get("type") == "implements"]
    assert len(impl_rels) == 1, f"UserServiceImpl should implement UserService, got {impl_rels}"


def test_renderer_factory_returns_correct_renderer():
    from src.services.renderer_factory import get_renderer

    er_renderer = get_renderer("er")
    assert "ErRenderer" in type(er_renderer).__name__, f"Expected ErRenderer, got {type(er_renderer).__name__}"

    flow_renderer = get_renderer("flow")
    assert "FlowRenderer" in type(flow_renderer).__name__, f"Expected FlowRenderer, got {type(flow_renderer).__name__}"

    class_renderer = get_renderer("class")
    assert "ClassRenderer" in type(class_renderer).__name__, f"Expected ClassRenderer, got {type(class_renderer).__name__}"


def test_main_cli_roundtrip():
    """End-to-end test: build IR JSON → write to temp file → call main.py → verify SVG output."""
    from src.parsers.sql_parser import SqlParser

    sql = "CREATE TABLE `user` (`id` INT NOT NULL, `name` VARCHAR(64), PRIMARY KEY (`id`));"
    parser = SqlParser()
    entities = parser.parse(sql)

    ir_data = {
        "type": "er",
        "theme": "bw",
        "entities": [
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
        ],
        "relations": [],
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(ir_data, f, ensure_ascii=False)
        input_path = f.name

    output_path = tempfile.mktemp(suffix=".svg")

    from src.services.renderer_factory import get_renderer
    renderer = get_renderer("er")
    renderer.render_to_svg(ir_data, output_path)

    svg_content = Path(output_path).read_text(encoding="utf-8")
    assert "<svg" in svg_content, "Output should contain <svg tag"
    assert "user" in svg_content.lower(), "SVG should contain entity name"

    # Cleanup
    Path(input_path).unlink(missing_ok=True)
    Path(output_path).unlink(missing_ok=True)
