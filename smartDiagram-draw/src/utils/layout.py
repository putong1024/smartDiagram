"""
自动布局工具
提供 ER 图、流程图、类图的自动布局算法

所有布局函数返回 { "<node_id>": (x, y) } 形式的坐标字典。
"""

from collections import deque


def layout_er_hierarchical(entities: list, relations: list) -> dict:
    """ER 图层次布局 — 从左到右排列实体"""
    if not entities:
        return {}

    positions: dict[str, tuple[float, float]] = {}
    x_gap = 300
    y_gap = 240

    # 按行排列，每行最多 3 个实体
    row_size = 3
    for idx, entity in enumerate(entities):
        name = entity.get("name") or entity.get("id", f"e{idx}")
        row = idx // row_size
        col = idx % row_size
        x = 80 + col * x_gap
        y = 60 + row * y_gap
        positions[name] = (x, y)

    return positions


def layout_flow_topological(nodes: list, edges: list) -> dict:
    """流程图从上到下拓扑布局 — 支持带环图（自动检测环并分配层）"""
    if not nodes:
        return {}

    node_ids = [n["id"] for n in nodes]
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    in_degree: dict[str, int] = {nid: 0 for nid in node_ids}

    for edge in edges:
        from_id = edge.get("from") or edge.get("from_node")
        to_id = edge.get("to") or edge.get("to_node")
        if from_id in adj and to_id in node_ids:
            adj[from_id].append(to_id)
            in_degree[to_id] = in_degree.get(to_id, 0) + 1

    # Topological sort with cycle-safe fallback
    layer: dict[str, int] = {}
    queue = deque([nid for nid in node_ids if in_degree.get(nid, 0) == 0])
    visited = set(queue)
    current_layer = 0

    while queue:
        for _ in range(len(queue)):
            nid = queue.popleft()
            layer[nid] = current_layer
            for neighbor in adj.get(nid, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] <= 0 and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        current_layer += 1

    # Assign remaining (cyclic) nodes
    for nid in node_ids:
        if nid not in layer:
            layer[nid] = current_layer
            current_layer += 1

    # Build position map
    positions: dict[str, tuple[float, float]] = {}
    layer_nodes: dict[int, list[str]] = {}
    for nid, l in layer.items():
        layer_nodes.setdefault(l, []).append(nid)

    x_start = 80
    x_gap = 200
    y_gap = 140
    y_start = 60

    for l, l_nodes in layer_nodes.items():
        total_width = (len(l_nodes) - 1) * x_gap
        for i, nid in enumerate(l_nodes):
            x = x_start + i * x_gap - total_width / 2
            if len(l_nodes) == 1:
                x = 400
            y = y_start + l * y_gap
            positions[nid] = (x, y)

    return positions


def layout_class_hierarchical(classes: list, relations: list) -> dict:
    """类图从左到右层次布局"""
    if not classes:
        return {}

    positions: dict[str, tuple[float, float]] = {}
    x_gap = 320
    y_gap = 200

    # 按行排列，每行最多 3 个类
    row_size = 3
    for idx, cls in enumerate(classes):
        name = cls.get("name") or cls.get("id", f"c{idx}")
        row = idx // row_size
        col = idx % row_size
        x = 80 + col * x_gap
        y = 60 + row * y_gap
        positions[name] = (x, y)

    return positions


def build_adjacency_list(nodes: list, edges: list) -> dict:
    """从节点和边构建邻接表"""
    adj = {n: [] for n in nodes}
    for edge in edges:
        from_node = edge.get("from") or edge.get("from_node") or edge.get("from_class")
        to_node = edge.get("to") or edge.get("to_node") or edge.get("to_class")
        if from_node in adj and to_node:
            adj[from_node].append(to_node)
    return adj
