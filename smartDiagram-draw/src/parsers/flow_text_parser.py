"""
Flow diagram text parser — converts simple text descriptions into structured IR.

Input format: one or more lines describing steps and branches.
Examples:
  "login -> validate -> [yes] home / [no] error"
  "start -> validate -> {decision} -> [yes] end / [no] retry"

Syntax:
  A -> B          basic flow from A to B
  [label]         label on an edge (condition)
  /               branch separator (creates alternative from the node before it)
  (start)         start/end terminal (rendered as ellipse)
  {decision}      decision node (rendered as diamond)

Nodes whose name matches known keywords (start, end, decision, etc.)
automatically get the correct shape even without explicit brackets.
"""

import re

from src.models.ir_models import FlowNode, FlowEdge


def _extract_label(text: str) -> tuple[str, str]:
    """Extract optional [label] prefix from text. Returns (remaining_text, label)."""
    m = re.match(r'^\[(.+?)\]\s*', text)
    if m:
        return text[m.end():], m.group(1)
    return text, ""


def _infer_shape(name: str) -> str:
    lower = name.lower().strip("(){} ")
    if lower in ("start", "end", "begin", "stop", "exit", "beginning"):
        return "ellipse"
    if lower in ("decision", "if", "check", "validate", "verify", "approve", "condition"):
        return "diamond"
    return "rect"


def _tokenize(line: str) -> list[str]:
    return [p.strip() for p in re.split(r'\s*(?:->|→)\s*', line) if p.strip()]


def parse(text: str) -> tuple[list[dict], list[dict]]:
    """
    Parse flow description text into node and edge dicts.
    Returns (nodes, edges) compatible with FlowRenderer.

    Branch syntax: ... -> A -> [label] B / [label2] C / [label3] D
    This creates edges: A→B (label), A→C (label2), A→D (label3)
    where A is the node just before the first "/".
    """
    lines = text.strip().split("\n")
    all_nodes: dict[str, FlowNode] = {}
    all_edges: list[FlowEdge] = []
    node_counter = [0]

    def get_or_create(name: str) -> str:
        tidied = name.strip("(){}[] ")
        if not tidied:
            return ""
        if tidied not in all_nodes:
            all_nodes[tidied] = FlowNode(
                node_id=f"n{node_counter[0]}",
                label=tidied,
                shape=_infer_shape(name),
            )
            node_counter[0] += 1
        return all_nodes[tidied].id

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Split line at "/" to find branches.
        # The node just before "/" is the branch point:
        # "A -> B -> C / D" means branches from B: B->C and B->D
        raw_parts = re.split(r'\s+/\s+', line)

        # First part (before any "/") contains the shared prefix + first branch
        prefix_parts = _tokenize(raw_parts[0])

        # Determine the branch point: the second-to-last token in the prefix
        # is where the branches originate. The last token is the first branch target.
        if len(raw_parts) > 1 and len(prefix_parts) >= 2:
            branch_point_idx = len(prefix_parts) - 2
            branch_point_name = prefix_parts[branch_point_idx]
            # Clean label from branch point (shouldn't have one but just in case)
            bp_clean, _ = _extract_label(branch_point_name)
            bp_id = get_or_create(bp_clean)
        else:
            bp_id = None

        # Parse the first part: create all nodes/edges up to the branch
        prev_id = None
        for part in prefix_parts:
            text_content, label = _extract_label(part)
            node_id = get_or_create(text_content)
            if prev_id and node_id:
                all_edges.append(FlowEdge(
                    from_node=prev_id,
                    to_node=node_id,
                    label=label,
                ))
            prev_id = node_id

        # Parse remaining parts as branches from bp_id
        if bp_id is not None:
            for branch_text in raw_parts[1:]:
                # If branch starts with "->", strip it
                branch_text = re.sub(r'^\s*(?:->|→)\s*', '', branch_text).strip()
                branch_parts = _tokenize(branch_text)
                bp = bp_id

                for part in branch_parts:
                    text_content, label = _extract_label(part)
                    node_id = get_or_create(text_content)
                    if bp and node_id:
                        all_edges.append(FlowEdge(
                            from_node=bp,
                            to_node=node_id,
                            label=label,
                        ))
                    bp = node_id

    nodes_dict = [{
        "id": n.id,
        "label": n.label,
        "shape": n.shape,
    } for n in all_nodes.values()]

    edges_dict = [{
        "from": e.from_node,
        "to": e.to_node,
        "label": e.label or "",
    } for e in all_edges]

    return nodes_dict, edges_dict
