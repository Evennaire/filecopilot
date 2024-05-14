import re

class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {self.value})"

class Node:
    def __init__(self, token, left=None, right=None):
        self.type = token.type
        self.value = token.value
        self.value_print = token.value if token.type != 'VAR' else f'"{token.value}"'
        self.left = left
        self.right = right

    def __str__(self):
        return self._traverse(self)
    
    def _traverse(self, node):
        if node is None:
            return ''
        if node.left is None and node.right is None:
            return str(node.value_print)
        return f"({self._traverse(node.left)} {node.value_print} {self._traverse(node.right)})"
    
    def factor_traverse(self, node):
        if node is None:
            return []

        self_factor = []
        if node.type == 'VAR':
            self_factor =  [node.value]

        if node.left is None and node.right is None:
            return self_factor
        return self.factor_traverse(node.left) + self_factor + self.factor_traverse(node.right)
    
    # def to_dict(self):
    #     node_dict = {
    #         'type': self.type,
    #         'value': self.value
    #     }
    #     if self.left:
    #         node_dict['left'] = self.left.to_dict()
    #     if self.right:
    #         node_dict['right'] = self.right.to_dict()
    #     return node_dict
    
    def to_dict(self, merge_ops=['+', '*']):
        # 定义操作符优先级
        priority = {
            '+': 1, '-': 1,
            '*': 2, '/': 2
        }

        def recursive_collect(node, op):
            if node is None:
                return []

            if node.type != 'OP' or node.value != op:
                return [node]

            collected = []
            if node.left:
                collected.extend(recursive_collect(node.left, op))
            if node.right:
                collected.extend(recursive_collect(node.right, op))
            return collected

        def build_dict(node):
            if node.type != 'OP':
                return {'type': node.type, 'value': node.value}

            if node.value in merge_ops: # 一般只合并加法和乘法
                children = recursive_collect(node, node.value)
                children_dicts = [build_dict(child) for child in children if child is not None]
                return {'type': node.type, 'value': node.value, 'children': children_dicts}
            else:  # 对于不合并的操作符，保持明确的二元结构
                left_dict = build_dict(node.left) if node.left else None
                right_dict = build_dict(node.right) if node.right else None
                return {'type': node.type, 'value': node.value, 'left': left_dict, 'right': right_dict}

        return build_dict(self)
    
    def evaluate(self, **vars):
        if self.type == 'NUMBER':
            return self.value
        elif self.type == 'VAR':
            if self.value in vars:
                return vars[self.value]
            else:
                return None
        elif self.type == 'OP':
            left_val = self.left.evaluate(**vars)
            right_val = self.right.evaluate(**vars)
            # 如果有空值，返回最小化影响的默认值
            default_values = {'+': 0, '-': 0, '*': 1, '/': 1}
            left_val, right_val = [default_values[self.value] if val is None else val for val in [left_val, right_val]]

            if self.value == '+':
                return left_val + right_val
            elif self.value == '-':
                return left_val - right_val
            elif self.value == '*':
                return left_val * right_val
            elif self.value == '/':
                return left_val / right_val
        raise ValueError("Unsupported operation")


def tokenize(expression):
    tokens = []
    # 加入更多类型的标记，如括号
    token_specification = [
        ('NUMBER',   r'\b\d+\b'),            # Integer or decimal number
        ('OP',       r'[+\-*/]'),            # Arithmetic operators
        ('LPAREN',   r'\('),                 # Left parenthesis
        ('RPAREN',   r'\)'),                 # Right parenthesis
        ('VAR',      r'"[^"]+"'),            # Variables
        ('SKIP',     r'[ \t]'),              # Skip over spaces and tabs
    ]
    token_regex = '|'.join('(?P<%s>%s)' % pair for pair in token_specification)
    for mo in re.finditer(token_regex, expression):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'NUMBER':
            value = float(value) if '.' in value else int(value)
        elif kind == 'SKIP':
            continue
        elif kind == 'VAR':
            value = value.strip('"')  # Remove the surrounding quotes
        tokens.append(Token(kind, value))
    return tokens

def parse(tokens):
    def parse_factor(tokens, start):
        token = tokens[start]
        if token.type == 'NUMBER' or token.type == 'VAR':
            return Node(token), start + 1
        elif token.type == 'LPAREN':
            node, new_start = parse_expr(tokens, start + 1)
            if tokens[new_start].type != 'RPAREN':
                raise Exception("Missing ')'")
            return node, new_start + 1

    def parse_term(tokens, start):
        node, new_start = parse_factor(tokens, start)
        while new_start < len(tokens) and tokens[new_start].type == 'OP' and tokens[new_start].value in ('*', '/'):
            token = tokens[new_start]
            new_node, new_start = parse_factor(tokens, new_start + 1)
            node = Node(token, left=node, right=new_node)
        return node, new_start

    def parse_expr(tokens, start):
        node, new_start = parse_term(tokens, start)
        while new_start < len(tokens) and tokens[new_start].type == 'OP' and tokens[new_start].value in ('+', '-'):
            token = tokens[new_start]
            new_node, new_start = parse_term(tokens, new_start + 1)
            node = Node(token, left=node, right=new_node)
        return node, new_start

    return parse_expr(tokens, 0)[0]


class Formula:
    # 支持的公式：等号左边为一个实体项，右边为涉及多个实体项的计算公式，只能出现等号、加减乘除和左右括号，空格没关系
    def __init__(self, _expression) -> None:
        self.expression = _expression
        self.src = "unknown"
        self.tokens = []
        self.ast = None
        self.result_key = ""
        self.factor_keys = []

        if '=' in _expression:
            self.result_key = _expression.split('=')[0].strip().strip('"').strip()
            self.tokens = tokenize(_expression.split('=')[1].strip())
            if len(self.tokens) > 0:
                try:
                    self.ast = parse(self.tokens)
                except Exception as e:
                    print("公式转换失败：解析异常, 原公式：", _expression, e)
                    self.ast = None
            else:
                print("公式转换失败：不含可识别token, 原公式：", _expression)
                self.ast = None
        else:
            print("公式转换失败：不含等号, 原公式：", _expression)
            self.ast = None

        if self.ast != None:
            self.factor_keys = self.ast.factor_traverse(self.ast)
            # print("公式转换成功", self)
    
    def __str__(self) -> str:
        return f'"{self.result_key}" = {str(self.ast)}' 

    def evaluate(self, **args):
        return self.ast.evaluate(**args)

    def get_factor_keys(self):
        return self.factor_keys
    
    def get_result_key(self):
        return self.result_key
    
    def get_str(self):
        return self.__str__()
    
    def get_ast_json(self):
        if self.ast:
            return self.ast.to_dict()
        return None
    
    def is_equivalent(self, other):
        """Compares two formulas to determine if they are equivalent."""
        if not isinstance(other, Formula):
            return False
        # Compare result keys and the sorted list of factor keys
        return (self.result_key == other.result_key and
                sorted(self.factor_keys) == sorted(other.factor_keys))