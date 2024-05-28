# -*- coding: utf-8 -*-
from utils import *
from db_manager import DBManager
import numpy as np
openai.api_key = global_api_key

# 原测试用
# standard = {
#   "0": "行次",
#   "1": "负债合计",
#   "2": "固定资产报废损失",
#   "3": "持有待售资产",
#   "4": "其他非流动负债",
#   "5": "支付的各项税费",
#   "6": "管理费用",
#   "7": "外币财务报表折算差额",
#   "8": "应付债券",
#   "9": "研发费用",
#   "10": "一年内到期的非流动负债",
#   "11": "持有至到期投资重分类为可供出售金融资产损益",
#   "12": "存货的减少",
#   "13": "其他综合收益的税后净额",
#   "14": "实收资本（或股本）",
#   "15": "营业外支出",
#   "16": "其他应付款",
#   "17": "支付的其他与投资活动有关的现金",
#   "18": "吸收投资所收到的现金",
#   "19": "分配股利、利润或偿付利息所支付的现金",
#   "20": "递延所得税负债",
#   "21": "不能重分类进损益的其他综合收益",
#   "22": "综合收益总额",
#   "23": "应收账款",
#   "24": "营业外收入",
#   "25": "会企02表",
#   "26": "支付的其他与经营活动有关的现金",
#   "27": "衍生金融资产",
#   "28": "净利润",
#   "29": "稀释每股收益",
#   "30": "投资性房地产",
#   "31": "投资活动产生的现金流量净额",
#   "32": "应付账款",
#   "33": "收到的其他与经营活动有关的现金",
#   "34": "盈余公积",
#   "35": "短期借款",
#   "36": "资本公积",
#   "37": "其他流动资产",
#   "38": "长期股权投资",
#   "39": "筹资活动产生的现金流量净额",
#   "40": "非流动负债合计",
#   "41": "所有者权益合计",
#   "42": "2021-12-31",
#   "43": "固定资产折旧、油气资产折耗、生产性生物资产折旧",
#   "44": "货币资金",
#   "45": "现金流出小计",
#   "46": "递延收益",
#   "47": "非流动资产合计",
#   "48": "现金及现金等价物净增加情况",
#   "49": "净利润",
#   "50": "现金流量套期损益的有效部分",
#   "51": "权益法下不能转损益的其他综合收益",
#   "52": "经营性应付项目的增加",
#   "53": "利息费用",
#   "54": "持续经营净利润",
#   "55": "每股收益",
#   "56": "公允价值变动损失",
#   "57": "非流动负债",
#   "58": "非流动资产",
#   "59": "其他权益工具",
#   "60": "投资活动产生的现金流量",
#   "61": "其他",
#   "62": "未分配利润",
#   "63": "商誉",
#   "64": "终止经营净利润",
#   "65": "税金及附加",
#   "66": "油气资产",
#   "67": "长期借款",
#   "68": "现金的期末余额",
#   "69": "经营性应收项目的减少",
#   "70": "流动资产合计",
#   "71": "期末余额",
#   "72": "营业收入",
#   "73": "支付给职工以及为职工支付的现金",
#   "74": "经营活动产生的现金流量",
#   "75": "流动负债合计",
#   "76": "存货",
#   "77": "上期金额",
#   "78": "其他应收款",
#   "79": "取得借款收到的现金",
#   "80": "流动负债",
#   "81": "销售费用",
#   "82": "本年累计金额",
#   "83": "长期待摊费用",
#   "84": "其他综合收益",
#   "85": "财务费用",
#   "86": "持有至到期投资",
#   "87": "预收款项",
#   "88": "利息收入",
#   "89": "null",
#   "90": "现金的期初余额",
#   "91": "专项储备",
#   "92": "LS",
#   "93": "以公允价值计量且其变动计入当期损益的金融资产",
#   "94": "收到的其他与筹资活动有关的现金",
#   "95": "公允价值变动收益",
#   "96": "现金流入小计",
#   "97": "筹资活动产生的现金流量",
#   "98": "收到的税费返还",
#   "99": "优先股",
#   "100": "对联营企业和合营企业的投资收益",
#   "101": "其他非流动资产",
#   "102": "经营活动产生的现金流量净额",
#   "103": "其他流动负债",
#   "104": "一年内到期的非流动资产",
#   "105": "流动资产",
#   "106": "将重分类进损益的其他综合收益",
#   "107": "长期应收款",
#   "108": "资产总计",
#   "109": "无形资产摊销",
#   "110": "递延所得税负债增加",
#   "111": "现金等价物的期初余额",
#   "112": "应收票据",
#   "113": "现金及现金等价物的净增加额",
#   "114": "应交税费",
#   "115": "长期应付款",
#   "116": "会企01表",
#   "117": "其他收益",
#   "118": "预付款项",
#   "119": "长期待摊费用摊销",
#   "120": "购买商品、接受劳务支付的现金",
#   "121": "应付职工薪酬",
#   "122": "权益法下可转损益的其他综合收益",
#   "123": "可供出售金融资产公允价值变动损益",
#   "124": "购建固定资产、无形资产和其他长期资产所支付的现金",
#   "125": "重新计量设定受益计划变动额",
#   "126": "开发支出",
#   "127": "2023-05",
#   "128": "本期金额",
#   "129": "无形资产",
#   "130": "在建工程",
#   "131": "资产处置收益",
#   "132": "固定资产",
#   "133": "本年累计",
#   "134": "库存股",
#   "135": "递延所得税资产",
#   "136": "处理固定资产、无形资产和其他长期资产的损失",
#   "137": "递延所得税资产减少",
#   "138": "取得投资收益所收到的现金",
#   "139": "处置固定资产、无形资产和其他长期资产所收回的现金净额",
#   "140": "预计负债",
#   "141": "上年年末余额",
#   "142": "不涉及现金收支的投资和筹资活动",
#   "143": "衍生金融负债",
#   "144": "收到的其他与投资活动有关的现金",
#   "145": "投资收益",
#   "146": "支付的其他与筹资活动有关的现金",
#   "147": "持有待售负债",
#   "148": "2023-05-31",
#   "149": "基本每股收益",
#   "150": "债务转为资本",
#   "151": "生产性生物资产",
#   "152": "应付票据",
#   "153": "资产减值损失",
#   "154": "将净利润调节为经营活动现金流量",
#   "155": "负债和所有者权益总计",
#   "156": "所有者权益",
#   "157": "可供出售金融资产",
#   "158": "永续债",
#   "159": "投资损失",
#   "160": "收回投资所收到的现金",
#   "161": "偿还债务所支付的现金",
#   "162": "投资所支付的现金",
#   "163": "一年内到期的可转换公司债券",
#   "164": "以公允价值计量且其变动计入当期损益的金融负债",
#   "165": "营业成本",
#   "166": "融资租入固定资产",
#   "167": "处置子公司及其他营业单位收到的现金净额",
#   "168": "利润总额",
#   "169": "现金流量附表项目",
#   "170": "现金等价物的期末余额",
#   "171": "取得子公司及其他营业单位支付的现金净额",
#   "172": "营业利润",
#   "173": "所得税费用",
#   "174": "资产减值准备",
#   "175": "元",
#   "176": "销售商品、提供劳务收到的现金"
# }

