"""
Find the API endpoint below corresponding to your desired function in the app. Copy the code snippet,
replacing the placeholder values with your own input data. If this is a private Space,
you may need to pass your Hugging Face token as well (read more).
Or use the API Recorder to automatically generate your API requests.
"""

from gradio_client import Client
import configparser
import base64

# 读取配置文件
config = configparser.ConfigParser()
config.read('config.ini', encoding='utf-8')
hf_token=config['API_KEYS']['huggingface_API_KEY']


def generate_animation(image):
    # 将图片转换为Base64
    with open(image, "rb") as image_file:
        base64_data = base64.b64encode(image_file.read()).decode('utf-8')
    # 确保 base64_data 是有效的 base64 编码字符串，并且加上前缀
    # 这个地方卡了我两天，直接提交本地文件路径给gradio，会自动在路径上加入Linux文件前缀，导致路径错误
    # 直接使用base64转换的数据又没有这个前缀，也会报错。谢谢chatgpt帮我解决了这个问题
    if not base64_data.startswith("data:image/webp;base64,"):
        base64_data = "data:image/webp;base64," + base64_data

    image_data = {
        "url": base64_data,  # 这里传递 base64 编码的图片数据
        "mime_type": "image/webp",  # 如果是 webp 格式，传递正确的 MIME 类型
        "is_stream": False,
        "meta": {}  # 可以添加额外的元数据，如果需要
    }

    client = Client("fffiloni/DimensionX", hf_token=hf_token)
    # api_info = client.view_api()
    # print(api_info) # 查看api port信息
    '''
     - predict(image_path, prompt, orbit_type, api_name="/infer") -> video_output
        Parameters:
         - [Image] image_path: Dict(
         path: str | None (Path to a local file), 
         url: str | None (Publicly available url or base64 encoded image), 
         size: int | None (Size of image in bytes), 
         orig_name: str | None (Original filename), 
         mime_type: str | None (mime type of image), 
         is_stream: bool (Can always be set to False), 
         meta: Dict()
         ) (required)  (For input, either path or url must be provided. For output, path is always provided.) 
         - [Textbox] prompt: str (required)  
         - [Radio] orbit_type: Literal['Left', 'Up'] (not required, defaults to:   Left)  
        Returns:
         - [Video] video_output: Dict(video: filepath, subtitles: filepath | None) 
    '''
    result = client.predict(
        image_path= image_data,
        prompt='High quality,ultra realistic detail and breath-taking movie-like camera shot',
        orbit_type="Up", # 默认是Left,但是效果不好，很多地方画面模糊变形。所以改为Up
        api_name="/infer"
    )
    try:
        if 'video' in result:
            result = result.get('video').replace("\\", "/")
        print(result)
        return result
    except Exception as e:
        print(e)




