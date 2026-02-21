import logging
import os
import pytz
from dateutil import parser
from time import time
from DrissionPage import ChromiumPage
from DrissionPage.common import Settings
import remove_watermark

# 初始化浏览器
Settings.raise_when_ele_not_found = False


def get_video(image):
    url = 'https://jimeng.jianying.com/ai-tool/video/generate'
    page = ChromiumPage().new_tab()
    page.get(url)


    # === 0. 等待页面加载完成，检测登录状态 ===
    page.wait.load_start()
    if page.wait.url_change('https://jimeng.jianying.com/ai-tool/home'):
        page.ele('#SiderMenuLogin', timeout=20).click()
        page.wait.load_start()
        page.ele('text=同意').click()
        input('pls scan the Qr')

    # 关闭充值弹窗

    # === 1. 上传图片 ===
    page.set.upload_files(image)
    page.ele('@@class:label@@text()=首帧'
             ).click()
    page.wait.upload_paths_inputted()
    print('upload image complete')

    # === 2. 输入Prompt ===
    page.ele('tag=textarea@class:lv-textarea', timeout=3
             ).input('这是一张室内场景的照片。把镜头往前推进，同时转动镜头以从不同角度展示场景'
                     )  # 输入你的提示词
    page.wait.load_start()
    print('Prompt input complete')

    # === 3. 点击生成按钮 ===
    if page.ele('tag=button@class:lv-btn lv-btn-primary').wait.clickable(timeout=30):
        page.ele('tag=button@class:lv-btn lv-btn-primary').click()
    else:
        # 如果没有找到按钮，则查找包含"Generate"文本的元素
        input('pls check')
    print('Generating...')

    # === 4. 等待生成完成 ===
    page.listen.start('vlabvod.com', is_regex=False, res_type='Media')
    video_path = ''
    # 循环监听生成视频
    for i in page.listen.steps():
        if i.response.status == 206:  #
            page.set.download_path(r'E:\Administrator\Pictures\rm-watermark\temp')
            page.set.when_download_file_exists('overwrite')  # 设置下载目录里有文件同名时，覆盖

            # 配置抓包数据的生成日期，以免下载旧的视频
            last_modified = i.response.headers.get('Last-Modified')  # 获取 Last-Modified 信息
            if last_modified:  # 检查 Last-Modified 头是否存在
                print(f"捕获到视频请求: {i.response.url[-41:]}, Last-Modified: {last_modified}")
                current_time = time()  # 获取当前时间戳 (秒) -  注意 Last-Modified 是 GMT 时间字符串，需要转换才能比较

                # 直接解析包含 GMT 的时间字符串
                last_modified_datetime = parser.parse(last_modified)
                last_modified_timestamp_utc = last_modified_datetime.replace(tzinfo=pytz.utc).timestamp()
                if last_modified_timestamp_utc > (current_time - 3600):  # 比当前时间早1小时不下载
                    res = page.download(i.response.url)
                    video_path = res[1]
                    # 新增重命名逻辑
                    new_video_path = os.path.join(os.path.dirname(video_path), "video_first.MP4")
                    os.rename(video_path, new_video_path)
                    video_path = new_video_path  # 更新变量为新文件路径
                    break  # 跳出循环
                else:
                    print(f"视频为旧，跳过下载")
    return video_path


def remove_temp_files(path):
    # 删除图片, 避免下次重复使用
    try:
        file_suffix = ['.png', 'jpg', '.jpeg', '.gif', '.bmp', '.webp', 'MP4']
        for filename in os.listdir(path):
            if os.path.isfile(os.path.join(path, filename)) and os.path.splitext(filename)[1].lower() in file_suffix:
                image_file = os.path.join(path, filename)
                os.remove(image_file)
        logging.info(f'remove image in {path}')
        return True
    except Exception as e:
        logging.error(f"删除图片失败: {str(e)}")
        return False


if __name__ == '__main__':
    temp_dir = r"E:\Administrator\Pictures\rm-watermark\temp"
    image_folder = r"E:\Administrator\Pictures\rm-watermark\origin"  # 替换为你的图片文件夹路径

    # 去除水印, 先把临时文件夹中的图片删除
    if not remove_temp_files(temp_dir):
        exit()
    remove_watermark.run(image_folder, temp_dir)

    # 过滤出image文件（排除目录）
    file_list = sorted([
        f for f in os.listdir(temp_dir)
        if os.path.isfile(os.path.join(temp_dir, f))
           and os.path.splitext(f)[1].lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']])

    if file_list:
        first_file = file_list[0]
        full_path = os.path.join(temp_dir, first_file)
        print("获取首张图片:", full_path)
    else:
        print("该文件夹下没有文件")
        exit()

    get_video(full_path)
    os.remove(full_path)