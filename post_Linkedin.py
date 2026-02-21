import logging
from DrissionPage import ChromiumPage, ChromiumOptions
from DrissionPage.common import Settings

# 初始化浏览器
Settings.raise_when_ele_not_found = False
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
co = ChromiumOptions()

def post(content, media, attempt=0):
    page = ChromiumPage(co).new_tab()  # 启动浏览器
    page.get('https://www.linkedin.com/feed/')
    page.wait.load_start()

    if 'authwall' in page.url:  # 如果跳转到加入领英页面
        import configparser
        config = configparser.ConfigParser()
        config.read('config.ini', encoding='utf-8')
        page.ele('.authwall-join-form__form-toggle--bottom form-toggle').click()
        page.wait.load_start()
        page.ele('#session_key').input(config['Linkedin']['id'] + '\n', clear=True)  # '/n'相当于回车键
        page.ele('#session_password').input(config['Linkedin']['pwd'] + '\n', clear=True)
        page.wait.load_start()
        logging.info('Linkedin login success')

    logging.info('Linkedin already login')

    # 输入内容并上传图片
    page.ele('@data-view-name=share-sharebox-bottom-bar-video').click()
    page.wait.load_start()
    button_upload = page.ele('text=上传电脑文件')
    if not button_upload:
        logging.info('Cannot find upload button, Linkedin post fail')
        exit()
    button_upload.click.to_upload(media)
    logging.info('Uploading media to Linkedin...')
    page.wait.load_start()

    # 点击发布
    page.ele('tag=button@aria-label=下一页').wait.clickable(timeout=30)
    page.ele('tag=button@aria-label=下一页').click()
    page.wait.load_start()
    page.ele('.share-box_actions').click()
    logging.info('Posting to Linkedin...')

    if  page.wait.eles_loaded('tag=p@class=artdeco-toast-item__message', timeout=180):
        logging.info('Linkedin post success')

    elif attempt < 3:
        attempt += 1
        logging.info('Linkedin post fail, trying again...')
        page.get('https://www.linkedin.com/feed/')
        post(content, media, attempt)

    else:
        logging.info('Linkedin post fail')
        exit()


if __name__ == "__main__":
    page = ChromiumPage()  # 启动浏览器
    page.clear_cache(cache=True, cookies=False)

    with open(r"E:\Administrator\Pictures\rm-watermark\tasks\output_EN.txt", "r") as f:
        video = f.read()

    with open(r"E:\Administrator\Pictures\rm-watermark\origin\article.txt", "r", encoding="utf-8") as f:
        content = f.read()

    post(content, video)