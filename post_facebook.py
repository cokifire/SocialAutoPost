import logging
from threading import Lock

from DrissionPage import ChromiumPage


# 配置浏览器，使用system_user_path = True情况下，如果chrome已经打开，会造成chrome-page接管不了浏览器
# co = ChromiumOptions()
# # chrome设置过一次加载网页不自动播放视频，然后Facebook在get命令后一直没有加载，需要鼠标点击一下才能加载
# # 所以这里只能设置浏览器自动播放视频
# co.set_argument('--autoplay-policy=no-user-gesture-required')

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def post(content, media, attempt=0):
    page = ChromiumPage().new_tab()  # 启动浏览器

    # detect login status
    page.get('https://www.facebook.com/WHMetal/')
    page.wait.load_start()
    if page.states.ready_state != 'connecting':  # 检测网页访问状态
        if page.wait.eles_loaded('#login_popup_cta_form', raise_err=False): # 检测登录状态，没找到元素不抛出错误
            # 读取配置文件
            import configparser
            config = configparser.ConfigParser()
            config.read('config.ini', encoding='utf-8')
            page.ele('text=邮箱或手机号').input(config['FACEBOOK']['id'], clear=True)
            page.ele('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[2]/form/div/div[5]/div/div/label/div/span').input(config['FACEBOOK']['pwd'], clear=True)
            page.ele('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[2]/form/div/div[6]/div/div').click()
            page.wait.load_start()
            logging.info('facebook login success')
        else:
            logging.info('facebook already login')

        if page.wait.eles_loaded('@aria-label=立即切换', raise_err=False):
            page.ele('@@aria-label=立即切换@@role=button').click()  # 检测是否需要切换账号
            page.wait.load_start()

        # 点击Reels按钮
        page.ele('x:/html/body/div[1]/div/div[1]/div/div[3]/div/div/div[1]/div[1]/div[2]/div/div/div/div/div[4]/div[2]/div/div[2]/div[1]/div/div/div/div/div[2]/div[2]/div[1]/span[2]/span'
            ).click()  # 点击Reels按钮

        with Lock():  # 由于多线程操作，需要加锁
            # 在访问和修改 content media 变量时，锁被持有

            # 上传视频
            page.wait.eles_loaded('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[3]/div[1]/div[2]/div/div/div[1]/div/div', timeout=30)
            page.ele(
                'xpath:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[3]/div[1]/div[2]/div/div/div[1]/div/div'
            ).click.to_upload(media)
            page.wait.eles_loaded('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[4]/div[2]/div/div', timeout=30)
            page.ele('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[4]/div[2]/div/div'
                     ).click()
            logging.info('fb uploading video')

            #点击继续
            page.wait(3)
            page.wait.ele_displayed('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[4]/div[2]/div[2]/div[1]', timeout=30)
            page.ele('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[4]/div[2]/div[2]/div[1]').click()
            logging.info('fb click continue')

            # 输入内容
            page.wait(1)
            page.wait.ele_displayed('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[3]/div[1]/div[2]/div/div/div/div/div[1]/div[1]/div[2]/div/div[1]/div[1]', timeout=30)
            (page.ele('x:/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[3]/form/div/div/div[1]/div/div[3]/div[1]/div[2]/div/div/div/div/div[1]/div[1]/div[2]/div/div[1]/div[1]')
             .input(content))
            logging.info('fb input content complete')
            page.actions.key_down('TAB')  # 模拟按下tab键,偶尔发布按钮灰显，需要按tab键使其显示
            page.actions.key_up('TAB')

        # 点击发布
        page.wait(1)
        page.wait.ele_displayed('@@aria-label=发布@!aria-disabled=true', timeout=60)
        logging.info('fb click post')
        page.ele('@@aria-label=发布@!aria-disabled=true').click.at(2, 3)

        # 检测是否发布成功, 如果跳转的网址含有‘reel’说明发布成功
        if page.wait.url_change('facebook.com/reel/', timeout=30):
            logging.info('facebook post success')
        elif attempt < 3:
            attempt += 1
            logging.warning('facebook post fail, trying again...')
            post(content, media, attempt)
        else:
            logging.error('facebook post fail')
            exit()

    elif attempt < 3:
        attempt += 1
        logging.warning('facebook post fail, trying again...')
        post(content, media, attempt)
    else:
        logging.error('facebook post fail')
        exit()
if __name__ == '__main__':
    con = '''dsadf'''
    med = r'E:\Administrator\Pictures\rm-watermark\output\output.mp4'
    post(con, med)