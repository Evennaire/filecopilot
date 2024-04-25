import re
import os
import json
from db_manager import DBManager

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
    
    def evaluate(self, **vars):
        if self.type == 'NUMBER':
            return self.value
        elif self.type == 'VAR':
            return vars[self.value]
        elif self.type == 'OP':
            if self.value == '+':
                return self.left.evaluate(**vars) + self.right.evaluate(**vars)
            elif self.value == '-':
                return self.left.evaluate(**vars) - self.right.evaluate(**vars)
            elif self.value == '*':
                return self.left.evaluate(**vars) * self.right.evaluate(**vars)
            elif self.value == '/':
                return self.left.evaluate(**vars) / self.right.evaluate(**vars)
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
            else:
                print("公式转换失败：不含可识别token, 原公式：", _expression)
        else:
            print("公式转换失败：不含等号, 原公式：", _expression)

        if self.ast != None:
            self.factor_keys = self.ast.factor_traverse(self.ast)
            print("公式转换成功", self)
    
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
    
    def is_equivalent(self, other):
        """Compares two formulas to determine if they are equivalent."""
        if not isinstance(other, Formula):
            return False
        # Compare result keys and the sorted list of factor keys
        return (self.result_key == other.result_key and
                sorted(self.factor_keys) == sorted(other.factor_keys))

# 计算两个tuple的相似度
# def tuple_similarity(tuple1, tuple2):
#     return len(set(tuple1) & set(tuple2)) / len(set(tuple1) | set(tuple2))

# TODO: 更科学的相似度计算
def para_similarity(para1, para2):
    s1 = set(para1["keys"].values())
    s2 = set(para2["keys"].values())
    return len(s1 & s2) / len(s1 | s2)

def get_formula_of_result(tuple, formulas, db):
    # value = tuple[-1]
    # keys = tuple[:-1]
    value = tuple["value"]
    keys = list(tuple["keys"].values())

    involved_formulas = []

    for key in keys:
        for formula in formulas:
            if key == formula.get_result_key():
                involved_formulas.append(formula)
    

    involved_items_per_formula = []
    for formula in involved_formulas:
        

        factors = formula.get_factor_keys()
        print(factors)
        involved_items_per_factor = {}
        # 获取到所有包含factor的数据
        for factor in factors:
            # todo: factor2tuple
            involved_items = []
            for item in db:
                if factor in item['content']['para']['keys'].values():
                    # involved_items.append(item['id'])
                    involved_items.append(item['content']['para'])
            # 每个factor，只保留相似度最大的唯一tuple
            best_item = max(involved_items, key=lambda item: para_similarity(tuple, item)) if len(involved_items) > 0 else None
            if best_item != None and para_similarity(tuple, best_item) < 0.3:
                best_item = None
            involved_items_per_factor[factor] = best_item
        involved_items_per_formula.append(involved_items_per_factor)
    
    return zip(involved_formulas, involved_items_per_formula)

def get_trend(tuple, trends, db):
    # value = tuple[-1]
    # keys = tuple[:-1]
    value = tuple["value"]
    keys = list(tuple["keys"].values())
    main_key_labels = ["表格名", "行标题", "列标题"]
    
    trend_current = []
    involved_trends = []

    for key in keys:
        for trend in trends:
            if key in trend:
                involved_trends.append(trend)
                trend_current.append(key)
    
    involved_items_per_trend = []
    for trend, trend_current_item in zip(involved_trends, trend_current):
        
        # 获取到所有包含factor的数据
        for trend_item in trend:
            involved_items = []
            if trend_item == trend_current_item:
                continue
            # todo: factor2tuple
            for item in db:
                if trend_item in item['content']['para']['keys'].values():
                    # print(item['content']['para'])
                    # print(len(set(keys) ^ set(item['content']['para'][:-1])))
                    # if len(set(keys) ^ set(item['content']['para'][:-1])) < 7: # 筛选出整个表的数据
                        
                    # if tuple_similarity(keys, item['content']['para'][:-1]) > 0.35:
                    # TODO 区分entity和property，以严谨考虑时间等变量
                    if len(set(keys) & set(item['content']['para']['keys'].values())) > 3 and \
                        all(
                            item['content']['para']['keys'][key_label] == tuple["keys"][key_label] # 主要key相同
                            or tuple["keys"][key_label] == trend_current_item # 或者是当前的key
                            for key_label in main_key_labels
                        ):
                        involved_items.append(item['content']['para'])
            # if len(involved_items) > 0:
            involved_items_per_trend.append({trend_item: involved_items})
    # return zip(involved_trends, involved_items_per_trend)
    # 去除 involved_items 为空的项
    return [(trend, trend_items) for trend, trend_items in zip(involved_trends, involved_items_per_trend) if any(trend_items.values())]
    

