import re
import os
import json
from db_manager import DBManager
from formula import Formula, to_number

# 计算两个tuple的相似度
# def tuple_similarity(tuple1, tuple2):
#     return len(set(tuple1) & set(tuple2)) / len(set(tuple1) | set(tuple2))

# TODO: 更科学的相似度计算
def para_similarity(para1, para2):
    s1 = set(para1["keys"].values())
    s2 = set(para2["keys"].values())
    return len(s1 & s2) / len(s1 | s2)

def are_floats_equal(a, b, epsilon: float = 1e-10) -> bool:
    a, b = to_number(a), to_number(b)
    if a is None or b is None:
        return False
    return abs(a - b) < epsilon * max(abs(a), abs(b))
    
def get_factors_from_formulas(target_content, formulas, db):
    target_tuple = target_content['para']
    if "keys" not in target_tuple:
        return []
    target_keys = list(target_tuple["keys"].values())
    src = target_content["src"]

    involved_formulas = []

    for key in target_keys:
        for formula in formulas:
            # 目前公式都只涉及单一sheet
            if key == formula.get_result_key() and all(src[key] == formula.get_src()[key] for key in ("src_file_name", "src_page")):
            # if key == formula.get_result_key():
                involved_formulas.append(formula)
    
    def find_item_by_key(key, db):
        involved_items = []
        for item in db:
            if 'keys' not in item['content']['para']:
                continue
            if key in item['content']['para']['keys'].values() and para_similarity(target_tuple, item['content']['para']) > 0.4:
                # involved_items.append(item['id'])
                item_data = {
                    "id": item['id'],
                    "para": item['content']['para'],
                    "src": item['content']['src']
                }
                involved_items.append(item_data)
        # 每个key，只保留和当前tuple相似度最大的唯一tuple
        best_item = max(involved_items, key=lambda item: para_similarity(target_tuple, item["para"])) if len(involved_items) > 0 else None
        return best_item

    involved_items_per_formula = []
    evaluation_results = []
    for formula in involved_formulas:
        factors = formula.get_factor_keys()
        print(factors)
        involved_items_per_factor = {}
        # 获取到所有包含factor的数据
        for factor in factors:
            involved_items_per_factor[factor] = find_item_by_key(factor, db)

        # formula对factors在公式中的值进行evaluate

        result_item = find_item_by_key(formula.get_result_key(), db)
        result_value = result_item["para"]["value"] if result_item else None # value可能为空
        args = {factor: item["para"]["value"] for factor, item in involved_items_per_factor.items() if item } #  and item["para"]["value"] is not None} # 空值也加入
        formula_value = formula.evaluate(**args)
        evaluation_res = {
            "left": result_value,
            "right": formula_value,
            "correct": are_floats_equal(result_value, formula_value),
            "ast": formula.get_ast_json_with_data(**args),
        }
        evaluation_results.append(evaluation_res)
        involved_items_per_formula.append(involved_items_per_factor)
    
    return zip(involved_formulas, involved_items_per_formula, evaluation_results)

# def get_factors_from_trends(tuple, trends, db):
#     value = tuple["value"]
#     keys = list(tuple["keys"].values())
#     # main_key_labels = ["表格名", "行标题", "列标题"]
    
#     trend_current = []
#     involved_trends = []

#     for key in keys:
#         for trend in trends:
#             if key in trend:
#                 involved_trends.append(trend)
#                 trend_current.append(key)
    
#     involved_items_per_trend = []
#     for trend, trend_current_item in zip(involved_trends, trend_current):

#         involved_items_per_factor = {}
#         # 获取到所有包含factor的数据
#         for trend_item in trend:
#             involved_items = []
#             if trend_item == trend_current_item: # 目前不包含自身
#                 continue
#             for item in db:
#                 if trend_item in item['content']['para']['keys'].values():
#                     # print(item['content']['para'])
                        
