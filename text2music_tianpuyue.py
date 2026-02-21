import os.path
from termcolor import colored
from DrissionPage import ChromiumPage
from DrissionPage.common import Settings

# 初始化浏览器
Settings.raise_when_ele_not_found = False

# cookies = {
#         'domain': 'https://www.tianpuyue.cn/',
#         'aliyungf_tc': '9aef65211ddb7a94b5f8c50b3fbc2b2d24e31213c148d790798afd57634865a3',
#         'di': '6574ad1a22765c9997d087012bce7ab1',
#         'di.sig': 'xk3oeJBbOw3qZ5Rf7FvK2MZkcKyW3fzmEr08xOZETy8',
#         'st': 'dTBzY41j+s+cGWP7/6UNQ+RaisUWl2ayzu7hxD+FuOG9V8FrAH3SAAvsO0n2gEE+Bck=',
#         'st.sig': 'Wy8Ms7OcYre6vZkV3-2MIX18oNczXxTjVrEM20RF_QM',
#         'ucid': '2021514791',
#         'ucid.sig': 'CX7hoa31plgSNTtlLNYfFdf3G7nR7fCjnBeSzVn6gvE'
#     }

url = 'https://www.tianpuyue.cn/text2music'
page = ChromiumPage().latest_tab
if not page.url == url:
    page.get(url)
def get_music(prompt: str=''):
    # === 0. 等待页面加载完成，检测登录状态 ===
    page.wait.doc_loaded()
    if page.wait.eles_loaded('tag:button@text()=登录', timeout=5, raise_err=False):
        page.ele('tag:button@text()=登录', timeout=3).click()
        page.wait.load_start()
        page.ele('tag:input@placeholder=请输入手机号码').input('18719238695')
        page.ele('tag:input@type=checkbox').check(False)
        print(colored('Tianpuyue: ', 'green', 'on_grey'), 'Awaiting user intervention, Enter verification code...... ')
        print(colored('Tianpuyue: ', 'green', 'on_grey'), 'When done, Please press enter to continue...')
        input()

    # === 1. 点击纯音乐按钮 ===
    # 如果页面中纯音乐按钮的class值是这个，则该按钮没被选上
    if page.wait.eles_loaded('@@class=m-auto select-none@@text()=纯音乐', timeout=3, raise_err=True):
        page.ele('@@class=m-auto select-none@@text()=纯音乐').click()

    # === 2. 输入Prompt ===
    page.ele('text=描述你对音乐的期望').after('tag:textarea').input(prompt, clear=True)  # 输入你的提示词
    print(colored('Tianpuyue: ', 'green', 'on_grey'), 'Prompt input complete')

    # === 3. 点击生成按钮 ===
    page.wait(2)
    if page.ele('@@class=text-lg text-black roboto-regular@@text()=开始生成').wait.clickable(timeout=30):
        page.ele('@@class=text-lg text-black roboto-regular@@text()=开始生成').click()
    else:
        # 如果没有找到按钮，则查找包含"Generate"文本的元素
        page.ele('text=开始生成', timeout=3).click()
    print(colored('Tianpuyue: ', 'green', 'on_grey'), 'Pls wait for 1 minutes, Generating...')

    # === 4. 等待生成完成，下载 ===
    page.wait(60)
    music_dir = r'E:\Administrator\Pictures\rm-watermark\output'
    music_file = os.path.join(music_dir, 'music.mp3')
    # 删除旧文件
    if os.path.exists(music_file):
        os.remove(music_file)
        print(colored('Tianpuyue: ', 'green', 'on_grey'), 'Delete the old music file')

    page.listen.start('https://audio-cdn.api.singduck.cn/llm_music/mp3/')
    button = page.ele('@style=background-image: url("https://res-cdn.api.singduck.cn/web_static_res/homePC/icon_download.webp");')
    button.click()  # 点击生成列表的第一项的下载按钮
    page.wait(0.5)
    download_button = button.after('text=下载音频')
    download_button.click()
    resp = page.listen.wait(1)
    download_url = resp.response.url
    page.download(file_url=download_url, save_path=music_dir, rename='music', file_exists='overwrite')
    print(colored('Tianpuyue: ', 'green', 'on_grey'), "music download complete!")

    return music_file

if __name__ == '__main__':
    get_music('轻柔的钢琴曲，或者吉他伴奏的氛围音乐。可以带一些舒缓的人声吟唱，节奏缓慢，营造舒适、温馨的居家氛围。避免过于激烈的鼓点和电子元素，保持轻松愉悦的基调。音量不宜过大，作为背景衬托即可。')
