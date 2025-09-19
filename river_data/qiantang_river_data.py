import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import random
import os

# 设置随机种子以确保结果可重现
np.random.seed(42)
random.seed(42)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False    # 用来正常显示负号

def generate_qiantang_river_data():
    """生成钱塘江流域的多模态水位数据"""
    
    # 设置时间范围：2020年9月16日至2025年9月16日
    start_date = datetime(2020, 9, 16)
    end_date = datetime(2025, 9, 16)
    date_range = pd.date_range(start=start_date, end=end_date, freq='H')  # 小时级数据
    
    # 创建DataFrame
    df = pd.DataFrame(index=date_range)
    
    # 添加时间特征
    df['year'] = df.index.year
    df['month'] = df.index.month
    df['day'] = df.index.day
    df['hour'] = df.index.hour
    df['dayofyear'] = df.index.dayofyear
    
    # 基础水位数据生成 (单位: 米)
    # 钱塘江平均水位约为3-5米，根据季节变化
    
    # 1. 年度周期性变化 (雨季水位高，旱季水位低)
    # 杭州雨季主要在4-9月，尤其是6-7月梅雨季节
    annual_cycle = np.sin(2 * np.pi * df['dayofyear'] / 365 - np.pi/2) * 0.8 + 4.0
    
    # 2. 月度周期性变化
    monthly_cycle = np.sin(2 * np.pi * df['day'] / 30) * 0.2
    
    # 3. 日内变化 (潮汐影响)
    # 钱塘江受潮汐影响明显，每天有两次高潮低潮
    daily_cycle = np.sin(2 * np.pi * df['hour'] / 12) * 0.3
    
    # 4. 随机噪声 (小波动)
    noise = np.random.normal(0, 0.1, len(df))
    
    # 5. 长期趋势 (微小的年际变化)
    years_since_start = (df.index - start_date).total_seconds() / (365.25 * 24 * 3600)
    trend = years_since_start * 0.05  # 每年增加约5厘米
    
    # 组合基础水位
    df['water_level'] = annual_cycle + monthly_cycle + daily_cycle + noise + trend
    
    # 添加台风季节洪灾 (每年7-9月可能发生)
    # 在5年内随机生成6-8次台风影响
    num_typhoons = random.randint(6, 8)
    typhoon_dates = []
    
    for year in range(2020, 2026):
        # 如果是2020年，只考虑9月
        if year == 2020:
            possible_months = [9]
        # 如果是2025年，只考虑到9月
        elif year == 2025:
            possible_months = [7, 8, 9]
        else:
            possible_months = [7, 8, 9]  # 台风季节
            
        # 每年随机选择0-2次台风
        year_typhoons = min(random.randint(0, 2), num_typhoons - len(typhoon_dates))
        
        for _ in range(year_typhoons):
            month = random.choice(possible_months)
            # 确定该月的天数
            if month == 9 and year == 2020:
                day = random.randint(16, 30)
            elif month == 9 and year == 2025:
                day = random.randint(1, 16)
            else:
                if month == 2:
                    if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                        day = random.randint(1, 29)
                    else:
                        day = random.randint(1, 28)
                elif month in [4, 6, 9, 11]:
                    day = random.randint(1, 30)
                else:
                    day = random.randint(1, 31)
                    
            typhoon_date = datetime(year, month, day)
            if typhoon_date >= start_date and typhoon_date <= end_date:
                typhoon_dates.append(typhoon_date)
                
        if len(typhoon_dates) >= num_typhoons:
            break
    
    # 确保不超过预定的台风次数
    typhoon_dates = typhoon_dates[:num_typhoons]
    
    # 为每次台风生成洪水数据
    for typhoon_date in typhoon_dates:
        # 台风影响持续3-5天
        duration = random.randint(72, 120)  # 小时
        
        # 台风强度 (影响水位上升的幅度)
        intensity = random.uniform(1.5, 3.0)
        
        # 生成台风期间的水位变化
        for hour in range(duration):
            # 台风水位变化曲线：先上升后下降
            if hour < duration / 3:
                # 上升阶段
                factor = hour / (duration / 3)
                increase = intensity * factor
            else:
                # 下降阶段
                factor = (duration - hour) / (duration * 2/3)
                increase = intensity * factor
                
            # 计算当前时间点
            current_time = typhoon_date + timedelta(hours=hour)
            if current_time in df.index:
                idx = df.index.get_loc(current_time)
                df.iloc[idx, df.columns.get_loc('water_level')] += increase
    
    # 添加降雨量数据 (mm/小时)
    # 基础降雨模式：季节性变化
    rain_seasonal = np.maximum(0, np.sin(2 * np.pi * df['dayofyear'] / 365 - np.pi/6) * 2 + 0.5)
    
    # 随机降雨事件
    rain_events = np.zeros(len(df))
    num_rain_events = int(len(df) * 0.05)  # 约5%的时间有明显降雨
    
    for _ in range(num_rain_events):
        start_idx = random.randint(0, len(df) - 48)
        duration = random.randint(1, 48)  # 1-48小时的降雨
        intensity = random.expovariate(1/5) + 1  # 平均强度5mm/小时
        
        for i in range(duration):
            if start_idx + i < len(rain_events):
                # 降雨强度在事件中间最大
                factor = 1 - abs(i - duration/2) / (duration/2)
                rain_events[start_idx + i] = intensity * factor
    
    # 台风期间的强降雨
    for typhoon_date in typhoon_dates:
        duration = random.randint(48, 96)  # 小时
        for hour in range(duration):
            current_time = typhoon_date + timedelta(hours=hour)
            if current_time in df.index:
                idx = df.index.get_loc(current_time)
                # 台风期间的强降雨，最高可达50mm/小时
                if hour < duration / 3:
                    rain_intensity = random.uniform(10, 50) * (hour / (duration / 3))
                else:
                    rain_intensity = random.uniform(10, 50) * ((duration - hour) / (duration * 2/3))
                
                if idx < len(rain_events):
                    rain_events[idx] = max(rain_events[idx], rain_intensity)
    
    df['rainfall'] = rain_seasonal + rain_events + np.random.exponential(0.1, size=len(df))
    df['rainfall'] = np.maximum(0, df['rainfall'])  # 确保降雨量非负
    
    # 添加温度数据 (摄氏度)
    # 杭州年均温度约为16-17度，夏季可达35度以上，冬季可低至0度以下
    
    # 年度温度周期
    temp_annual = np.sin(2 * np.pi * df['dayofyear'] / 365) * 15 + 17
    
    # 日内温度变化
    temp_daily = np.sin(2 * np.pi * (df['hour'] - 4) / 24) * 5  # 最低温度在凌晨4点左右
    
    # 随机波动
    temp_noise = np.random.normal(0, 2, len(df))
    
    df['temperature'] = temp_annual + temp_daily + temp_noise
    
    # 添加湿度数据 (%)
    # 杭州湿度较高，年平均相对湿度约为70-80%
    
    # 基础湿度模式
    humidity_base = 75 + np.sin(2 * np.pi * df['dayofyear'] / 365) * 10
    
    # 与降雨相关的湿度增加
    humidity_rain = df['rainfall'] * 1.5
    
    # 日内湿度变化 (通常早晨最高，下午最低)
    humidity_daily = -np.sin(2 * np.pi * (df['hour'] - 4) / 24) * 5
    
    # 随机波动
    humidity_noise = np.random.normal(0, 5, len(df))
    
    df['humidity'] = humidity_base + humidity_daily + humidity_noise + humidity_rain
    df['humidity'] = np.clip(df['humidity'], 30, 100)  # 湿度范围限制在30-100%
    
    # 添加风速数据 (m/s)
    # 杭州平均风速约为2-3 m/s
    
    # 基础风速
    wind_base = np.random.gamma(2, 1, len(df))
    
    # 台风期间的强风
    for typhoon_date in typhoon_dates:
        duration = random.randint(48, 96)  # 小时
        for hour in range(duration):
            current_time = typhoon_date + timedelta(hours=hour)
            if current_time in df.index:
                idx = df.index.get_loc(current_time)
                # 台风期间的强风，最高可达30m/s
                if hour < duration / 3:
                    wind_intensity = random.uniform(10, 30) * (hour / (duration / 3))
                else:
                    wind_intensity = random.uniform(10, 30) * ((duration - hour) / (duration * 2/3))
                
                if idx < len(wind_base):
                    wind_base[idx] = max(wind_base[idx], wind_intensity)
    
    df['wind_speed'] = wind_base
    
    # 添加气压数据 (hPa)
    # 杭州平均气压约为1013 hPa
    
    # 基础气压
    pressure_base = np.random.normal(1013, 5, len(df))
    
    # 台风期间的低气压
    for typhoon_date in typhoon_dates:
        duration = random.randint(48, 96)  # 小时
        for hour in range(duration):
            current_time = typhoon_date + timedelta(hours=hour)
            if current_time in df.index:
                idx = df.index.get_loc(current_time)
                # 台风中心气压可低至960 hPa
                if hour < duration / 3:
                    pressure_drop = random.uniform(20, 50) * (hour / (duration / 3))
                else:
                    pressure_drop = random.uniform(20, 50) * ((duration - hour) / (duration * 2/3))
                
                if idx < len(pressure_base):
                    pressure_base[idx] = pressure_base[idx] - pressure_drop
    
    df['air_pressure'] = pressure_base
    
    # 添加水质指标 (浊度，单位: NTU)
    # 正常情况下钱塘江浊度约为10-50 NTU
    
    # 基础浊度
    turbidity_base = np.random.gamma(3, 5, len(df)) + 10
    
    # 降雨导致的浊度增加 (滞后效应)
    for i in range(len(df) - 24):
        # 过去24小时的降雨量影响当前浊度
        rain_sum = df['rainfall'].iloc[i:i+24].sum()
        if rain_sum > 10:  # 只有明显降雨才会影响浊度
            turbidity_increase = rain_sum * 0.5
            turbidity_base[i+24:i+72] = turbidity_base[i+24:i+72] + turbidity_increase * np.exp(-np.arange(48)/24)
    
    # 台风期间的高浊度
    for typhoon_date in typhoon_dates:
        duration = random.randint(72, 144)  # 小时
        for hour in range(duration):
            current_time = typhoon_date + timedelta(hours=hour)
            if current_time in df.index:
                idx = df.index.get_loc(current_time)
                # 台风期间浊度可高达500 NTU
                if hour < duration / 3:
                    turbidity_increase = random.uniform(100, 500) * (hour / (duration / 3))
                else:
                    turbidity_increase = random.uniform(100, 500) * ((duration - hour) / (duration * 2/3))
                
                if idx < len(turbidity_base):
                    turbidity_base[idx] = max(turbidity_base[idx], turbidity_increase)
    
    df['turbidity'] = turbidity_base
    
    # 添加水流速度 (m/s)
    # 钱塘江平均流速约为1-2 m/s
    
    # 基础流速与水位相关
    flow_base = df['water_level'] * 0.3 + np.random.normal(1, 0.2, len(df))
    
    # 台风期间的高流速
    for typhoon_date in typhoon_dates:
        duration = random.randint(72, 120)  # 小时
        for hour in range(duration):
            current_time = typhoon_date + timedelta(hours=hour)
            if current_time in df.index:
                idx = df.index.get_loc(current_time)
                # 台风期间流速可达5 m/s
                if hour < duration / 3:
                    flow_increase = random.uniform(1, 3) * (hour / (duration / 3))
                else:
                    flow_increase = random.uniform(1, 3) * ((duration - hour) / (duration * 2/3))
                
                if idx < len(flow_base):
                    flow_base[idx] = flow_base[idx] + flow_increase
    
    df['flow_speed'] = flow_base
    
    # 添加预警标志
    # 水位超过警戒线(假设为6米)时标记为预警
    df['warning'] = (df['water_level'] > 6.0).astype(int)
    
    # 删除辅助列
    df = df.drop(['year', 'month', 'day', 'hour', 'dayofyear'], axis=1)
    
    return df