# standard_keys = [value for value in standard.values()]

test_keys = {}
test_keys["LS"] = ['行次', '负债合计', '固定资产报废损失', '持有待售资产', '其他非流动负债', '支付的各项税费', '管理费用', '5．外币财务报表折算差额', '应付债券', '研发费用', '一年内到期的非流动负债', '3．持有至到期投资重分类为可供出售金融资产损益', '存货的减少', '五、其他综合收益的税后净额', '实收资本（或股本）', '减：营业外支出', '其他应付款', '支付的其他与投资活动有关的现金', '吸收投资所收到的现金', '分配股利、利润或偿付利息所支付的现金', '递延所得税负债', '（一）不能重分类进损益的其他综合收益', '六、综合收益总额', '应收账款', '加：营业外收入', '会企 02 表', '支付的其他与经营活动有关的现金', '衍生金融资产', '净利润', '（二）稀释每股收益', '投资性房地产', '投资活动产生的现金流量净额', '应付账款', '收到的其他与经营活动有关的现金', '盈余公积', '短期借款', '资本公积', '其他流动资产', '长期股权投资', '筹资活动产生的现金流量净额', '非流动负债合计', '所有者权益(或股东权益)合计', '二零二一年十二月三十一日', '固定资产折旧、油气资产折耗、生产性生物资产折旧', '货币资金', '现金流出小计', '递延收益', '非流动资产合计', '3、现金及现金等价物净增加情况', '四、净利润（净亏损以“－”号填列）', '4．现金 流量套期损益的有效部分', '2．权益法下不能转损益的其他综合收益', '经营性应付项目的增加', '其中：利息费用', '（一）持续经营净利润（净亏损以“-”号填列）', '七、每股收益：', '公允价值变动损失', '非流动负债：', '非流动资产：', '其他权益工具', '二、投资活动产生的现金流量', '其 他', '未分配利润', '商誉', '（二）终止经营净利润（净亏损以“-”号填列）', '税金及附加', '油气资产', '长期借款', '现金的期末余额', '经营性应收项目的减少', '流动资产合计', '期末余额', '一、营业收入', '支付给职工以及为职工支付的现金', '一、经营活动产生的现金流量', '流动负债合计', '存货', '上期金额', '其他应收款', '取得借款收到的现金', '流动负债：', '销售费用', '本年累计金额', '长期待摊费用', '其他综合收益', '财务费用', '持有至到期投资', '预收款项', '利息收入', 'null', '减：现金的期初余额', '专项储备', 'LS', '以公允价值计量且其变动计入当期损 益的金融资产', '收到的其他与筹资活动有关的现金', '公允价值变动收益（损失以“-”号填列）', '现金流入小计', '三、筹资活动产生的现金流量', '收到的税费返还', '其中：优先股', '其中：对联营企业和合营企业的投资收益', '其他非流动资产', '经营活动产生的现金流量净额', '其他流动负债', '一年内到期的非流动资产', '流动资产：', '（二）将重分类进损益的其他综合收益', '长期应收款', '资产总计', '无形资产摊销', '递延所得税负债增加', '减：现金等价物的期初余额', '应收票据', '现金及现金等价物的净增加额', '应交税费', '长期应付款', '会企01 表', '加：其他收益', '预付款项', '长期待摊费用摊销', '购买商品、接受劳务支付的现金', '应付职工薪酬', '1．权益法下可转损益的其他综合收益', '2．可供出售金融资产公允价值变动损益', '购建固定资产、无形资产和其他长期资产所支付的现金', '1．重新计量设定受益计划变动额', '开发支出', '2023-05', '本期金额', '无形资产', '在建工程', '资产处置收益（损失以“-”号填列）', '固定资产', '本年累计', '减：库存股', '递延所得税资产', '处理固定资产、无形资产和其他长期资产的损失', '递延所得税资产减少', '取得投资收益所收到的现金', '处置固定资产、无形资产和其他长期资产所收回的现金净额', ' 预计负债', '上年年末余额', '2、不涉及现金收支的投资和筹资活动', '衍生金融负债', '收到的其他与投资活动有关的现金', '投资收益（损失以“－”号填列）', '支付的其他与筹资活动有关的现金', '持有待售负债', '2023-05-31', '（一）基本每股收益', '债务转为资本', '生产性生物资产', '应付票据', '资产减值损失（损失以“-”号填列）', '1、将净利润调节为经营活动现金流量', '负债和所有者权益(或股东权益)总计', '所有者权益（或股东权益）：', '可供出售金融资产', '永续债', '投资损失', '收回投资所收到的现金', '偿还债务所支付的现金', '投资所支付的现金', '一年内到期的可转换公司债券', '以公允价值计量且其变动计入_x000D_ 当期损益的金融负债', '减：营业成本', '融资租入固定资产', '处置子公司及其他营业单位收到的现金净额', '三、利润总额（亏损总额以“－”号填列）', '现金流量附表项目', '加：现金等价物的期末余额', '取得子公司及其他营业单位支付的现 金净额', '二、营业利润（亏损以“－”号填列）', '减：所得税费用', '资产减值准备', '元', '销售商品、提供劳务收到的现金']

