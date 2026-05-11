"""
SQL 建表语句解析器
解析 CREATE TABLE 语句，提取表结构信息
"""

import re
from src.models.ir_models import ErEntity, ErField


class SqlParser:
    """SQL 解析器"""

    def parse(self, sql_text: str) -> list:
        """解析多个 CREATE TABLE 语句，返回 ErEntity 列表"""
        entities = []
        # 按 CREATE TABLE 分割
        blocks = re.split(r'\bCREATE\s+TABLE\b', sql_text, flags=re.IGNORECASE)
        for block in blocks:
            block = block.strip()
            if not block:
                continue
            entity = self._parse_create_table("CREATE TABLE " + block)
            if entity:
                entities.append(entity)
        return entities

    def _parse_create_table(self, sql: str):
        """解析单个 CREATE TABLE 语句"""
        # 提取表名
        name_match = re.search(
            r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`"\[]?(\w+)[`"\]]?\s*\(',
            sql, re.IGNORECASE
        )
        if not name_match:
            return None

        table_name = name_match.group(1)

        # 提取 COMMENT
        comment_match = re.search(r"COMMENT\s*['\"](.+?)['\"]\s*\)", sql, re.IGNORECASE)
        table_comment = comment_match.group(1) if comment_match else ""

        # 提取括号内的字段定义区域
        paren_depth = 0
        start = sql.index('(')
        content = ""
        for i, ch in enumerate(sql[start:], start):
            if ch == '(':
                paren_depth += 1
            elif ch == ')':
                paren_depth -= 1
            if paren_depth == 0 and i > start:
                content = sql[start+1:i]
                break
            elif i == len(sql) - 1:
                content = sql[start+1:]

        if not content:
            return None

        lines = self._split_fields(content)
        fields = []
        for line in lines:
            field = self._parse_field(line)
            if field:
                fields.append(field)

        entity = ErEntity(name=table_name, comment=table_comment, fields=fields)
        return entity

    def _split_fields(self, content: str) -> list:
        """按逗号分割字段，但忽略括号内的逗号"""
        fields = []
        depth = 0
        current = []
        for ch in content:
            if ch == '(':
                depth += 1
                current.append(ch)
            elif ch == ')':
                depth -= 1
                current.append(ch)
            elif ch == ',' and depth == 0:
                fields.append(''.join(current).strip())
                current = []
            else:
                current.append(ch)
        if current:
            fields.append(''.join(current).strip())
        return fields

    def _parse_field(self, field_def: str):
        """解析单个字段定义"""
        field_def = field_def.strip()
        if not field_def:
            return None

        # 跳过约束定义 (PRIMARY KEY, FOREIGN KEY, INDEX, KEY, UNIQUE, CONSTRAINT)
        if re.match(r'^\s*(PRIMARY\s+KEY|FOREIGN\s+KEY|INDEX|KEY|UNIQUE|CONSTRAINT|CHECK)\b',
                    field_def, re.IGNORECASE):
            return None

        # 提取字段名
        name_match = re.match(r'[`"\[]?(\w+)[`"\]]?\s+', field_def)
        if not name_match:
            return None

        field_name = name_match.group(1)
        rest = field_def[name_match.end():]

        # 提取类型
        type_match = re.match(r'(\w+)(?:\((\d+(?:\s*,\s*\d+)?)\))?', rest, re.IGNORECASE)
        if not type_match:
            return None

        field_type = type_match.group(0)
        rest = rest[type_match.end():].strip()

        # 提取约束 (inline PRIMARY KEY or AUTO_INCREMENT imply PK)
        is_pk = bool(re.search(r'PRIMARY\s+KEY', rest, re.IGNORECASE)) or bool(re.search(r'AUTO_INCREMENT', rest, re.IGNORECASE))
        is_nullable = not bool(re.search(r'NOT\s+NULL', rest, re.IGNORECASE))

        # 提取默认值
        default_match = re.search(r"DEFAULT\s+(\S+)", rest, re.IGNORECASE)
        default_val = default_match.group(1) if default_match else None

        # 提取 COMMENT
        comment_match = re.search(r"COMMENT\s*['\"](.+?)['\"]", rest, re.IGNORECASE)
        comment = comment_match.group(1) if comment_match else ""

        if default_val:
            default_val = default_val.strip("'\"")
        field_type_clean = field_type.upper()

        return ErField(
            name=field_name,
            field_type=field_type_clean,
            is_pk=is_pk,
            is_nullable=is_nullable,
            default=default_val,
            comment=comment
        )
