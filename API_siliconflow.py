import time

import requests
import configparser



# 读取配置文件

config = configparser.ConfigParser()

config.read('config.ini')

siliconflow_api_key = config.get('API', 'siliconflow_api_key')


url = "https://api.siliconflow.cn/v1/video/submit"

payload = {
    "model": "Lightricks/LTX-Video",
    "prompt": "a girl with light skin and big eyes, is studying in desert, the len focus on the face, nature, realism",
    "image": '',
    "seed": 0
}
headers = {
    "Authorization": f"Bearer {siliconflow_api_key}",
    "Content-Type": "application/json"
}

response = requests.request("POST", url, json=payload, headers=headers)

print(response.text)

time.sleep(10)
url2 = "https://api.siliconflow.cn/v1/video/status"

response2 = requests.request("POST", url2, json=response.json(), headers=headers)

print(response2.text)