test_keys["YKY"] = ['商誉', '筹资活动现金流入小计', '预付款项', '投资性房地产', '六、综合收益总额', '三、利润总额（亏损总额以“-”号填列）', '负债合计', '一、经营活动产生的现金流量：', '流动负债合计', '1.权益法下在被投资单位以后将重分类进损益的其他综合收益中享有的份额', '经营活动产生的现金流量净额', '2021-02', '四、净利润（净亏损以“-”号填列）', '应交税费', '投资活动现金流入小计', '吸收投资收到的现金', '加：期初现金及现金等价物余额', '应收股利', '预收款项', '应付职工薪酬', '分配股利、利润或偿付利息支付的现金', '减：营业外支出', '短期借款', '支付其他与经营活动有关的现金', '投资支付的现金', '三、筹资活动产生的现金流量：', '应付债券', '会企01表', '处置子公司及其他营业单位收到的现金净额', '递延所得税资产', '2.可供出售金融资产公允价值变动损益', '4.现金流量套期损益的有效部分', '收到的税费返还', '资本公积', '会企03表', '应收票据', '其中：优先股', '长期股权投资', '未分配利润', '处置固定资产、无形资产和其他长期资产收回的现金净额', '支付其他与投资活动有关的现金', '非流动资产：', '非流动负债：', '一年内到期的非流动资产', '预计负债', '取得借款收到的现金', '生产性生物资产', '非流动资产合计', '取得子公司及其他营业单位支付的现金净额', '盈余公积', '二、投资活动产生的现金流量：', '长期借款', '其他非流动负债', '以公允价值计量且其变动计入当期损益的金融负债', '负债和所有者权益(或股东权益)总计', '其中：非流动资产处置损失', '五、现金及现金等价物净增加额', '取得投资收益收到的现金', '其他权益工具', '偿还债务支付的现金', '财务费用', '本月金额', '固定资产清理', '行次', '在建工程', '支付给职工以及为职工支付的现金', '油气资产', '税金及附加', '应付票据', '七、每股收益：', '递延所得税负债', '3.持有至到期投资重分类为可供出售金融资产损益', '长期应收款', '四、汇率变动对现金及现金等价物的影响', 'YKY', '收到其他与筹资活动有关的现金', '其他流动负债', '元', '（二）稀释每股收益', '年初余额', '资产减值损失', '货币资金', '（二）以后将重分类进损益的其他综合收益', '应收账款', '加：营业外收入', '长期应付款', '开发支出', '非流动负债合计', '所有者权益(或股东权益)合计', '其他非流动资产', '管理费用', '实收资本(或股本)', '投资活动现金流出小计', '5.外币财务报表折算差额', '（二）终止经营净利润（净亏损以“-”号填列）', '其中：非流动资产处置利得', '持有待售负债', '六、期末现金及现金等价物余额', '销售费用', '1.重新计量设定受益计划净负债或净资产的变动', '其他应付款', '筹资活动现金流出小计', '应付股利', '减：营业成本', '销售商品、提供劳务收到的现金', '投资收益（损失以“-”号填列）', '支付其他与筹资活动有关的现金', '收到其他与经营活动有关的现金', '会企02表', '递延收益', '（一）基本每股收益', '可供出售金融资产', '支付的各项税费', '减：库存股', '固定资产', '资产处置收益（损失以“-”号填列）', '长期待摊费用', '购建固定资产、无形资产和其他长期资产支付的现金', '购买商品、接受劳务支付的现金', '其中:对联营企业和合营企业的投资收益', '衍生金融负债', '持有待售资产', '2.权益法下在被投资单位不能重分类进损益的其他综合收益中享有的份额', '一年内到期的非流动负债', '经营活动现金流出小计', '衍生金融资产', '其他收益', '筹资活动产生的现金流量净额', '流动负债：', '减：所得税费用', '其他应收款', '（一）以后不能重分类进损益的其他综合收益', '持有至到期投资', '期末余额', '所有者权益(或股东权益)：', '加：公允价值变动收益（损失以“-”号填列）', '经营活动现金流入小计', '应收利息', '（一）持续经营净利润（净亏损以“-”号填列）', '存货', '永续债', '流动资产：', '其他综合收益', '一、营业收入', '五、其他综合收益的税后净额', '其他流动资产', '工程物资', '本年累计金额', '应付账款', '收回投资收到的现金', '以公允价值计量且其变动计入当期损益的金融资产', '无形资产', '专项应付款', '应付利息', '二、营业利润（亏损以“-”号填列）', '收到其他与投资活动有关的现金', '投资活动产生的现金流量净额', '资产总计', '流动资产合计']

