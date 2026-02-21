import os
import argparse
import pytz
from dateutil import parser
from time import time
from DrissionPage import ChromiumPage, ChromiumOptions
from DrissionPage.common import Settings

# 初始化浏览器
Settings.raise_when_ele_not_found = False
co = ChromiumOptions()
co.headless(False)

download_path = r'E:\Administrator\Pictures\rm-watermark\temp'
    

def get_video(image):
    start_time = time()
    url = 'https://dreamina.capcut.com/ai-tool/generate'
    page = ChromiumPage(co).latest_tab
    page.get(url)

    # === 0. 等待页面加载完成，检测登录状态 ===
    page.wait.load_start()

    try:
        attempt = 0
        while True:
            info_error = page.ele('text=Unexpected Application Error!', timeout=5)
            if info_error.states.is_displayed:  
                print(f'Page load error detected, refreshing... (Attempt {attempt + 1})', flush=True)
                page.refresh()
                page.wait.load_start()
                attempt += 1
                if attempt >= 3:
                    print('Page load failed after 3 attempts, please check your network connection.', flush=True)
                    raise Exception('Page load failed')
            else:
                break
    except:
        pass

    # 关闭关联账户提示
    try:
        if page.wait.ele_displayed('.lv-modal-content', timeout=3):
            page.ele('.lv-btn lv-btn-primary lv-btn-size-default lv-btn-shape-square lv_brand_notice_panel_wide-primary-button').click()
            print('Bind account dialog closed', flush=True)
    except:
        pass


    # tap the Ai Video button
    for i in range(5):  # 尝试3次
        try:
            page.wait.ele_displayed('.lv-select-view-selector')
            page.wait(1)    #这里经常报错找不到元素, 增加等待时间
            page.ele('.lv-select-view-selector').click()
            page.wait(0.5)
            page.ele('@style=display: flex; flex-direction: column;').child(2).click()
            break  # 成功则跳出循环
        except Exception as e:
            print(f"尝试 {i + 1} 次失败: {e}")
            if i < 4:  # 如果不是最后一次尝试
                print("正在重试...")
                page.wait(2)  # 等待2秒后重试
            else:
                print("5次尝试后仍然失败。")
                raise   # 3次失败后，抛出最后一次的异常

    def login_detect(page):
        if page.wait.ele_displayed('.lv_new_sign_in_panel_wide-right-wrapper', timeout=3):
            print('Need login', flush=True)
            # 读取配置文件
            import configparser
            config = configparser.ConfigParser()
            config.read('config.ini', encoding='utf-8')

            page.ele('text=Continue with email').click()
            page.wait.load_start()
            page.ele('@placeholder=Enter email').input(config['capcut']['id'] + '\n')
            page.ele('.lv_new_sign_in_panel_wide-form-password').input(config['capcut']['pwd'] + '\n')
            page.wait(0.5)
            page.ele('.lv-btn lv-btn-primary lv-btn-size-large lv-btn-shape-square ' \
            'lv_new_sign_in_panel_wide-sign-in-button lv_new_sign_in_panel_wide-primary-button').click()
            page.wait(10)  # 等待登录完成
            print('Pls login by manual', flush=True)
            return True
        else:
            return False
        

    def close_dialog(page):
        # 检测是否有弹窗
        if page.wait.ele_displayed('.lv_brand_notice_panel_wide-detail', timeout=3):
            page.ele('.lv_brand_notice_panel_wide-detail').child('button').click()
            print('Dialog closed', flush=True)
        
    # === 1. 上传图片 ===
    def upload_image(page):
        button_upload = page.ele('css: [class^="reference-upload"][style^="--rotate"]', timeout=10)
        button_upload.wait.clickable(timeout=10)
        button_upload.click.to_upload(image)
        print('upload image complete', flush=True)

    try:
        close_dialog(page)  # 关闭弹窗
        upload_image(page)
    except:
        pass

    # logout状态下，上传图片后会弹出登录窗口，检测是否需要登录
    if login_detect(page):
        upload_image(page)
        
    # === 2. 输入Prompt ===
    # prompt = (
    #         'plants sway gently in the wind, '
    #         'Slowly move the camera, showcasing the scene from different angles. '
    #         'The video has a dreamy, tranquil ambiance, enhanced with subtle light reflections and natural shadows. '
    #         'ultra-realistic quality.')
    prompt = (
                '植物随风摆动，'
                '平移镜头以从不同角度展示场景。'
                '通过的光影变动增强画面层次。'
                '超逼真的质量。')
    page.wait(0.5)
    page.ele('tag=textarea@class:lv-textarea', timeout=5
            ).input(prompt)  # 输入你的提示词
    print('Prompt input complete', flush=True)

    # === 3. 点击生成按钮 ===
    try:
        if page.ele('tag=button@class$submit-button-UCYAZW', timeout=5).states.is_enabled:
            button_generate = page.ele('tag=button@class$submit-button-UCYAZW')  # drissionpage语法符合'$'表示结尾匹配
    except:
        button_generate = page.ele('tag=button@class$submit-button-UbS5SI', timeout=10)  # drissionpage语法符合'$'表示结尾匹配

    if button_generate.wait.clickable(timeout=30):
        button_generate.click()
    else:
        print('Pls Check for correct operation')
        raise Exception('Generate button not found')
    
    print('Generating...', flush=True)

    def check_error():
        # 检测是否有regenerate提示
        try:
            button_regenerate = page.ele('.tooltip-container-Zp6i3N', timeout=1)   
            if 'something goes wrong' in page.ele('.video-record-content-XACRtD').texts():
                button_regenerate.click()
                page.wait(1)
                button_regenerate.east('.icon-YMomzh').click()
                page.ele('.icon-tpBHnj').click()  # 删除当前生成，避免后续继续检测到regenerate按钮
                page.ele('tag=button@class=lv-btn lv-btn-primary lv-btn-size-default lv-btn-shape-square delete-button-AfK_Zc', timeout=3).click()
                print(f'Error detected: try regenerate', flush=True)

        except:
            pass
        
    # === 4. 等待生成完成 ===
    page.listen.start('mime_type=video_mp4', is_regex=False, res_type='Media')
    video_path = ''
    page.set.download_path(download_path)
    page.set.when_download_file_exists('overwrite')  # 设置下载目录里有文件同名时，覆盖

    # 循环监听生成视频
    listen_start = time()
    # 页面刷新控制，避免长时间监听导致页面失效
    last_refresh = time()
    refresh_interval = 360  # 每隔360秒刷新一次页面

    while True:
        now = time()

        # # === 超时退出 ===
        # if now - listen_start > max_wait_seconds:
        #     print(f"No video captured after {max_wait_seconds}s, abort.", flush=True)
        #     page.close()
        #     raise Exception('Video generation timeout')

        # === 定时刷新 ===
        if now - last_refresh >= refresh_interval:
            print(f"Refreshing page after {refresh_interval}s...", flush=True)
            page.refresh()
            page.wait.load_start()
            page.ele('@id=AIGeneratedRecord').click()
            last_refresh = time()

        for i in page.listen.steps(timeout=refresh_interval):
            # for i in page.listen.steps() 是一个事件监听器，
            # 只在接收到网络响应时才 yield。如果响应间隔长，循环体可能长时间不执行，导致时间检查无法进行。

            # check_error()  # 检测错误并重试

            if i.response.status == 206:  #
                # 配置抓包数据的生成日期，以免下载旧的视频
                last_modified = i.response.headers.get('Last-Modified')  # 获取 Last-Modified 信息
                if last_modified:  # 检查 Last-Modified 头是否存在
                    print(f"捕获到视频请求: {i.response.url[-41:]}, Last-Modified: {last_modified}", flush=True)
                    # current_time = time()  # 获取当前时间戳 (秒) -  注意 Last-Modified 是 GMT 时间字符串，需要转换才能比较

                    # 直接解析包含 GMT 的时间字符串
                    last_modified_datetime = parser.parse(last_modified)
                    last_modified_timestamp_utc = last_modified_datetime.replace(tzinfo=pytz.utc).timestamp()
                    if last_modified_timestamp_utc > start_time:  # 比脚本执行时间早的不下载
                        res = page.download(i.response.url)
                        video_path = res[1]
                        # 新增重命名逻辑
                        new_video_path = os.path.join(os.path.dirname(video_path), "video_first.MP4")
                        if os.path.exists(new_video_path): # 如果旧文件已存在，则删除
                            os.remove(new_video_path)
                        os.rename(video_path, new_video_path)
                        video_path = new_video_path  # 更新变量为新文件路径
                        break  # 跳出for循环
                    else:
                        print(f"视频为旧，跳过下载", flush=True)
                    
        if video_path:
            print(f"Video downloaded to: {video_path}", flush=True)
            break   # 跳出while循环

    page.close()
    return video_path

if __name__ == '__main__':
    par = argparse.ArgumentParser(description='Generate a video from an image folder.')
    par.add_argument('--image_folder', type=str, required=True, help='Path to the folder containing images.')
    args = par.parse_args()

    image_folder = args.image_folder

    # 过滤出image文件（排除目录）
    file_list = sorted([
        f for f in os.listdir(image_folder)
        if os.path.isfile(os.path.join(image_folder, f))
           and os.path.splitext(f)[1].lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']])

    if file_list:
        first_file = file_list[0]
        full_path = os.path.join(image_folder, first_file)
        print("获取首张图片:", full_path, flush=True)
    else:
        print("该文件夹下没有文件", flush=True)
        exit()

    get_video(full_path)
    os.remove(full_path)
