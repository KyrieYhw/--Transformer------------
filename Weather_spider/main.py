import arrow
from pathlib import Path

from font import FontSelector
from repoter import WeatherRepoter
from paser import WeatherParser
from picfinder import PicFinder
from paint import Painter
from citycode import get_code


def get_weather(city="杭州", font="", output=None):
    """获取并显示天气信息
    
    Args:
        city: 城市名称或代码，默认为杭州
        font: 指定字体路径，默认自动选择
        output: 保存图片的路径，不指定则显示图片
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
            
        # 打印当前天气信息
        print(f"\n当前天气: {parser.current['cur_weather']}")
        print(f"当前温度: {parser.current['temperature']}")
        print(f"湿度: {parser.current['humidity']}")
        print(f"风向: {parser.current['wind_direction']} {parser.current['wind_level']}")
        print(f"空气质量: {parser.current['air_quality']}")
        print(f"更新时间: {parser.current['updateat']}")
        
        return weather_img
        
    except Exception as e:
        print(f"获取天气数据失败: {e}")
        return None


# 直接运行程序，获取杭州天气
if __name__ == "__main__":
    get_weather(city="杭州")