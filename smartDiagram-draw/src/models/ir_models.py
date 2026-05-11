"""
中间表示(IR)数据模型定义
与 PRD 中定义的 IR JSON 结构对应
"""

from typing import Optional


class ErField:
    """ER图字段"""
    def __init__(self, name: str, field_type: str, is_pk: bool = False,
                 is_nullable: bool = True, default: Optional[str] = None,
                 comment: str = ""):
        self.name = name
        self.type = field_type
        self.is_pk = is_pk
        self.is_nullable = is_nullable
        self.default = default
        self.comment = comment


class ErEntity:
    """ER图实体"""
    def __init__(self, name: str, comment: str = "", fields: list = None):
        self.name = name
        self.comment = comment
        self.fields = fields or []


class ErRelation:
    """ER图关系"""
    def __init__(self, from_entity: str, to_entity: str,
                 from_field: str, to_field: str, rel_type: str = "1:N"):
        self.from_entity = from_entity
        self.to_entity = to_entity
        self.from_field = from_field
        self.to_field = to_field
        self.type = rel_type


class FlowNode:
    """流程图节点"""
    def __init__(self, node_id: str, label: str, shape: str = "rect"):
        self.id = node_id
        self.label = label
        self.shape = shape  # rect, diamond, ellipse


class FlowEdge:
    """流程图边"""
    def __init__(self, from_node: str, to_node: str, label: str = ""):
        self.from_node = from_node
        self.to_node = to_node
        self.label = label


class ClassAttribute:
    """类图属性"""
    def __init__(self, name: str, attr_type: str, visibility: str = "private"):
        self.name = name
        self.type = attr_type
        self.visibility = visibility


class ClassMethod:
    """类图方法"""
    def __init__(self, name: str, return_type: str = "void",
                 visibility: str = "public", params: list = None):
        self.name = name
        self.return_type = return_type
        self.visibility = visibility
        self.params = params or []


class ClassEntity:
    """类图类"""
    def __init__(self, name: str, package: str = "",
                 attributes: list = None, methods: list = None):
        self.name = name
        self.package = package
        self.attributes = attributes or []
        self.methods = methods or []


class ClassRelation:
    """类图关系"""
    def __init__(self, from_class: str, to_class: str, rel_type: str = "association"):
        self.from_class = from_class
        self.to_class = to_class
        self.type = rel_type