# see keys part of DBManager
# class KeyManager:
#     file_path = "./files/key.json"
#     _data = {}
    
#     @staticmethod
#     def load():
#         try:
#             with open(KeyManager.file_path, 'r', encoding='utf-8') as file:
#                 KeyManager._data = json.load(file)
#         except FileNotFoundError:
#             KeyManager._data = {"standard": {}, "cur_index": 0}
#             KeyManager.save()

#     @staticmethod
#     def save():
#         with open(KeyManager.file_path, 'w', encoding='utf-8') as file:
#             json.dump(KeyManager._data, file, ensure_ascii=False, indent=4)
    
#     @staticmethod
#     def get_standard():
#         KeyManager.load()
#         return KeyManager._data["standard"]
    
#     @staticmethod
#     def get_standard_list():
#         KeyManager.load()
#         return list(KeyManager._data["standard"].values())

#     @staticmethod
#     def add_keys(keys: list):
#         KeyManager.load()
#         for i, key in enumerate(keys):
#             # 检查是否已存在
#             if key in KeyManager._data["standard"].values():
#                 continue
#             KeyManager._data["standard"][str(KeyManager._data["cur_index"] + i)] = key
#         KeyManager._data["cur_index"] += len(keys)
#         KeyManager.save()

#     @staticmethod
#     def remove_repeated_keys():
#         KeyManager.load()
#         '''去除数据库中重复的key'''
#         keys = list(KeyManager._data["standard"].values())
#         keys = list(set(keys))
#         KeyManager._data["standard"] = {str(i): key for i, key in enumerate(keys)}
#         KeyManager._data["cur_index"] = len(keys)
#         KeyManager.save()



