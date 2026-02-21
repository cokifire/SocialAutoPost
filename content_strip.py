def truncate_text_to_limit(text, char_limit=280):
    """
    在保持语句完整的前提下，将文本截断到指定字符限制内
    
    Args:
        text (str): 原始文本
        char_limit (int): 字符限制（默认280，对应推特非会员限制）
    
    Returns:
        str: 截断后的文本
    """
    import re
    
    # 按句末标点（. ! ?）分割语句，保留分隔符
    # 正则表达式解释：(?<=[.!?])\s+ 匹配句末标点后的空白符，作为分割符
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    
    # 处理空语句情况
    sentences = [s for s in sentences if s.strip()]
    if not sentences:
        return ""
    
    truncated_sentences = []
    current_length = 0
    
    for sentence in sentences:
        # 计算当前语句的字符长度（包含后续的一个空格，模拟语句间的分隔）
        sentence_length = len(sentence) + 1  # +1 是为了预留语句间的空格
        # 第一个语句不需要额外加空格，修正长度计算
        if not truncated_sentences:
            sentence_length = len(sentence)
        
        # 判断累加后是否超过限制
        if current_length + sentence_length <= char_limit:
            truncated_sentences.append(sentence)
            current_length += sentence_length
        else:
            # 超过限制则停止累加
            break
    
    # 拼接语句，保持原有的分隔方式
    result = ' '.join(truncated_sentences)
    
    # 最终检查长度（防止边界情况）
    if len(result) > char_limit:
        # 极端情况：单个语句就超过限制，直接截断（尽量保留完整单词）
        result = truncate_to_word(result, char_limit)
    
    return result

def truncate_to_word(text, char_limit):
    """
    当单个语句超过字符限制时，按单词截断文本
    
    Args:
        text (str): 原始文本
        char_limit (int): 字符限制
    
    Returns:
        str: 按单词截断后的文本
    """
    if len(text) <= char_limit:
        return text
    
    # 找到最后一个空格的位置
    truncated = text[:char_limit].rsplit(' ', 1)[0]
    # 若没有空格，直接截断
    if not truncated:
        truncated = text[:char_limit]
    
    # 保证句末有标点
    if truncated and not truncated[-1] in ['.', '!', '?']:
        truncated += '...'
    
    return truncated

# 测试示例
if __name__ == "__main__":
    # 你的原始文本
    original_text = "The beauty of minimalism, dancing with nature. The ruggedness of concrete, the transparency of glass, interwoven into a poetic space. Cantilevered eaves embrace mountain winds and sunlight. Open views dissolve the boundaries between inside and out. A mirrored pool reflects distant mountains and stones, speaking of 'existence is harmony.'"
    
    # 设定字符限制（推特非会员280）
    char_limit = 280
    
    # 执行截断
    truncated_text = truncate_text_to_limit(original_text, char_limit)
    
    # 输出结果
    print(f"原始文本长度：{len(original_text)} 字符")
    print(f"截断后文本长度：{len(truncated_text)} 字符")
    print("截断后文本：")
    print("-" * 50)
    print(truncated_text)