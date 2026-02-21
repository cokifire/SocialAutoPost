import subprocess
import os.path
from datetime import datetime

from termcolor import colored


def reverse_and_merge_video(input_video_path):
    """
    倒放视频并与原视频合并。

    Args:
        input_video_path: 输入视频文件的路径。
    """
    # 1. 生成倒放视频的文件名
    merged_video_path = r"E:\Administrator\Pictures\rm-watermark\output\output_merged.mp4"  # 倒放合成后输出的文件
    temp_reversed_video_path = r"E:\Administrator\Pictures\rm-watermark\output\temp_video.mp4"  # 创建临时文件名，避免与输出文件名冲突
    logo_path = "E:\\Administrator\\OneDrive\\文档\\vanvank-logo.png"        # 替换为你的 logo 图片文件
    audio = r'E:\Administrator\Pictures\rm-watermark\output\music.mp3'
    # 生成时间戳文件名
    timestamp = datetime.now().strftime('%Y%m%d-%H%M')
    output_file = rf'E:\Administrator\Pictures\rm-watermark\output\output{timestamp}.mp4'

    # 2. 使用 ffmpeg 倒放视频
    print(colored('Ffmpeg: ', 'green', 'on_grey'), f"正在倒放视频: {input_video_path} ...")
    reverse_command = [
        r'D:\ffmpeg-full_build\bin\ffmpeg',
        "-y",  # 添加 -y 参数，允许覆盖已存在的文件
        "-i", input_video_path, "-an",  # 忽略 input_video_path 的音频流
        "-vf", "reverse",  # 使用 reverse 视频滤镜进行倒放
        temp_reversed_video_path  # 输出到临时文件
    ]
    try:
        subprocess.run(reverse_command, check=True, capture_output=True)
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"视频倒放完成，保存为: {temp_reversed_video_path}")
    except subprocess.CalledProcessError as e:
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"倒放视频失败! 错误信息: {e.stderr.decode()}")
        return False

    # 3. 使用 ffmpeg 合并原视频和倒放视频
    print(colored('Ffmpeg: ', 'green', 'on_grey'), f"正在合并视频: {input_video_path[-15:]} 和 {temp_reversed_video_path[-14:]} ...")
    merge_command = [
        r'D:\ffmpeg-full_build\bin\ffmpeg',
        "-y",  # 添加 -y 参数，允许覆盖已存在的文件
        "-i", input_video_path, "-an",  # 忽略 input_video_path 的音频流
        "-i", temp_reversed_video_path, "-an", # 忽略 temp_reversed_video_path 的音频流
        "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]",  # 视频输入 [0:v][1:v]
        "-map", "[v]",  # 仅映射输出视频流
        "-c:v", "libx264",  # 指定使用 libx264 编码器，不可使用"-c:v","copy"参数，会出错，可能原视频和倒放的视频编码格式不同
        "-crf", "18",      # 设置 CRF 值为 18 (更高质量)，值越低，品质越高
        merged_video_path  # 输出到最终文件
    ]

    try:
        subprocess.run(merge_command, check=True, capture_output=True)
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"视频合并完成，保存为: {merged_video_path}")
    except subprocess.CalledProcessError as e:
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"合并视频失败! 错误信息: {e.stderr.decode()}")
        return False

    # 5. 合成logo及音频
    command = [
        r'D:\ffmpeg-full_build\bin\ffmpeg',
        "-y",  # 添加 -y 参数，允许覆盖已存在的文件
        '-i', merged_video_path,
        '-i', logo_path,
        '-i', audio,  # 新增音频输入
        '-filter_complex', "[1:v]scale=150:-1[logo];[0:v][logo]overlay=x=main_w-overlay_w-10:y=10[vlogo]",
        '-map', "[vlogo]",  # 使用处理后的视频流
        '-map', '2:a',  # 新增音频流映射，来自输入索引 2
        '-shortest',  # 裁剪音频，使其与视频时长一致
        '-codec:v', 'libx264',
        '-codec:a', 'aac',
        "-crf", "18",  # 设置 CRF 值为 18 (更高质量)，值越低，品质越高
        output_file
    ]

    try:
        subprocess.run(command, check=True, capture_output=True, text=True) # 返回 subprocess.CompletedProcess 对象，并不是视频的路径
        print(colored('Ffmpeg: ', 'green', 'on_grey'), "Logo 嵌入成功！输出视频保存到:", output_file)
        # 清理临时合成视频文件
        os.remove(input_video_path)
        os.remove(temp_reversed_video_path)
        os.remove(merged_video_path)
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"已删除临时文件: <{input_video_path}><{temp_reversed_video_path}><{merged_video_path}>")
        return output_file
    except subprocess.CalledProcessError as e:
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"ffmpeg 命令执行失败，返回码: {e.returncode}")
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"错误输出:\n{e.stderr}")
        return False # 返回异常对象，便于错误处理
    except FileNotFoundError:
        print(colored('Ffmpeg: ', 'green', 'on_grey'), "错误: ffmpeg 命令未找到，请确保 ffmpeg 已安装并添加到系统 PATH 环境变量。")
        return False  # 返回异常类型，便于判断


# 使用示例
if __name__ == "__main__":
    input_video = r"E:\Administrator\Pictures\rm-watermark\output\output.mp4"  # 替换为你的输入视频文件

    # 确保输入视频文件和 logo 图片文件存在
    if not os.path.exists(input_video):
        print(colored('Ffmpeg: ', 'green', 'on_grey'), f"错误: 输入视频文件 '{input_video}' 不存在！")

    else:
        result = reverse_and_merge_video(input_video)
        if isinstance(result, subprocess.CalledProcessError):
            print(colored('Ffmpeg: ', 'green', 'on_grey'), "视频logo嵌入过程出现错误，请检查错误信息。")
        elif isinstance(result, FileNotFoundError):
            print(colored('Ffmpeg: ', 'green', 'on_grey'), "请检查 ffmpeg 是否正确安装。")
        elif result: # result 如果是 CompletedProcess 对象，则表示成功
            print(colored('Ffmpeg: ', 'green', 'on_grey'), "视频logo嵌入完成。")