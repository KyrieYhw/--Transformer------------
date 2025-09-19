class AliyunQwenAPI:
    def __init__(self, api_key=None):
        """
        初始化阿里云百炼API客户端。
        :param api_key: sk-d623078749ec42c5bb90b501459ec38a  。如果未提供，将尝试从环境变量 DASHSCOPE_API_KEY 读取。
        """
        # 您的API Key可以在这里找到: https://dashscope.console.aliyun.com/apiKey
        resolved_api_key = api_key or os.getenv("sk-d623078749ec42c5bb90b501459ec38a")
        if not resolved_api_key:
            raise ValueError("未提供DashScope API Key。请通过参数或环境变量 DASHSCOPE_API_KEY 设置。")
        
        self.client = OpenAI(
            api_key=resolved_api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

    def generate_water_level_analysis(self, current_data, model_predictions, historical_data, weather_data, model="qwen-plus"):
        """
        调用Qwen模型生成水位预测分析和建议。
        """
        print("正在调用Qwen模型生成水位预测分析...")
        prompt = f"""
        作为一个智能水位预测系统专家，请根据以下实时和预测数据，生成一份详细、可操作的水位分析报告。
        目标是提供准确的水情分析、预警信息和应对建议，确保防汛安全和水资源管理。

        ---
        ### 1. 当前水文数据:
        {json.dumps(current_data, indent=2, ensure_ascii=False, cls=CustomJSONEncoder)}

        ### 2. 未来水位预测 (基于Transformer模型):
        {json.dumps(model_predictions, indent=2, ensure_ascii=False, cls=CustomJSONEncoder)}

        ### 3. 历史水位数据:
        {json.dumps(historical_data, indent=2, ensure_ascii=False, cls=CustomJSONEncoder)}

        ### 4. 天气预报数据:
        {json.dumps(weather_data, indent=2, ensure_ascii=False, cls=CustomJSONEncoder)}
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
        
        参数:
        water_data: 水位、流速等水文数据
        hydrological_process: 水文过程类型（涨水段、洪峰、回落段、基流期）
        weather_forecast: 未来天气预报数据
        """
        print(f"正在为{hydrological_process}水文过程生成情景分析...")
        
        prompt = f"""
        作为水文分析专家，请针对当前"{hydrological_process}"水文过程，生成一份详细的情景分析报告。
        
        ---
        ### 1. 当前水文数据:
        {json.dumps(water_data, indent=2, ensure_ascii=False, cls=CustomJSONEncoder)}
        
        ### 2. 天气预报:
        {json.dumps(weather_forecast, indent=2, ensure_ascii=False, cls=CustomJSONEncoder)}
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
        
        参数:
        water_level: 当前水位
        prediction: 预测水位变化
        warning_level: 预警级别
        affected_areas: 可能受影响区域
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

# --- 水位预测系统集成逻辑 ---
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
    # 这里可以基于水位变化率、流速等判断水文过程类型
    # 简化示例，实际应用中应使用更复杂的逻辑
    water_level_change = model_predictions["water_level_change"]
    current_level = current_data["water_level"]
    
    if water_level_change > 0.5:  # 水位快速上涨
        hydrological_process = "涨水段"
    elif water_level_change > 0.2:  # 水位缓慢上涨
        hydrological_process = "涨水段"
    elif water_level_change < -0.3:  # 水位下降
        hydrological_process = "回落段"
    elif current_level > current_data["warning_level"]:  # 水位高于警戒线
        hydrological_process = "洪峰"
    else:
        hydrological_process = "基流期"
    
    # 3. 生成针对性的情景分析
    scenario_analysis = qwen_api.generate_scenario_analysis(
        current_data,
        hydrological_process,
        weather_data["forecast"]
    )
    
    # 4. 质量检查与异常诊断
    # 检查预测结果是否异常（简化示例）
    is_anomaly = False
    anomaly_reason = ""
    if abs(water_level_change) > 2.0:  # 水位变化过大
        is_anomaly = True
        anomaly_reason = "水位预测变化异常，可能存在模型误差或极端天气影响"
    
    # 5. 生成应急通知（如果需要）
    emergency_notification = None
    if current_level > current_data["warning_level"] or model_predictions["max_predicted_level"] > current_data["warning_level"]:
        warning_level = "黄色预警" if current_level < current_data["warning_level"] * 1.2 else "红色预警"
        emergency_notification = qwen_api.generate_emergency_notification(
            current_level,
            f"预计{model_predictions['time_to_peak']}小时内上涨至{model_predictions['max_predicted_level']}米",
            warning_level,
            current_data["downstream_areas"]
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
