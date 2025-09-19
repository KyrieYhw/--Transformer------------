import os
import json
import pandas as pd
import re  # 添加这一行
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from openai import OpenAI

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False    # 用来正常显示负号

class CustomJSONEncoder(json.JSONEncoder):
    """自定义JSON编码器，处理不可序列化的对象"""
    def default(self, obj):
        if isinstance(obj, (datetime, pd.Timestamp)):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        return super().default(obj)

class AliyunQwenAPI:
    def __init__(self, api_key=None):
        """
        初始化阿里云百炼API客户端。
        :param api_key: API密钥。如果未提供，将尝试从环境变量 DASHSCOPE_API_KEY 读取。
        """
        # 您的API Key可以在这里找到: https://dashscope.console.aliyun.com/apiKey
        resolved_api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        if not resolved_api_key:
            raise ValueError("未提供DashScope API Key。请通过参数或环境变量 DASHSCOPE_API_KEY 设置。")
        
        self.client = OpenAI(
            api_key=resolved_api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

    def generate_water_level_analysis(self, current_data, model_predictions, historical_data, weather_data, model="qwen-plus"):
        """
        调用Qwen模型生成水位预测分析建议。
        """
        print("正在调用Qwen模型生成水位预测分析...")
        prompt = f"""
        作为一个智能水位预测系统专家，请根据以下实时和预测数据，生成一份详细、可操作的水位分析报告。
        目标是提供准确的水情分析、预警信息和应对建议，确保防汛安全和水资源管理。

        ---
        ### 1. 当前水文数据:
        - 当前水位: {current_data['water_level']} 米
        - 警戒水位: {current_data['warning_level']} 米
        - 流速: {current_data.get('flow_speed', '未知')} m/s
        - 下游影响区域: {json.dumps(current_data['downstream_areas'], ensure_ascii=False)}

        ### 2. 未来水位预测:
        - 24小时内最高预测水位: {model_predictions['max_predicted_level']} 米
        - 预计达到峰值时间: {model_predictions['time_to_peak']} 小时后
        - 水位变化趋势: {model_predictions['trend_description']}
        - 预测置信度: {model_predictions['confidence']}

        ### 3. 历史水位数据:
        - 近期最高水位: {historical_data['recent_max']} 米 (发生于 {historical_data['recent_max_time']})
        - 同期历史平均水位: {historical_data['seasonal_average']} 米
        - 历史警戒次数: {historical_data['historical_warnings']} 次

        ### 4. 天气预报数据:
        - 当前天气: {weather_data['current']['cur_weather']}
        - 当前温度: {weather_data['current']['temperature']}
        - 当前湿度: {weather_data['current']['humidity']}
        - 风向风力: {weather_data['current']['wind_direction']} {weather_data['current']['wind_level']}
        - 未来天气预报: {weather_data['forecast_summary']}
        ---

        请在你的分析中包含以下几个方面：
        1. **水情综合分析**: 根据当前水位、流速和预测趋势，判断当前水文过程类型（涨水段、洪峰、回落段、基流期）。
        2. **预警信息**: 是否需要发布预警？预警级别和原因是什么？
        3. **异常诊断**: 是否存在异常水位变化？可能的原因是什么？
        4. **应对建议**: 为值守人员提供具体的应对措施和操作建议。
        5. **标准操作程序(SOP)**: 根据当前情况，列出应遵循的标准操作程序清单。
        6. **应急通知模板**: 如需发布预警，提供一份简短的应急短信/工单模板。

        请以清晰、结构化的方式提供你的分析报告，确保内容专业、准确且易于理解。
        """
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "你是一个智能水位预测系统专家，擅长水文分析和防汛预警。"},
                    {"role": "user", "content": prompt}
                ]
            )
            analysis = response.choices[0].message.content
            print("成功获取水位分析报告。")
            return analysis
        except Exception as e:
            print(f"调用Qwen API 时发生异常: {e}")
            raise e

    def generate_scenario_analysis(self, water_data, hydrological_process, weather_forecast, model="qwen-plus"):
        """
        根据水文过程类型生成针对性的情景分析报告。
        """
        print(f"正在为{hydrological_process}水文过程生成情景分析...")
        
        prompt = f"""
        作为水文分析专家，请针对当前"{hydrological_process}"水文过程，生成一份详细的情景分析报告。
        
        ---
        ### 1. 当前水文数据:
        - 当前水位: {water_data['water_level']} 米
        - 警戒水位: {water_data['warning_level']} 米
        - 流速: {water_data.get('flow_speed', '未知')} m/s
        - 下游影响区域: {json.dumps(water_data['downstream_areas'], ensure_ascii=False)}
        
        ### 2. 天气预报:
        - 当前天气: {weather_forecast['current']['cur_weather']}
        - 当前温度: {weather_forecast['current']['temperature']}
        - 未来天气: {weather_forecast['forecast_summary']}
        ---
        
        请根据"{hydrological_process}"的特点，提供以下分析:
        
        1. **过程特征分析**: 详细描述当前水文过程的典型特征和发展趋势。
        2. **关键风险点**: 识别此类水文过程中的主要风险点和关注指标。
        3. **预期演变**: 基于历史数据和天气预报，预测水情可能的演变路径。
        4. **应对策略**: 针对此类水文过程的专门应对策略和预案。
        5. **监测重点**: 建议重点监测的指标和频率。
        
        请提供专业、详细且有针对性的分析，帮助值守人员更好地理解和应对当前水文情况。
        """
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "你是一个专业的水文分析专家，擅长针对不同水文过程进行情景分析。"},
                    {"role": "user", "content": prompt}
                ]
            )
            scenario_analysis = response.choices[0].message.content
            print(f"成功获取{hydrological_process}情景分析报告。")
            return scenario_analysis
        except Exception as e:
            print(f"调用Qwen API 生成情景分析时发生异常: {e}")
            raise e

    def generate_emergency_notification(self, water_level, prediction, warning_level, affected_areas, model="qwen-plus"):
        """
        生成应急通知和工单。
        """
        print("正在生成应急通知...")
        
        prompt = f"""
        请根据以下水情信息，生成一份简洁、清晰的应急通知和工单。
        
        ---
        ### 水情信息:
        - 当前水位: {water_level} 米
        - 预测变化: {prediction}
        - 预警级别: {warning_level}
        - 可能受影响区域: {json.dumps(affected_areas, ensure_ascii=False)}
        ---
        
        请提供:
        
        1. **应急短信通知**: 140字以内，包含关键信息和简要指示。
        2. **工作人员工单**: 包含详细情况、具体任务分配和操作指南。
        
        确保信息准确、语言简洁有力，避免引起不必要的恐慌。
        """
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "你是一个应急通知专家，擅长编写清晰、准确的水情预警信息。"},
                    {"role": "user", "content": prompt}
                ]
            )
            notification = response.choices[0].message.content
            print("成功生成应急通知。")
            return notification
        except Exception as e:
            print(f"调用Qwen API 生成应急通知时发生异常: {e}")
            raise e

