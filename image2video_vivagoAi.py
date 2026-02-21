import pytz
from dateutil import parser
from time import time
from DrissionPage import ChromiumPage
from DrissionPage.common import Settings
from termcolor import colored

# 初始化浏览器
Settings.raise_when_ele_not_found = False


def get_video(image):
    url = 'https://vivago.ai/video-generation'
    page = ChromiumPage().new_tab()
    page.get(url)

    # === 0. 等待页面加载完成，检测登录状态 ===
    page.wait.load_start()
    if page.wait.eles_loaded('tag:section@class=login-form', timeout=5, raise_err=False):
        # 导入config.ini
        import configparser
        config = configparser.ConfigParser()
        config.read('config.ini', encoding='utf-8')

        page.ele('x:/html/body/div/div[2]/section/div[2]/div[2]/div/div').click()
        page.wait.load_start()
        iframe = ChromiumPage().latest_tab
        iframe(
            'x:/html/body/div[1]/div[1]/div[2]/c-wiz/div/div[2]/div/div/div[1]/form/span/section/div/div/div[1]/div/div[1]/div/div[1]/input').input(
            config['Google']['id'] + '\n')
        iframe.wait.load_start()
        iframe(
            'x:/html/body/div[1]/div[1]/div[2]/c-wiz/div/div[2]/div/div/div[1]/form/span/section[2]/div/div/div[1]/div[1]/div/div/div/div/div[1]/div/div[1]/input').input(
            config['Google']['pwd'] + '\n')
        page.wait.load_start()

    # 关闭充值弹窗
    if page.wait.eles_loaded('.pay-dialog-content', timeout=3, raise_err=False):
        page.ele('.pay-dialog-content-close').click(by_js=True)

    # === 1. 上传图片 ===
    page.set.upload_files(image)
    page.ele('@@class=text@@text()=Upload an image'
             ).click()
    page.wait.upload_paths_inputted()
    page.ele('.upload-image-wrapper').click()  # 上传图片后，需要再点击一下，否则图片不会加载，不知原因
    print(colored('VivagoAi: ', 'green', 'on_grey') + 'upload image complete')

    # === 2. 输入Prompt ===
    page.ele('tag=textarea@data-test=viva-video-input', timeout=3
             ).input('This is a photo of an indoor scene. Put the camera very slightly zooms in, '
                     'while pan the camera to show the scene from a different angle, '
                     'providing a more intimate and detailed view of the scene.'
                     'and the soft play of light through the windows, enhancing the cozy and inviting atmosphere.'
                     )  # 输入你的提示词
    page.wait.load_start()
    print(colored('VivagoAi: ', 'green', 'on_grey'), 'Prompt input complete')

    # 关闭magic prompt and Keyframe
    for checkbox in page.eles('tag=input@type=checkbox', timeout=3):
        checkbox.check(True)

    # === 3. 点击生成按钮 ===
    if page.ele('tag=button@data-test=viva-video-gen-btn').wait.clickable(timeout=30):
        page.ele('tag=button@data-test=viva-video-gen-btn').click()
    else:
        # 如果没有找到按钮，则查找包含"Generate"文本的元素
        page.ele('text=Generate', timeout=3).click()
    print(colored('VivagoAi: ', 'green', 'on_grey'), 'Generating...')

    # === 4. 等待生成完成 ===
    page.listen.start('https://media.vivago.ai/(?!wait)[a-zA-Z0-9\-]+.mp4', is_regex=True, res_type='Media')
    video_path = ''
    # 循环监听生成视频
    for i in page.listen.steps():
        if i.response.status == 206:  #
            page.set.download_path(r'E:\Administrator\Pictures\rm-watermark\output')
            page.set.when_download_file_exists('overwrite')  # 设置下载目录里有文件同名时，覆盖
            last_modified = i.response.headers.get('Last-Modified')  # 获取 Last-Modified 信息
            if last_modified:  # 检查 Last-Modified 头是否存在
                print(colored('VivagoAi: ', 'green', 'on_grey'),
                      f"捕获到视频请求: {i.response.url[-41:]}, Last-Modified: {last_modified}")
                current_time = time()  # 获取当前时间戳 (秒) -  注意 Last-Modified 是 GMT 时间字符串，需要转换才能比较

                # 直接解析包含 GMT 的时间字符串
                last_modified_datetime = parser.parse(last_modified)
                last_modified_timestamp_utc = last_modified_datetime.replace(tzinfo=pytz.utc).timestamp()
                if last_modified_timestamp_utc > (current_time - 7200):  # 比当前时间早两小时之后才下载
                    res = page.download(i.response.url)
                    video_path = res[1]
                    break  # 跳出循环
                else:
                    print(colored('VivagoAi: ', 'green', 'on_grey'), f"视频为旧，跳过下载")
    return video_path


if __name__ == '__main__':
    get_video('')
