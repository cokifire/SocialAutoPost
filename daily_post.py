import os
from threading import Thread
from DrissionPage import ChromiumPage
from colorama import init
from termcolor import colored

init()  # 初始化 colorama

# 配置浏览器，使用system_user_path = True情况下，如果chrome已经打开，会造成ChromePage接管不了浏览器
page = ChromiumPage()  # 启动浏览器

# 获取网页文章内容
content = ''
image = r'E:\Administrator\Pictures\rm-watermark\origin\template-image.jpg'

page.get('https://www.searchome.net/solution.aspx')
page.wait(2)
if page.states.ready_state in ['loading', 'interactive', 'complete']:  # 检测网页访问状态

    def choose_article(num):
        # 选择文章
        global content
        page.ele('#articleList').child(num).click()  # child(*)*是文章列表里第几篇文章。
        # 获取文章内容
        ele_list = page.ele('.content_data').children('tag:p')
        for i in ele_list:
            content += (i.text + '\n')

        # 保存图片
        img = page.ele('css:#wrapper > div.article_box > section > div.content_data > picture:nth-child(1) > img')
        img.save(r'E:\Administrator\Pictures\rm-watermark\origin', 'template-image.jpg', rename=False)
        print(colored('GetArticle: ', 'green', 'on_grey'), 'Image downloaded')
        return  image, content

    if 'NEW!' in page.ele('#articleList').child(3).text:
        print(colored('GetArticle: ', 'green', 'on_grey') + 'getting article #3')
        choose_article(3)

    else:
        title_article = page.ele('#articleList').child(2).after('#lnkTitle').text
        if not os.path.exists('title.txt'):
            open('title.txt', 'w', encoding='utf-8').close()  # 创建空文件

        with open('title.txt', 'r', encoding='utf-8') as file:
            title = file.read().strip() #read() 后面加上 strip() 是为了去除读取的内容中的首尾空白字符（包括空格、换行符等）。这样可以确保读取的内容是干净的字符串，避免因为多余的空白字符导致后续处理出现问题。

        if title_article != title:
            # 第二篇文章标题写入title.txt
            open('title.txt', 'w', encoding='utf-8').write(title_article)

            print(colored('GetArticle: ', 'green', 'on_grey') + 'getting article #2')
            choose_article(2)

        elif'NEW!' in page.ele('#articleList').child(1).text:
            print(colored('GetArticle: ', 'green', 'on_grey') + 'getting article #1')
            choose_article(1)
            
        else:  # 文章不是新的，退出程序
            print(colored('GetArticle: ', 'green', 'on_grey') + '-------no new\'s article, exit program--------')
            exit()
else:
    print(colored('GetArticle: ', 'green', 'on_grey') + 'get article fail, PLS check network!!!')
    exit()

# 提交给Gemini API
import API_Gemini_cloudflare_proxy
content_cn = API_Gemini_cloudflare_proxy.generate_post_text_cn(content)
page.wait(1)
content = API_Gemini_cloudflare_proxy.generate_post_text(content)
if content == 'Error' or content_cn == 'Error':
    print(colored('Gemini: ', 'green', 'on_grey') + 'Gemini API error')
    exit()

# remove watermark
import remove_watermark
image = remove_watermark.run(image)

# 生成音乐
import text2music_tianpuyue
music_prompt = API_Gemini_cloudflare_proxy.generate_music_prompt()
# 线程args参数传递元组时，如果只有一个元素，需要在元素后面加一个逗号，否则会被认为是一个字符串
# 如果字符串变量不加括号直接传参，那么传递给args的参数就是字符串的每一个字符
music_process = Thread(target=text2music_tianpuyue.get_music, args=(music_prompt,))
music_process.start()

# 提交给https://vivago.ai/video-generation生成视频
import image2video_vivagoAi
video = image2video_vivagoAi.get_video(image)

# Fix indentation and add thread status checking
if music_process:
    # Wait for music generation to complete
    music_process.join()  # This blocks until the thread completes

# Reverse and merge video
import video_editor_FFmpeg
video = video_editor_FFmpeg.reverse_and_merge_video(video)
if not video:
    print(colored('FFmpeg: ', 'green', 'on_grey' ), 'reverse_and_merge_video error, press enter to exit...')
    input()
    exit()

# post
import post_facebook
import post_X
import post_Linkedin
import post_douyin

douyin_thread = Thread(target=post_douyin.post, args=(content_cn, video))
douyin_thread.start()

facebook_thread = Thread(target=post_facebook.post, args=(content, video))
facebook_thread.start()

X_thread = Thread(target=post_X.post, args=(content, video))
X_thread.start()

Linkedin_thread = Thread(target=post_Linkedin.post, args=(content, video))
Linkedin_thread.start()