#                     # if tuple_similarity(keys, item['content']['para'][:-1]) > 0.35:
#                     # TODO 特殊处理部分 attributes？如单位
#                     if all(
#                             not key_label in tuple["keys"] # key不在tuple中，则暂时不考虑
#                             or key == tuple["keys"][key_label] # key相同
#                             or tuple["keys"][key_label] == trend_current_item # 或者是当前的key
#                             for key_label, key in item['content']['para']['keys'].items()
#                         ):
#                         item_data = {}
#                         item_data["id"] = item['id']
#                         item_data["para"] = item['content']['para']
#                         involved_items.append(item_data)
#             if involved_items:
#                 involved_items_per_factor[trend_item] = involved_items
#         involved_items_per_trend.append(involved_items_per_factor)
#     # return zip(involved_trends, involved_items_per_trend)
#     # 去除 involved_items 为空的项
#     return [(trend, trend_items) for trend, trend_items in zip(involved_trends, involved_items_per_trend) if any(trend_items.values())]

# 不预先设定trends，自动检测
# 返回的 related_data 包含自身
def get_trends_and_factors(tuple, db):
    if "keys" not in tuple:
        return []
    target_keys = tuple["keys"]
    # TODO 不同行、列标题也可能构成trend，未借助AI时，暂时不考虑
    excluded_key_labels = ["行标题", "列标题"]
    
    # This dictionary will store the trends for each key label that is not exclusive
    # trends = {key: {} for key in target_keys if key not in excluded_key_labels}
    trends = {key: {} for key in target_keys if all(label not in key for label in excluded_key_labels)} # key 可能有数字后缀
    
    # Traverse the database once to collect trends
    for item in db:
        if "keys" not in item['content']['para']:
            continue
        item_keys = item['content']['para']['keys']
        
        # Check each key in the target tuple
        for key in trends:
            item_key_value = item_keys.get(key)
            if item_key_value:
                # TODO 特殊处理部分 attributes？如单位
                # If the rest of the keys match except the current key, it's part of the trend
                if all(item_keys.get(k, target_keys[k]) == target_keys[k] for k in target_keys if k != key):
                    if item_key_value not in trends[key]:
                        trends[key][item_key_value] = []
                    trends[key][item_key_value].append(item)

    # Prepare the output by filtering out non-trend keys and organizing the data
    involved_trends = []
    involved_items_per_trend = []
    # print("trends: ", trends.keys())
    # print(json.dumps(trends, ensure_ascii=False, indent=4))
    
    for key_label, variations in trends.items():
        if len(variations) > 1:  # Only consider it a trend if there's more than one variation
            trend = list(variations.keys())
            involved_trends.append({
                "label": key_label,
                "keys": trend
            })
            # print("variations: ", variations)

            involved_items_per_factor = {}
            for key in trend:
                involved_items = []
                
                for item in variations[key]:
                    item_data = {
                        "id": item['id'],
                        "para": item['content']['para'],
                        "src": item['content']['src']
                    }
                    involved_items.append(item_data)
                involved_items_per_factor[key] = involved_items
            involved_items_per_trend.append(involved_items_per_factor)
    
    return zip(involved_trends, involved_items_per_trend)

# 返回公式、趋势
def get_relations(target_content, all_formulas, database_name):
    # db_path = "db.json"
    # with open(db_path, 'r', encoding='utf-8') as f:
    #     db = json.load(f)
    db = DBManager.get_data(database_name)
    value_formulas_with_factors = get_factors_from_formulas(target_content, all_formulas, db)
    formulas = []
    for value_formula_with_factor in value_formulas_with_factors:
        formula, factors, evaluation = value_formula_with_factor
        formula_data = {"str": formula.get_str(), "result": formula.get_result_key()}
        formulas.append({"formula": formula_data, "factors": factors, "evaluation": evaluation})

    # formulas = [x[0].get_str() for x in value_formulas_with_factors]
    # print("f", formulas)
    trends_data = []
    # trends = [["2023-05-31", "2023-06-30"], ["LS", "YKY", "QRST-05"]]
    # value_trends_with_factors = get_factors_from_trends(target_content['para'], trends, db)
    value_trends_with_factors = get_trends_and_factors(target_content['para'], db) # 自动检测，不写死
    for value_trend_with_factors in value_trends_with_factors:
        trend, factors = value_trend_with_factors
        # print(trend)
        # print(factors)

        trends_data.append({"trend": trend, "related_data": factors})

    return formulas, trends_data

