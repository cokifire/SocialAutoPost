import logging
import subprocess
import os


def run(input_path: str, output_path: str):
    """
    参数:
    input_path (str): 输入图片文件路径或目录路径。
    output_path (str): 处理后输出文件目录路径。

    返回:
    返回处理后的文件路径。
    """

    # 检查是否有文件存在
    if os.path.exists(input_path):
        if os.path.isdir(input_path):  # 如果是目录，验证图片文件
            files = [f for f in os.listdir(input_path) if
                     os.path.splitext(f)[1].lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']]
            if not files:
                logging.info("No image files found in the input folder.")
                exit()
        else:
            # 验证是否图片文件
            if not os.path.splitext(input_path)[1].lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']:
                logging.info("The input file is not an image file.")
                exit()
        logging.info('wait patiently, removing watermark........')
    else:
        logging.info("fold or file no exist, pls check kindly, exit program")
        exit()

    command = [
        "powershell",
        "-Command",
        f"iopaint run --image={input_path} --mask=E:/Administrator/Pictures/rm-watermark/mask/mask.jpg --output={output_path} --model-dir=E:/models"
    ]

    # 执行命令
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')
        logging.info(result.stdout)
        return output_path
    except subprocess.CalledProcessError as e:
        logging.info(e.stderr)


if __name__ == '__main__':
    input_path = r'E:/Administrator/Pictures/rm-watermark/origin'
    output_path = r'E:/Administrator/Pictures/rm-watermark/temp'
    run(input_path, output_path)