def generate_embeddings(input_list):
    response = openai.Embedding.create(
                model="text-embedding-ada-002",
                input=input_list
            )
    if response and 'data' in response and len(response['data']):
        vectors = [item['embedding'] for item in response['data']]
        assert len(vectors) == len(input_list)
        return {input_list[i]: vectors[i] for i in range(len(input_list))}
    else:
        raise ValueError("No data returned")

def initialize_embeddings(keys, database_name):
    embeddings = {}
    embedding_path = "./files/embeddings.json" # 可以不同database共用
    if os.path.exists(embedding_path):
        with open(embedding_path, 'r', encoding='utf-8') as f:
            embeddings = json.load(f)

    # 汇总不在embeddings中的key，重新获取embedding
    new_keys = [key for key in keys + DBManager.get_standard_keys_list(database_name) if key not in embeddings and key != ""]
    if new_keys:
        new_embeddings = generate_embeddings(new_keys)
        embeddings.update(new_embeddings)
        # embeddings.update(get_embeddings(standard_keys))
        with open(embedding_path, 'w', encoding='utf-8') as f:
            json.dump(embeddings, f, ensure_ascii=False, indent=4)
    return embeddings

# ========== Standardization Start ==========
# { "keys": [ "new_str1", "new_str2", ... "new_strN" ] }
# prompt = """
# 你是一个优秀的文本处理AI，现在给你一个json格式的keys列表，请帮我处理每一个字符串，并返回一个格式如下的json对象：
# { "0": "new_str1", "1": "new_str2", ... "N": "new_strN"}
# 你需要遵守如下要求：
# 1. 去除位于开头或结尾的序号，如"1. "、"1、"、"（一）"、"（1）"等；
# 2. 日期格式改为类似yyyy-mm-dd，如果未知则不要补全，如yyyy、yyyy-mm、mm-dd等也可以；
# 3. 去除位于结尾的括号及其内部的内容，如"（以美元计）"、"（红色表示亏损）"等；
# 4. 去除空格、换行符、制表符等；
# 5. 去除位于结尾的冒号、逗号、句号等；
# """