# 返回公式、趋势
def get_relations(value_tuple, all_formulas):
    # db_path = "db.json"
    # with open(db_path, 'r', encoding='utf-8') as f:
    #     db = json.load(f)
    db = DBManager.get_data()
    value_formulas_with_factors = get_formula_of_result(value_tuple, all_formulas, db)
    formulas = []
    # dependencies = []
    for value_formula_with_factor in value_formulas_with_factors:
        formula, factors = value_formula_with_factor
        formulas.append({"formula": formula.get_str(), "factors": factors})
        # dependencies.append(factors)
    #     print(formula)
    #     # for factor_id in factors:
    #     #     print(db[factor_id]['content']['para'])
    #     print(factors)
    # formulas = [x[0].get_str() for x in value_formulas_with_factors]
    # print("f", formulas)
    trends_data = []
    trends = [["2023-05-31", "2023-06-30"], ["LS", "YKY"]] # TODO 自动检测，不用写死
    value_trends_with_factors = get_trend(value_tuple, trends, db)
    for value_trend_with_factors in value_trends_with_factors:
        trend, factors = value_trend_with_factors
        print(trend)
        print(factors)

        trends_data.append({"trend": trend, "related_data": factors})

    return formulas, trends_data

if __name__ == "__main__":
    # formula = Formula('"总资产" =("合营企业资产"+"联营企业资产") / 2 + "本司资产"')
    # print(formula.evaluate(合营企业资产=100, 联营企业资产=200, 本司资产=300))
    # print(formula.get_str())

    # formula_strings = ['"D" = ("A" + "/.)B") + "C"', formula.get_str()]
    # formulas = [Formula(formula_string) for formula_string in formula_strings]

    # db_path = "db.json"
    # with open(db_path, 'r', encoding='utf-8') as f:
    #     db = json.load(f)
    
    # value_id = 60 # 426 资产总计
    # value_tuple = db[value_id]['content']['para']
    # print('正在查看', value_tuple)

    # # 数据源文件
    # src = db[value_id]['content']['src']
    # print(src)
    
    # # 公式关联
    # value_formulas_with_factors = get_formula_of_result(value_tuple, formulas, db)
    # for value_formula_with_factor in value_formulas_with_factors:
    #     formula, factors = value_formula_with_factor
    #     print(formula)
    #     for factor_id in factors:
    #         print(db[factor_id]['content']['para'])

    # # 趋势关联
    # trends = [["2023-05-31", "2023-06-30"]]
    # value_trends_with_factors = get_trend(value_tuple, trends, db)
    # for value_trend_with_factors in value_trends_with_factors:
    #     trend, factors = value_trend_with_factors
    #     print(trend)
    #     for factor_id in factors:
    #         print(db[factor_id]['content']['para'])

    # 来源一致性

    # 可靠标记

    # 机器自动验证

    # db_path = "db.json"
    # with open(db_path, 'r', encoding='utf-8') as f:
    #     db = json.load(f)
    db = DBManager.get_data()

    value_id = 1402 # 1398 # 60 # 426 资产总计
    value_tuple = db[value_id]['content']['para']
    print('正在查看', value_tuple)

    formula_strings = ["资产总计 =非流动资产合计+流动资产合计"]
    all_formulas = [Formula(formula_string) for formula_string in formula_strings]
    formulas, trends = get_relations(value_tuple, all_formulas)
    print("formulas: ", formulas)
    # print("dependencies: ", dependencies)
    # print("trends: ", trends)
    print("trends: ", json.dumps(trends, ensure_ascii=False, indent=4))
    