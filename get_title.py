import re

def main(content: str):
    '''将内容根据标点或emoj拆分为标题和文章'''
    emoji_pattern = re.compile(
        (
            r'^(.*?)[.!?。？！\n'
            u'\U0001F21A'           # 🈚 (SQUARED CJK UNIFIED IDEOGRAPH-7121)
            u'\U00010000-\U0010ffff'
            u'\u200d'  # Zero Width Joiner
            u'\u2640-\u2642'
            u'\u2600-\u2B55'
            u'\u23cf'
            u'\u23e9-\u23fa'
            u'\u2b05-\u2b07'
            u'\u2934-\u2935'
            u'\u2190-\u21ff'
            ']+'
        ),
        flags=re.UNICODE
    )
    if content:
        match = re.search(emoji_pattern, content)
        if match:
            title = match.group(0).strip()
        else:
            title = ''  # 如果没有找到匹配的句子，标题为空
    else:
        title = ''
    article = content.replace(title, '')
    return title, article

if __name__ == '__main__':
    content = ('❤️🈚❤️窗户？自建别墅的环境嘈杂或不讨喜方案'
               '👨‍👩‍👧‍👦😊❤️')
    title, article = main(content)
    print('title:', title)
    print('article:', article)