# 只返回要修改的快很多，但会有一些错漏
# { "old_str_1": "new_str_1", "old_str_2": "new_str_2", ... "old_str_N": "new_str_N"}   ## GPT输入old可能出错？
prompt_standardization = """
你是一个优秀的文本处理AI，现在给你一个json格式的keys列表，请检查每一个字符串，并返回一个仅包含所有【需更改】字符串的json对象，格式如：
{ "index_1": "new_str_1", "index_2": "new_str_2", ... "index_N": "new_str_N"}

你需要遵守如下要求：
1. 去除位于开头或结尾的序号，如"1. "、"1、"、"（一）"、"（1）"等；
2. 日期格式改为类似yyyy-mm-dd，如果未知则不要补全，如yyyy、yyyy-mm、mm-dd等也可以；
3. 如果位于结尾的括号内容是一个备注，则删去，如"（以美元计）"、"（红色表示亏损）"等；如果括号内容影响核心含义，则保留，如"（或股东资产）"等；
4. 位于中间的括号内容不做处理；
5. 去除空格、换行符、制表符等；
6. 去除位于结尾的冒号、逗号、句号等；
7. 如果有"null"，保留不变。

注意不要改变原有字符串的顺序，不用包含未更改的字符串。
"""
# 返回字符串列表
def standardize_keys(keys) -> list:
    # 转换为以序号为key的字典
    d = {str(i): key for i, key in enumerate(keys)}

    # res = gpt4_api(prompt, [construct_user(f"{{keys: {keys}}}")], response_format = { "type": "json_object" })
    res = gpt4_api(prompt_standardization, [construct_user(str(d))], model="gpt-4o", response_format = { "type": "json_object" })
    # res = turbo_api(prompt, [construct_user(str(d))])
    print(res)
    # 解析
    res = json.loads(res)
    d.update(res)
    return list(d.values())
# ========== Standardization End ==========

# ========== GPT Grounding Start ==========
# prompt_grounding = \
# """你是一个优秀的表格处理助手。现在给你两个字符串列表（instances和standards），它们来自于相似但不同的表格，但绝大部分具有一一对应的关系。
# 现在需要你尝试将instances中的每个字符串grounding到standards的字符串。请你给我返回一个json文件，呈现grounding的结果，并额外给出不能成功grounding的字符串列表。
# 注意，不同的instance一般不会grounding到同一个standard。
# 返回的格式如：
# { 
#     "groundings": {
#         "instance1": "standard1",
#         "instance2": "standard2",
#         ...
#     },
#     "unmatched": ["instanceX", "instanceY", ...]
# }
# """

# def grounding_by_gpt(unclear, standard_left):
#     history = [construct_user(f"instances = {unclear}, standards = {standard_left}")]
#     res_str = gpt4_api(prompt_grounding, history, response_format = { "type": "json_object" })
#     print(res_str)
#     # 解析
#     res = json.loads(res_str)
#     groundings = res["groundings"]
#     unmatched = res["unmatched"]
#     return groundings, unmatched

# not used
# 1. 如果instance能成功grounding到standard，则在"groundings"中给出对应关系；
# 2. 如果instance无法grounding到任何standard，则将其加入"unmatched"中；
# 3. 不同的instance通常不会grounding到同一个standard。
# 输出序号以加速
prompt_grounding = \
"""你是一个优秀的表格处理助手。现在给你两个包含很多字符串的字典（instances和standards），它们来自于相似但不同的表格的文件名、行列标题或备注信息，其中许多具有一一对应的关系。
现在需要你尝试将instances中的每个字符串grounding到standards的字符串。请你给我返回一个json文件，用instance和standard的序号给出grounding的结果。对于不能成功grounding的，则用"-1"表示。
注意：
1. 对待数字串、日期等要严谨，如果你不能确定它们的含义，就不要grounding到一起；
2. 不同的instance一般不会grounding到同一个standard。
返回的格式如：
{ 
    "groundings": {
        "0": <standard_index_1>,
        "1": <standard_index_2>,
        ...
    }
}
"""

def grounding_by_gpt(unclear, standard_left):
    all_data = {}
    all_data["instances"] = {str(i): key for i, key in enumerate(unclear)}
    all_data["standards"] = {str(i): key for i, key in enumerate(standard_left)}
    # history = [construct_user(f"instances = {unclear}, standards = {standard_left}")]
    history = [construct_user(str(all_data))]
    res_str = gpt4_api(prompt_grounding, history, model="gpt-4o", response_format = { "type": "json_object" })
    print(res_str)
    # 解析
    groundings = {}
    unmatched = []
    try:
        res = json.loads(res_str)
        for k, v in res["groundings"].items():
            k, v = int(k), int(v)
            if -1 <= v < len(standard_left) and 0 <= k < len(unclear):
                if v != -1:
                    groundings[unclear[int(k)]] = standard_left[int(v)]
                else:
                    unmatched.append(unclear[int(k)])
    except Exception as e:
        print("grounding by gpt failed: ", e)
    return groundings, unmatched

