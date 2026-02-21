"""
Find the API endpoint below corresponding to your desired function in the app. Copy the code snippet,
replacing the placeholder values with your own input data. If this is a private Space,
you may need to pass your Hugging Face token as well (read more).
Or use the API Recorder to automatically generate your API requests.
"""

from gradio_client import Client
import configparser

# 读取配置文件
config = configparser.ConfigParser()
config.read('config.ini', encoding='utf-8')
hf_token=config['API_KEYS']['huggingface_API_KEY']

def generate_image(content):
	# 调用FLUX Prompt Generator
	'''
	Accepts 8 parameters:
		output str Required
		The input value that is provided in the "Generated Prompt / Input Text" Textbox component.
		happy_talk bool Default: True
		The input value that is provided in the "Happy Talk" Checkbox component.
		compress bool Default: True
		The input value that is provided in the "Compress" Checkbox component.
		compression_level Literal['soft', 'medium', 'hard'] Default: "hard"
		The input value that is provided in the "Compression Level" Dropdown component.
		custom_base_prompt str Required
		The input value that is provided in the "Custom Base Prompt" Textbox component.
		provider Literal['Hugging Face', 'SambaNova', 'OpenAI', 'Anthropic'] Default: "SambaNova"
		The input value that is provided in the "LLM Provider" Dropdown component.
		api_key str Required
		The input value that is provided in the "API Key" Textbox component.
		model Literal['Meta-Llama-3.1-70B-Instruct', 'Meta-Llama-3.1-405B-Instruct', 'Meta-Llama-3.1-8B-Instruct'] Default: "Meta-Llama-3.1-70B-Instruct"
		The input value that is provided in the "Model" Dropdown component.
	Returns tuple of 2 elements
		[0] str
		The output value that appears in the "Generated Text" Textbox component.
		[1] Literal['happy', 'simple', 'poster', 'only_objects', 'no_figure', 'landscape', 'fantasy']
		The output value that appears in the "Prompt Type" Dropdown component.
	'''

	client = Client("gokaygokay/FLUX-Prompt-Generator")
	prompt = client.predict(
		output=content,
		happy_talk=True,
		compress=True,
		compression_level="hard",
		custom_base_prompt="realism, no text, no people, High quality for more details",
		provider="SambaNova",
		api_key="poster",
		model="Meta-Llama-3.1-70B-Instruct",
		api_name="/generate_text"
	)
	print(prompt)

	# 调用flux模型生成图片
	client = Client("black-forest-labs/FLUX.1-dev", hf_token=hf_token)
	result = client.predict(
			prompt=prompt,
			seed=0,
			randomize_seed=True,
			width=768,
			height=1024,
			guidance_scale=3.5,
			num_inference_steps=28,
			api_name="/infer"
	)
	image_path = result[0].replace("\\", "/")
	print(image_path, result[1])
	return image_path
