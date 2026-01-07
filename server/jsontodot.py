import json

# 读取JSON文件并解析为Python对象
with open('data.json', 'r') as f:
    data = json.load(f)

# 初始化DOT格式的字符串
dot_str = 'digraph {\n'

# 将每个节点添加到DOT字符串中
for node in data['nodes']:
    dot_str += f'  "{node["id"]}" [group={node["group"]}];\n'

# 将每个边缘添加到DOT字符串中
for link in data['links']:
    dot_str += f'  "{link["source"]}" -- "{link["target"]}" [value={link["value"]}];\n'

# 结束DOT字符串
dot_str += '}'

# 将DOT字符串保存到文件中
with open('output.dot', 'w') as f:
    f.write(dot_str)