if __name__ == "__main__":

    database_name = "ywt"
    db = DBManager.get_data(database_name)

    value_id = 44 # 136 # 952 # 492 # 1076 # 1398 # 60 # 426 流动资产合计
    target_content = db[value_id]['content']

    # formula_strings = ["资产总计 =非流动资产合计+流动资产合计"]
    all_formulas = [Formula(existing['formula_str'], existing['src']) for existing in DBManager.get_formulas(database_name)]

    print('正在查看', json.dumps(target_content, ensure_ascii=False, indent=4))
    formulas, trends = get_relations(target_content, all_formulas, database_name)

    print("formulas: ", json.dumps(formulas, ensure_ascii=False, indent=4))
    print("trends: ", json.dumps(trends, ensure_ascii=False, indent=4))

    # print("Evaluate")
    # formula = Formula('"总资产" =("合营企业资产"+"联营企业资产") / 2 + "本司资产"')
    # args = {"合营企业资产": 100, "联营企业资产": None, "本司资产": 300}
    # print(formula.evaluate(**args))
    # print(json.dumps(formula.get_ast_json_with_data(**args), ensure_ascii=False, indent=4))
    # print(formula.get_str())

    # formula = Formula("\"所有者权益(或股东权益)合计\"=\"实收资本(或股本)\"+\"其他权益工具\"-\"资本公积\"-\"减：库存股\"+\"其他综合收益\"+\"盈余公积\"+\"未分配利润\"")
    # print("AST json: ", json.dumps(formula.get_ast_json(), ensure_ascii=False, indent=4))
    # print("AST json: ", json.dumps(formula.get_ast_json_with_data(实收资本=100, 其他权益工具=None, 资本公积=50, 减库存股=10, 其他综合收益=20, 盈余公积=30, 未分配利润=40), ensure_ascii=False, indent=4))


    # formula_strings = ['"D" = ("A" + "/.)B") + "C"', formula.get_str()]
    # formulas = [Formula(formula_string) for formula_string in formula_strings]
    
    # 公式关联

    # 趋势关联

    # 来源一致性

    # 可靠标记

    # 机器自动验证

    # formula = Formula('"其他收益"="投资收益（损失以“－”号填列）"+"汇兑收益"+"净敞口套期收益"+"公允价值变动收益"+"信用减值损失"+"资产减值损失"+"资产处置收益（损失以"-”号填列）"')
    # print(formula.get_str())
    # formula = Formula('"其他收益"="资产处置收益（损失以"-')
    # print(formula.get_str())
    # formula = Formula("\"二、营业利润（亏损以“－”号填列）\" = (((((((\"营业收入\" - \"减：营业成本\") - \"税金及附加\") - \"销售费用\") - \"管理费用\") - \"研究费用\") - \"财务费用\") + \"投资收益（损失以“－”号填列）\")")   
    # print(formula.get_str())



    # database_name = "ywt"
    # db = DBManager.get_data(database_name)

    # value_id = 2487 # 136 # 952 # 492 # 1076 # 1398 # 60 # 426 流动资产合计
    # target_content = db[value_id]['content']

    # target_tuple = target_content['para']
    # def find_item_by_key(key, db):
    #     involved_items = []
    #     for item in db:
    #         if key in item['content']['para']['keys'].values() and para_similarity(target_tuple, item['content']['para']) > 0.4:
    #             # involved_items.append(item['id'])
    #             item_data = {
    #                 "id": item['id'],
    #                 "para": item['content']['para'],
    #                 "src": item['content']['src']
    #             }
    #             involved_items.append(item_data)
    #     # 每个key，只保留和当前tuple相似度最大的唯一tuple
    #     best_item = max(involved_items, key=lambda item: para_similarity(target_tuple, item["para"])) if len(involved_items) > 0 else None
    #     return best_item
    
    # factors = formula.get_factor_keys()
    # print(factors)
    # involved_items_per_factor = {}
    # # 获取到所有包含factor的数据
    # for factor in factors:
    #     involved_items_per_factor[factor] = find_item_by_key(factor, db)

    # print(json.dumps(involved_items_per_factor, ensure_ascii=False, indent=4))

    # # formula对factors在公式中的值进行evaluate

    # result_item = find_item_by_key(formula.get_result_key(), db)
    # result_value = result_item["para"]["value"] if result_item else None # value可能为空
    # args = {factor: item["para"]["value"] for factor, item in involved_items_per_factor.items() if item } #  
    # formula_value = formula.evaluate(**args)
    # print(json.dumps(formula.get_ast_json_with_data(**args), ensure_ascii=False, indent=4))