import logging
from DrissionPage import ChromiumPage, ChromiumOptions

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
# 初始化浏览器
co = ChromiumOptions()
co.headless(False)

def post(content, media, collection: str = None, attempt=0):
    page = ChromiumPage(co).new_tab()  # 启动浏览器
    page.get('https://www.x.com/home')
    logging.info('X page loading...')

    if collection:
        logging.info(f'Collection: {collection}')
    # detect login status
    if page.states.ready_state in ['loading', 'interactive', 'complete']:  # 检测网页访问状态
        page.wait(2)
        if 'login' in page.url:  # 如果弹出登录框
            # 读取配置文件
            import configparser

            config = configparser.ConfigParser()
            config.read('config.ini', encoding='utf-8')
            (page.ele('.css-175oi2r r-1roi411 r-z2wwpe r-rs99b7 r-18u37iz')
             .input(config['X']['id'] + '\n'))  # '/n'相当于回车键
            page.wait.load_start()
            page.ele(
                'x://*[@id="layers"]/div/div/div/div/div/div/div[2]/div[2]/div/div/div[2]/div[2]/div[1]/div/div/div[3]/div/label').input(
                config['X']['pwd'] + '\n')
            page.wait.load_start()
            logging.info('X login success')
        logging.info('X already login ')

        # 输入内容并上传媒体
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                elem_input = page.ele("@class=DraftEditor-editorContainer")
                elem_input.input(content + ' ') # 结尾加一个空格，否则网页会自动推荐输入字符，导致后面操作错误
                page.wait(2)
                break  # 成功执行则跳出循环
            except Exception as e:
                if attempt < max_attempts - 1:  # 如果不是最后一次尝试
                    logging.warning(f'X post attempt {attempt + 1} failed: {e}. Retrying...')
                    page.wait(3)  # 等待3秒后重试
                else:
                    logging.error(f'X post failed after {max_attempts} attempts. Exiting...')
                    exit(1)  # 三次都失败，退出脚本

        logging.info('X content input success')

        page.ele(
            'xpath:/html/body/div[1]/div/div/div[2]/main/div/div/div/div[1]/div/div[3]/div/div[2]/div[1]/div/div/div/div[2]/div[2]/div[2]/div/div/nav/div/div[2]/div/div[1]/div/'
            'button'
        ).click.to_upload(media)
        logging.info('X media uploading...')
        
        # 点击发布，这里需要等待视频上传完成，找到含有100%进度的text的tag
        page.wait.ele_displayed(
            'text:已上傳 (100%)', timeout=180, raise_err=False)
        if page.ele(
                'xpath:/html/body/div[1]/div/div/div[2]/main/div/div/div/div[1]/div/div[3]/div/div[2]/div[1]/div/div/div/div[2]/div[2]/div[2]/div/div/div/'
                'button').wait.clickable(timeout=30):
            page.ele(
                'xpath:/html/body/div[1]/div/div/div[2]/main/div/div/div/div[1]/div/div[3]/div/div[2]/div[1]/div/div/div/div[2]/div[2]/div[2]/div/div/div/'
                'button').click()
        elif attempt < 3:
            attempt += 1
            logging.info('X post fail, trying again...')
            page.get('https://www.x.com/home')
            post(content, media, attempt)
        else:
            logging.info('X post fail')
            exit()
    else:
        raise Exception('Pls check network proxy')

    logging.info('X post success')


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Post to X (Twitter)")
    parser.add_argument("--collection", default=None, help="Collection name (for logging only)")
    args = parser.parse_args()

    page = ChromiumPage()  # 启动浏览器
    with open(r"E:\Administrator\Pictures\rm-watermark\tasks\output_EN.txt", "r") as f:
        video = f.read()
    with open(r"E:\Administrator\Pictures\rm-watermark\origin\article.txt", "r", encoding="utf-8") as f:
        content = f.read()

    if len(content) > 279:
        logging.info('Content length exceeds limit, truncating...')
        from content_strip import truncate_text_to_limit
        content = truncate_text_to_limit(content, 279)

    post(content, video, args.collection)