import json
import os
import sys

def test_json_parsing(file_path):
    """测试不同编码方式解析JSON文件"""
    print(f"尝试解析文件: {file_path}")
    
    if not os.path.exists(file_path):
        print(f"错误: 文件 {file_path} 不存在")
        return None
    
    # 方法1: 尝试不同的编码方式
    encodings = ['utf-8', 'gbk', 'gb2312', 'gb18030', 'latin1']
    
    for encoding in encodings:
        try:
            print(f"\n尝试使用 {encoding} 编码读取...")
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
                data = json.loads(content)
                print(f"成功使用 {encoding} 编码解析JSON!")
                print(f"数据预览: {str(data)[:200]}...")
                return data, encoding
        except UnicodeDecodeError:
            print(f"使用 {encoding} 编码失败: 编码错误")
        except json.JSONDecodeError as e:
            print(f"使用 {encoding} 编码失败: JSON解析错误 - {str(e)}")
    
    # 方法2: 二进制读取
    try:
        print("\n尝试二进制方式读取...")
        with open(file_path, 'rb') as f:
            content = f.read()
            # 尝试不同的解码方式
            for encoding in encodings:
                try:
                    decoded = content.decode(encoding)
                    data = json.loads(decoded)
                    print(f"成功使用二进制+{encoding}解码方式解析JSON!")
                    print(f"数据预览: {str(data)[:200]}...")
                    return data, f"binary+{encoding}"
                except UnicodeDecodeError:
                    print(f"二进制+{encoding}解码失败: 编码错误")
                except json.JSONDecodeError as e:
                    print(f"二进制+{encoding}解码失败: JSON解析错误 - {str(e)}")
    except Exception as e:
        print(f"二进制读取失败: {str(e)}")
    
    print("\n所有方法均失败，无法解析JSON文件")
    return None, None

if __name__ == "__main__":
    # 获取命令行参数或使用默认路径
    file_path = sys.argv[1] if len(sys.argv) > 1 else 'f:/桌面/Projects/weather_.json'
    
    result, encoding = test_json_parsing(file_path)
    
    if result:
        print("\n=== 解析成功 ===")
        print(f"使用编码: {encoding}")
        print("\n天气数据摘要:")
        
        # 显示当前天气
        if 'current' in result:
            current = result['current']
            print(f"当前天气: {current.get('cur_weather', '未知')}")
            print(f"温度: {current.get('temperature', '未知')}")
            print(f"湿度: {current.get('humidity', '未知')}")
            print(f"风向: {current.get('wind_direction', '未知')}")
            print(f"风级: {current.get('wind_level', '未知')}")
        
        # 显示预报
        if 'forcast' in result:
            print("\n天气预报:")
            for day in result['forcast']:
                print(f"{day.get('date', '未知')} {day.get('weekday', '未知')}: "
                      f"{day.get('weather', '未知')} {day.get('low', '未知')}-{day.get('high', '未知')}℃")
    else:
        print("\n=== 解析失败 ===")