# ========== GPT Grounding End ==========

def filter_by_similarity(embeddings, keys, database_name):
    same_count = 0
    # 对每个new key，在standard中找到最相似的key
    groundings = {}
    unclear = []
    standard_left = DBManager.get_standard_keys_list(database_name).copy()

    for key0 in keys:
        embed0 = embeddings[key0]

        similarities = []
        for standard_key in DBManager.get_standard_keys_list(database_name):
            standard_embed = embeddings[standard_key]
            similarity = np.dot(embed0, standard_embed)
            similarities.append((standard_key, similarity))
        similarities = sorted(similarities, key=lambda x: -x[1])
        
        if similarities[0][1] > 0.98:
            # print("Almost the same:", similarities[0])
            same_count += 1
            if similarities[0][0] in standard_left:
                standard_left.remove(similarities[0][0])
            else:
                to_log_file("fill", "WARNING: " + similarities[0][0] + " appears twice as most similar key")
            # del standard_left[similarities[0][0]]
            groundings[key0] = similarities[0][0]
        else:
            # print("[new  key]:", key0)
            # print("[standard]", similarities[:3], "\n")
            to_log_file("fill", "[new  key]: " + key0)
            to_log_file("fill", "[standard]: " + str(similarities[:3]) + "\n")
            unclear.append(key0)

    print("same / total:", same_count, "/", len(keys))
    to_log_file("fill", "same / total: " + str(same_count) + "/" + str(len(keys)))
    to_log_file("fill", "unclear: " + str(unclear))
    to_log_file("fill", "standard_left: " + str(standard_left))
    return groundings, unclear, standard_left


# 对外接口
def grounding(keys: list, database_name):
    '''
    对输入的keys进行grounding，返回key -> standard_key的映射
    '''
    start_time = time.time()
    # 初始化embedding
    embeddings = initialize_embeddings(keys, database_name)
    start_time = log_step_time(start_time, "initialize embeddings", "fill")

    all_groundings = {key: key for key in keys} # 初始化，默认 key -> key
    if len(DBManager.get_standard_keys_list(database_name)) > 0:
        # 过滤相似度极高的
        groundings1, unclear, standard_left = filter_by_similarity(embeddings, keys, database_name)
        
        all_groundings.update(groundings1)
        start_time = log_step_time(start_time, "filter by similarity", "fill")
        
        if len(unclear) > 0:
            # 用GPT对剩下的做grounding
            groundings2, unmatched = grounding_by_gpt(unclear, standard_left)
            to_log_file("fill", "groundings:\n" + str(groundings2))
            to_log_file("fill", "unmatched:\n" + str(unmatched))
            to_log_file("fill", "lenth of groundings2: " + str(len(groundings2)) + ", lenth of unmatched: " + str(len(unmatched)))
            start_time = log_step_time(start_time, "grounding by gpt", "fill")
            all_groundings.update(groundings2)
        else:
            unmatched = []
    else:
        unmatched = keys
        to_log_file("fill", "首次grounding，无standard keys")

    # 标准化未能grounding的（初始化时用于标准化所有keys）
    standardized_unmatched = standardize_keys(unmatched) # 返回列表
    for i in range(len(unmatched)):
        all_groundings[unmatched[i]] = standardized_unmatched[i]
    DBManager.add_keys(database_name, standardized_unmatched)
    to_log_file("fill", "FINAL groundings:\n" + str(all_groundings))
    start_time = log_step_time(start_time, "standardize unmatched", "fill")

    return all_groundings


if __name__ == "__main__":

    # keys_new = ["1.权益法下在被投资单位以后将重分类进损益的其他综合收益中享有的份额", "2.权益法下在被投资单位不能重分类进损益的其他综合收益中享有的份额", "2021-02", "会企03表", "其中：非流动资产处置损失", "本月金额", "其中：非流动资产处置利得", "YKY"]
    # standardize_keys(keys_new)

    database_name = "test"
    # groundings = grounding(test_keys["LS"], database_name)
    # print("LS groundings:\n", groundings)

    # groundings = grounding(test_keys["YKY"], database_name)
    # print("YKY groundings:\n", groundings)
    
    DBManager.remove_repeated_keys(database_name)
    