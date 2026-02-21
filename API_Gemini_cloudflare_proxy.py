# 本项目是通过https://github.com/PublicAffairs/openai-gemini项目部署到cloudflare的worker工作流代理
# Gemini的访问，以绕开Gemini对中国区的访问限制。
import logging

import requests
import base64
from API_FLUX import config
            # 读取配置文件
import configparser
config = configparser.ConfigParser()
config.read('config.ini', encoding='utf-8')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
Gemini_api_key = config['Gemini_api_key']

def generate_post_text(text):
    response = requests.post(
        "https://gemini.cokifire.dpdns.org/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {Gemini_api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gemini-2.0-flash-exp",
            "messages": [{"role": "user",
                          "content":
                           f"""
                           I want you to act as a social media influencer. 
                           engage with followers in order to increase brand awareness and promote products.
                           no more than 230 characters in English, avoids Chinese characters.
                           Converting non-metric units to metric units, don't'mention the conversion.
                           Do not mention any person or company name.
                           Style Requirements: Heartwarming, Use warm, gentle language to create a comfortable 
                           and inviting atmosphere. Possesses the style of an interior design professional.
                           Include interactive questions in the post.
                           Add relevant social media hashtags, 
                           based on blow text：{text}
                            """
                           }]
        }
    )
    if response.status_code == 200:
        content = response.json()["choices"][0]["message"]["content"]
        logging.info(content)
        return content
    else:
        logging.info(f"Error: {response.status_code} - {response.text}")  # 打印详细错误信息
        return None


def generate_post_text_cn(text):
    response = requests.post(
        "https://gemini.cokifire.dpdns.org/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {Gemini_api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gemini-2.0-flash-exp",
            "messages": [{"role": "user",
                          "content":
                              "生成一篇社交媒体post，不超过200字：吸引眼球的标题，"
                              "风格要求：语言温暖、柔和，营造出舒适、惬意的氛围，兼备室内装饰行业专业性。"
                              "非公制单位转为公制单位，不要提及该转换事项, 不要提及任何人及单位名称。"
                              "其他要求：文案中可以加入一些互动性的问题"
                             f"请在文案中加入适合社交媒体的话题标签。根据以下内容：{text}"
                          }]
        }
    )
    if response.status_code == 200:
        content = response.json()["choices"][0]["message"]["content"]
        logging.info(content)
        return content
    else:
        logging.error(f"Error: {response.status_code} - {response.text}")  # 打印详细错误信息
        return None

# 生成tianpuyue.cn的音乐prompt
def generate_music_prompt(image_path):
    """
    上传图片和文本到大模型 API.

    Returns:
        API 返回的内容 (如果成功) 或 "Error" (如果失败).
    """

    try:
        with open(image_path, "rb") as image_file:
            # 读取图片文件为二进制数据
            image_data = image_file.read()
            # 将二进制数据编码为 Base64 字符串
            base64_image = base64.b64encode(image_data).decode('utf-8')

        # 构建请求的 JSON payload
        payload = {
            "model": "gemini-2.0-flash-exp",  # 确保模型支持图片输入
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Create a piece of background music prompt suitable for the image， "
                                                 "The response should be no more than 100 words and must be in simplified Chinese,"
                                                 "Don't start your reply with this kind of sentence: '适合这个房间的背景音乐'， '应该'，'建议'"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"  # 使用 data URI 格式，假设图片是 JPEG，你需要根据实际图片类型调整 MIME type
                            }
                        }
                    ]
                }
            ]
        }

        response = requests.post(
            "https://gemini.cokifire.dpdns.org/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {Gemini_api_key}",
                "Content-Type": "application/json"
            },
            json=payload
        )

        if response.status_code == 200:
            content = response.json()["choices"][0]["message"]["content"]
            logging.info(content)
            return f'{content}'
        else:
            logging.info(f"Error: {response.status_code} - {response.text}") # 打印详细错误信息
            return None

    except FileNotFoundError:
        logging.error(f"Error: 图片文件未找到: {image_path}")
        return None
    except Exception as e:
        logging.error(f"Error: 发生异常: {e}")
        return None


def generate_video_prompt(image_path):
    """
    上传图片和文本到大模型 API.

    Returns:
        API 返回的内容 (如果成功) 或 "Error" (如果失败).
    """

    try:
        with open(image_path, "rb") as image_file:
            # 读取图片文件为二进制数据
            image_data = image_file.read()
            # 将二进制数据编码为 Base64 字符串
            base64_image = base64.b64encode(image_data).decode('utf-8')

        # 构建请求的 JSON payload
        payload = {
            "model": "gemini-2.0-flash-exp",  # 确保模型支持图片输入
            "messages": [
                {
                    "role": "professional movie director",
                    "content": [
                        {"type": "text", "text": "Create a piece of video generation prompt base on the image， "
                                                 "The response should be no more than 100 words,"
                                                 "get straight to the prompt, don't start with unnecessary things like, 'here is'"
                                                "just return the raw content, must not include any type of markdown or formatting in the response, never use a title."},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpg;base64,{base64_image}"
                                # 使用 data URI 格式，假设图片是 JPEG，你需要根据实际图片类型调整 MIME type
                            }
                        }
                    ]
                }
            ]
        }

        response = requests.post(
            "https://gemini.cokifire.dpdns.org/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {Gemini_api_key}",
                "Content-Type": "application/json"
            },
            json=payload
        )

        if response.status_code == 200:
            content = response.json()["choices"][0]["message"]["content"]
            logging.info(content)
            return f'{content}'
        else:
            logging.info(f"Error: {response.status_code} - {response.text}")  # 打印详细错误信息
            return None

    except FileNotFoundError:
        logging.error(f"Error: 图片文件未找到: {image_path}")
        return None
    except Exception as e:
        logging.error(f"Error: 发生异常: {e}")
        return None


if __name__ == "__main__":
    demo = '''20坪的新成屋，在設計師的巧手之下，完美融合了屋主對現代鄉村風的嚮往與對生活機能的實際需求。屋主希望居住空間擁有豐富的自然採光，並已精選了心儀的家具，同時擁有充足的收納空間，以滿足一家四口的日常所需。設計師巧妙地運用特殊塗料、拾木與木百葉，成功地為空間注入了獨特的風格與溫馨的氛圍。

 踏入玄關，首先映入眼簾的是一道精緻的拉折門，它不僅巧妙地劃分了空間，也確保了居住者的隱私。玄關處的收納機能設計完善，足以容納一家四口的鞋履。天花板的弧形造型，搭配著柔和的間接照明，營造出溫暖舒適的歸家感受。

 公領域的客廳與餐廚空間採開放式設計，讓空間感更為寬敞明亮。客廳以溫潤的粉色調為主軸，凸顯了屋主精心挑選的特色家具。餐廚區域的L型廚具，充分滿足了屋主的烹飪需求，而與餐桌相鄰的設計，則創造了便捷的出餐動線。餐邊櫃與展示櫃的弧形設計，兼顧了收納與展示的功能。餐廚區域的地坪材質也別具巧思，六角磚與木地板的巧妙拼接，自然地界定了空間。
臥室空間延續了公領域的溫潤色調，月亮造型的吊燈為空間增添了活潑的氣息。弧形天花板與木質百葉的搭配，營造出溫馨舒適的睡眠環境，讓居住者在充滿鄉村風情的氛圍中，享受一夜好眠。'''

    result = generate_video_prompt(r'H:\wx_articles\如此自然的坐便🚽与淋浴🚿环境🙀简直就是我的梦中情墅🏡是不是你的LifeStyle呢？\img_1.jpg')