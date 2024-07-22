from datetime import datetime
from wsgiref.handlers import format_date_time
from time import mktime
import hashlib
import base64
import hmac
from urllib.parse import urlencode
import json
import requests
import urllib

# '''
# 1、通用文字识别,图像数据base64编码后大小不得超过10M
# 2、appid、apiSecret、apiKey请到讯飞开放平台控制台获取并填写到此demo中
# 3、支持中英文,支持手写和印刷文字。
# 4、在倾斜文字上效果有提升，同时支持部分生僻字的识别
# '''

# APPId = "51f78f5d"  # 控制台获取
# APISecret = "REMOVED_SECRET"  # 控制台获取
# APIKey = "REMOVED_SECRET"  # 控制台获取

# def ocr_api(pic_path, return_pos=False):

#     with open(pic_path, "rb") as f:
#         imageBytes = f.read()

#     class AssembleHeaderException(Exception):
#         def __init__(self, msg):
#             self.message = msg


#     class Url:
#         def __init__(self, host, path, schema):
#             self.host = host
#             self.path = path
#             self.schema = schema
#             pass

#     def parse_url(requset_url):
#         stidx = requset_url.index("://")
#         host = requset_url[stidx + 3:]
#         schema = requset_url[:stidx + 3]
#         edidx = host.index("/")
#         if edidx <= 0:
#             raise AssembleHeaderException("invalid request url:" + requset_url)
#         path = host[edidx:]
#         host = host[:edidx]
#         u = Url(host, path, schema)
#         return u


#     # build websocket auth request url
#     def assemble_ws_auth_url(requset_url, method="POST", api_key="", api_secret=""):
#         u = parse_url(requset_url)
#         host = u.host
#         path = u.path
#         now = datetime.now()
#         date = format_date_time(mktime(now.timetuple()))
#         # print(date)
#         # date = "Thu, 12 Dec 2019 01:57:27 GMT"
#         signature_origin = "host: {}\ndate: {}\n{} {} HTTP/1.1".format(host, date, method, path)
#         # print(signature_origin)
#         signature_sha = hmac.new(api_secret.encode('utf-8'), signature_origin.encode('utf-8'),
#                                 digestmod=hashlib.sha256).digest()
#         signature_sha = base64.b64encode(signature_sha).decode(encoding='utf-8')
#         authorization_origin = "api_key=\"%s\", algorithm=\"%s\", headers=\"%s\", signature=\"%s\"" % (
#             api_key, "hmac-sha256", "host date request-line", signature_sha)
#         authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
#         # print(authorization_origin)
#         values = {
#             "host": host,
#             "date": date,
#             "authorization": authorization
#         }

#         return requset_url + "?" + urlencode(values)


#     url = 'https://api.xf-yun.com/v1/private/sf8e6aca1'

#     body = {
#         "header": {
#             "app_id": APPId,
#             "status": 3
#         },
#         "parameter": {
#             "sf8e6aca1": {
#                 "category": "ch_en_public_cloud",
#                 "result": {
#                     "encoding": "utf8",
#                     "compress": "raw",
#                     "format": "json"
#                 }
#             }
#         },
#         "payload": {
#             "sf8e6aca1_data_1": {
#                 "encoding": "jpg",
#                 "image": str(base64.b64encode(imageBytes), 'UTF-8'),
#                 "status": 3
#             }
#         }
#     }

#     request_url = assemble_ws_auth_url(url, "POST", APIKey, APISecret)

#     headers = {'content-type': "application/json", 'host': 'api.xf-yun.com', 'app_id': APPId}
#     # print(request_url)
#     response = requests.post(request_url, data=json.dumps(body), headers=headers)
#     # print(response)
#     # print(response.content)

#     # print("resp=>" + response.content.decode())
#     tempResult = json.loads(response.content.decode())
#     if tempResult['header']['code'] != 0:
#         print("error: " + str(tempResult))
#         return None
#     finalResult = base64.b64decode(tempResult['payload']['result']['text']).decode()
#     finalResult = finalResult.replace(" ", "").replace("\n", "").replace("\t", "").strip()
#     # print("text字段Base64解码后=>" + finalResult)
#     finalResult = json.loads(finalResult)
#     # print(finalResult)

#     text = ""
#     text_pos = []
#     text_pos_full = []
#     pages = finalResult["pages"]
#     for page in pages:
#         lines = page["lines"] if "lines" in page.keys() else []
#         for line in lines:
#             words = line["words"] if "words" in line.keys() else []
#             line_text = ""
#             for word in words:
#                 content = word["content"] if "content" in word.keys() else ""
#                 line_text += content + " "
#                 if return_pos:
#                     coord = "|".join([str(item['x']) + "," + str(item['y']) for item in word['coord']])
#                     line_text += coord + " "
#                 text_pos.append([content, word['coord'][0]['x'],word['coord'][1]['x'], word['coord'][0]['y'], word['coord'][3]['y']])
#                 text_pos_full.append([content, word['coord'][0]['x'],word['coord'][0]['y'], word['coord'][1]['x'], word['coord'][1]['y'],word['coord'][2]['x'],word['coord'][2]['y'],word['coord'][3]['x'],word['coord'][3]['y']])
#             if line_text != "":
#                 text += line_text
#                 text += "\n"
#     # print(text)
#     return text_pos, text_pos_full


# baidu

API_KEY = "REMOVED_SECRET"
SECRET_KEY = "REMOVED_SECRET"

def get_file_content_as_base64(path, urlencoded=False):
    """
    获取文件base64编码
    :param path: 文件路径
    :param urlencoded: 是否对结果进行urlencoded 
    :return: base64编码信息
    """
    with open(path, "rb") as f:
        content = base64.b64encode(f.read()).decode("utf8")
        if urlencoded:
            content = urllib.parse.quote_plus(content)
    return content

def ocr_api(imgPath, return_pos=False):
        
    url = "https://aip.baidubce.com/rest/2.0/ocr/v1/general?access_token=" + get_access_token()
    
    base64 = get_file_content_as_base64(imgPath,True)
    print("base64", base64[:200])
    payload=f'image={base64}&detect_direction=false&vertexes_location=false&paragraph=false&probability=false&char_probability=false'
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json'
    }
    
    response = requests.request("POST", url, headers=headers, data=payload)
    
    # print(response.text)
    finalResult = json.loads(response.text)

    text_pos = []
    text_pos_full = []
    for word in finalResult['words_result']:
        content = word['words']
        pos = word['location']
        if return_pos:
            coord = "|".join([str(item['x']) + "," + str(item['y']) for item in word['coord']])
            line_text += coord + " "
        text_pos.append([content, pos['left'], pos['left'] + pos['width'], pos['top'], pos['top']+pos['height']])
        text_pos_full.append([
            content, 
            pos['left'], pos['top'], 
            pos['left'], pos['top']+pos['height'], 
            pos['left'] + pos['width'], pos['top'],
            pos['left'] + pos['width'], pos['top']+pos['height'], 
        ])
    # print(text)
    # print(text_pos)
    return text_pos, text_pos_full
    

def get_access_token():
    """
    使用 AK，SK 生成鉴权签名（Access Token）
    :return: access_token，或是None(如果错误)
    """
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {"grant_type": "client_credentials", "client_id": API_KEY, "client_secret": SECRET_KEY}
    return str(requests.post(url, params=params).json().get("access_token"))

if __name__ == "__main__":
    ocr_api("./tmp/0.png")