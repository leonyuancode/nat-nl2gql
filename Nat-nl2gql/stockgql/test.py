def extract_differences(original_sentence, current_sentence):
    differences = {}
    i, j = 0, 0  # i遍历原始句子，j遍历当前句子
    placeholder = None

    while i < len(original_sentence) and j < len(current_sentence):
        if original_sentence[i] == '[':  # 遇到占位符开始
            # 提取占位符名
            placeholder_start = i
            while i < len(original_sentence) and original_sentence[i] != ']':
                i += 1
            placeholder = original_sentence[placeholder_start:i + 1]  # 获取完整的占位符，如[i1]
            i += 1

            # 找出current_sentence中的对应内容
            content_start = j
            while j < len(current_sentence) and (
                    i >= len(original_sentence) or current_sentence[j:j + (len(original_sentence) - i)] != original_sentence[i:]):
                j += 1
            content = current_sentence[content_start:j]

            # 存储替换的内容
            differences[placeholder] = content
        else:
            # 若当前字符相同，则继续比较下一个字符
            if original_sentence[i] == current_sentence[j]:
                i += 1
                j += 1
            else:
                return "句子结构不同，无法比较。"

    # 可选过滤逻辑
    res = {}
    for key, value in differences.items():
        if 'd' in key or 'm' in key or 'e' in key:
            continue
        res[key] = value

    return res

# 测试
original_sentence = "请问[s]股票的注册资本是多少？"
current_sentence = "请问华联控股公司股票的注册资本是多少？"
res = extract_differences(original_sentence, current_sentence)
print(res)