def load_water_level_data(file_path):
    """加载水位预测数据"""
    try:
        df = pd.read_csv(file_path, parse_dates=['datetime'])
        print(f"成功加载水位数据，共{len(df)}条记录")
        return df
    except Exception as e:
        print(f"加载水位数据失败: {e}")
        raise e

def load_weather_data(file_path):
    """加载天气数据"""
    try:
        # 尝试不同的编码方式
        encodings = ['utf-8', 'gbk', 'gb2312', 'gb18030', 'latin1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                    weather_data = json.loads(content)
                    print(f"成功使用 {encoding} 编码解析JSON!")
                    break
            except UnicodeDecodeError:
                continue
            except json.JSONDecodeError:
                continue
        else:
            # 如果所有编码都失败，尝试二进制方式读取
            with open(file_path, 'rb') as f:
                content = f.read()
                # 尝试不同的解码方式
                for encoding in encodings:
                    try:
                        decoded = content.decode(encoding)
                        weather_data = json.loads(decoded)
                        print(f"成功使用二进制+{encoding}解码方式解析JSON!")
                        break
                    except UnicodeDecodeError:
                        continue
                    except json.JSONDecodeError:
                        continue
                else:
                    raise Exception("无法解析JSON文件")
        
        # 添加天气预报摘要
        forecast_summary = []
        for day in weather_data.get('forcast', []):
            forecast_summary.append(f"{day['date']} {day['weather']} {day['low']}-{day['high']}℃")
        
        weather_data['forecast_summary'] = '，'.join(forecast_summary)
        print("成功加载天气数据")
        return weather_data
    except Exception as e:
        print(f"加载天气数据失败: {e}")
        
    except Exception as e:
        print(f"加载天气数据失败: {e}")
        raise e

def analyze_water_level_trend(water_level_df):
    """分析水位趋势并生成预测摘要"""
    # 计算最大预测水位及其时间
    max_level_row = water_level_df.loc[water_level_df['predicted_water_level'].idxmax()]
    max_level = max_level_row['predicted_water_level']
    max_level_time = max_level_row['datetime']
    
    # 计算当前时间（使用数据中的第一个时间点作为"当前"）
    current_time = water_level_df['datetime'].min()
    
    # 计算达到峰值的时间（小时）
    time_to_peak = (max_level_time - current_time).total_seconds() / 3600
    
    # 计算水位变化趋势
    first_level = water_level_df.iloc[0]['predicted_water_level']
    last_level = water_level_df.iloc[-1]['predicted_water_level']
    
    if last_level > first_level * 1.1:
        trend = "显著上涨"
    elif last_level > first_level * 1.05:
        trend = "缓慢上涨"
    elif last_level < first_level * 0.9:
        trend = "显著下降"
    elif last_level < first_level * 0.95:
        trend = "缓慢下降"
    else:
        trend = "相对稳定"
    
    # 生成预测摘要
    predictions = {
        'max_predicted_level': round(max_level, 2),
        'time_to_peak': round(time_to_peak, 1),
        'trend_description': trend,
        'confidence': '高' if len(water_level_df) >= 24 else '中',
        'water_level_change': round(last_level - first_level, 2)
    }
    
    return predictions

def determine_hydrological_process(water_level_df, current_level, warning_level):
    """确定当前水文过程类型"""
    # 获取水位变化趋势
    first_level = water_level_df.iloc[0]['predicted_water_level']
    last_level = water_level_df.iloc[-1]['predicted_water_level']
    level_change = last_level - first_level
    
    # 判断水文过程类型
    if level_change > 0.5:  # 水位快速上涨
        return "涨水段"
    elif level_change > 0.2:  # 水位缓慢上涨
        return "涨水段"
    elif level_change < -0.3:  # 水位下降
        return "回落段"
    elif current_level > warning_level * 0.9:  # 水位接近或超过警戒线
        return "洪峰"
    else:
        return "基流期"

def generate_historical_data():
    """生成模拟的历史数据（实际应用中应从数据库获取）"""
    return {
        'recent_max': 5.9,
        'recent_max_time': '2025-09-10',
        'seasonal_average': 4.5,
        'historical_warnings': 3
    }

def integrate_water_level_system(current_data, model_predictions, historical_data, weather_data, qwen_api):
    """
    集成水位预测系统，提供全面的水情分析和决策支持。
    """
    print("正在集成水位预测系统分析...")
    
    # 1. 获取基础水位分析报告
    water_analysis = qwen_api.generate_water_level_analysis(
        current_data,
        model_predictions,
        historical_data,
        weather_data
    )
    
    # 2. 判断当前水文过程类型
    hydrological_process = determine_hydrological_process(
        pd.DataFrame({
            'predicted_water_level': [current_data['water_level'], model_predictions['max_predicted_level']]
        }),
        current_data['water_level'],
        current_data['warning_level']
    )
    
    # 3. 生成针对性的情景分析
    scenario_analysis = qwen_api.generate_scenario_analysis(
        current_data,
        hydrological_process,
        weather_data
    )
    
    # 4. 质量检查与异常诊断
    # 检查预测结果是否异常
    is_anomaly = False
    anomaly_reason = ""
    if abs(model_predictions['water_level_change']) > 2.0:  # 水位变化过大
        is_anomaly = True
        anomaly_reason = "水位预测变化异常，可能存在模型误差或极端天气影响"
    
    # 5. 生成应急通知（如果需要）
    emergency_notification = None
    if current_data['water_level'] > current_data['warning_level'] or model_predictions['max_predicted_level'] > current_data['warning_level']:
        warning_level = "黄色预警" if current_data['water_level'] < current_data['warning_level'] * 1.2 else "红色预警"
        emergency_notification = qwen_api.generate_emergency_notification(
            current_data['water_level'],
            f"预计{model_predictions['time_to_peak']}小时内上涨至{model_predictions['max_predicted_level']}米",
            warning_level,
            current_data['downstream_areas']
        )
    
    # 6. 整合所有分析结果
    integrated_result = {
        "water_analysis": water_analysis,
        "hydrological_process": hydrological_process,
        "scenario_analysis": scenario_analysis,
        "is_anomaly": is_anomaly,
        "anomaly_reason": anomaly_reason,
        "emergency_notification": emergency_notification
    }
    
    return integrated_result

def visualize_water_level_prediction(water_level_df, output_path='water_level_prediction.png'):
    """可视化水位预测结果"""
    plt.figure(figsize=(12, 6))
    
    # 绘制预测水位
    plt.plot(water_level_df['datetime'], water_level_df['predicted_water_level'], 'r-', marker='o', markersize=3, label='预测水位')
    
    # 添加警戒水位线（示例值，实际应用中应从配置获取）
    warning_level = 5.5
    plt.axhline(y=warning_level, color='orange', linestyle='--', label=f'警戒水位 ({warning_level}m)')
    
    # 添加危险水位线
    danger_level = 6.0
    plt.axhline(y=danger_level, color='red', linestyle='--', label=f'危险水位 ({danger_level}m)')
    
    # 设置图表属性
    plt.title('钱塘江水位预测 (未来48小时)')
    plt.xlabel('时间')
    plt.ylabel('水位 (米)')
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # 保存图表
    plt.savefig(output_path)
    plt.close()
    print(f"水位预测可视化已保存至 {output_path}")

def main():
    """主函数"""
    print("=== 钱塘江水位预测决策系统 ===")
    
    # 1. 加载数据
    water_level_df = load_water_level_data('f:/桌面/Projects/future_water_level_prediction.csv')
    weather_data = load_weather_data('f:/桌面/Projects/weather_.json')
    
    # 2. 分析水位趋势
    model_predictions = analyze_water_level_trend(water_level_df)
    
    # 3. 准备当前水位数据
    current_data = {
        'water_level': water_level_df.iloc[0]['predicted_water_level'],
        'warning_level': 5.5,  # 示例警戒水位
        'flow_speed': 1.8,     # 示例流速
        'downstream_areas': ['杭州市下城区', '杭州市江干区', '萧山区北部']
    }
    
    # 4. 获取历史数据
    historical_data = generate_historical_data()
    
    # 5. 可视化水位预测
    visualize_water_level_prediction(water_level_df, 'f:/桌面/Projects/water_level_prediction.png')
    
    # 6. 初始化Qwen API客户端
    api_key = "sk-d623078749ec42c5bb90b501459ec38a"  # 实际API密钥
    qwen_api = AliyunQwenAPI(api_key=api_key)
    
    # 7. 集成分析并生成报告
    result = integrate_water_level_system(
        current_data,
        model_predictions,
        historical_data,
        weather_data,
        qwen_api
    )
    
    # 8. 输出结果
    print("\n=== 水情分析报告 ===")
    print(result['water_analysis'])
    
    print("\n=== 水文过程类型 ===")
    print(f"当前水文过程: {result['hydrological_process']}")
    
    print("\n=== 情景分析 ===")
    print(result['scenario_analysis'])
    
    if result['is_anomaly']:
        print("\n=== 异常警告 ===")
        print(result['anomaly_reason'])
    
    if result['emergency_notification']:
        print("\n=== 应急通知 ===")
        print(result['emergency_notification'])
    
    print("\n系统分析完成！")

if __name__ == "__main__":
    main()