def save_data_to_csv(df, filename='qiantang_river_data.csv'):
    """将生成的数据保存为CSV文件"""
    # 确保目录存在
    directory = os.path.dirname(filename)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
        
    df.to_csv(filename)
    print(f"数据已保存至 {filename}")
    
    # 输出数据统计信息
    print("\n数据统计信息:")
    print(f"数据时间范围: {df.index.min()} 至 {df.index.max()}")
    print(f"数据点数量: {len(df)}")
    print(f"预警事件数量: {df['warning'].sum()}")
    print("\n各列统计数据:")
    print(df.describe())

def plot_sample_data(df, days=30):
    """绘制样本数据图表"""
    # 选择一个月的数据进行可视化
    sample = df.iloc[:24*days]
    
    plt.figure(figsize=(15, 12))
    
    # 水位图
    plt.subplot(4, 1, 1)
    plt.plot(sample.index, sample['water_level'])
    plt.title('钱塘江水位 (米)')
    plt.grid(True)
    
    # 降雨量图
    plt.subplot(4, 1, 2)
    plt.bar(sample.index, sample['rainfall'], width=0.01, color='blue', alpha=0.7)
    plt.title('降雨量 (mm/小时)')
    plt.grid(True)
    
    # 温度图
    plt.subplot(4, 1, 3)
    plt.plot(sample.index, sample['temperature'], color='red')
    plt.title('温度 (°C)')
    plt.grid(True)
    
    # 风速图
    plt.subplot(4, 1, 4)
    plt.plot(sample.index, sample['wind_speed'], color='green')
    plt.title('风速 (m/s)')
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('qiantang_river_data_sample.png')
    plt.close()
    print("样本数据图表已保存至 qiantang_river_data_sample.png")

def main():
    """主函数"""
    print("开始生成钱塘江流域水位数据...")
    df = generate_qiantang_river_data()
    
    # 保存数据
    save_data_to_csv(df, 'f:/桌面/Projects/river_data/qiantang_river_data.csv')
    
    # 绘制样本数据图表
    plot_sample_data(df)
    
    print("数据生成完成！")

if __name__ == "__main__":
    main()