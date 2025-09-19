import arrow
from pathlib import Path
import os
import json
import sys

from font import FontSelector
from repoter import WeatherRepoter
from paser import WeatherParser
from picfinder import PicFinder
from paint import Painter
from citycode import get_code


def get_weather(city="杭州", font="", output=None, save_data=None):
    """获取并显示天气信息
    
    Args:
        city: 城市名称或代码，默认为杭州
        font: 指定字体路径，默认自动选择
        output: 保存图片的路径，不指定则显示图片
        save_data: 保存天气数据的路径，不指定则不保存数据
    """
    # 获取当前年月
    now = arrow.now()
    year = now.year
    month = now.month
    
    try:
        # 获取城市代码
        city_code = get_code(city)
        if not city_code:
            print(f"无法找到城市 {city} 的代码")
            return
        
        # 获取天气数据
        print(f"正在获取 {city}({city_code}) 的天气数据...")
        reporter = WeatherRepoter(year, month, city_code)
        
        # 解析天气数据
        parser = WeatherParser(reporter.current, reporter.forecast)
        parser.parse()
        
        # 选择字体
        font_selector = FontSelector(font)
        font_path = font_selector.select_the_best()
        
        # 获取天气图标
        pic_finder = PicFinder()
        
        # 绘制天气图
        print("正在生成天气图...")
        painter = Painter(parser, pic_finder, str(font_path))
        painter.paint()
        weather_img = painter.crop()
        
        # 保存或显示图片
        if output:
            weather_img.save(output)
            print(f"天气图已保存至: {output}")
        else:
            # 显示图片
            weather_img.show(title=f"{city}天气预报")
        
        # 保存天气数据
        if save_data:
            # 确保目录存在
            os.makedirs(os.path.dirname(save_data) if os.path.dirname(save_data) else '.', exist_ok=True)
            
            # 保存数据为JSON格式
            parser.to_json(save_data)
            print(f"天气数据已保存至: {save_data}")
            
        # 打印当前天气信息
        print(f"\n当前天气: {parser.current['cur_weather']}")
        print(f"当前温度: {parser.current['temperature']}")
        print(f"湿度: {parser.current['humidity']}")
        print(f"风向: {parser.current['wind_direction']} {parser.current['wind_level']}")
        print(f"空气质量: {parser.current['air_quality']}")
        print(f"更新时间: {parser.current['updateat']}")
        
        return weather_img, parser
        
    except Exception as e:
        print(f"获取天气数据失败: {e}")
        return None


# 直接运行程序，获取杭州天气
if __name__ == "__main__":
    # 获取当前日期作为文件名
    date_str = ""
    
    # 设置保存路径 - 使用当前工作目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    img_output = os.path.join(current_dir, f"weather_{date_str}.png")
    data_output = os.path.join(current_dir, f"weather_{date_str}.json")
    
    # 解析命令行参数
    city = "杭州"  # 默认城市
    if len(sys.argv) > 1:
        city = sys.argv[1]
    
    # 获取并保存天气数据
    get_weather(city=city, output=img_output, save_data=data_output)
    print(f"\n天气图片已保存至: {img_output}")
    print(f"天气数据已保存至: {data_output}")