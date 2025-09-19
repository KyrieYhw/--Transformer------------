<template>
  <div class="llm-analysis-view">
    <div class="view-header">
      <button class="back-button" @click="$emit('close')">
        <i class="fas fa-arrow-left"></i> 返回
      </button>
      <h2>水情分析报告</h2>
    </div>
    
    <div class="analysis-content">
      <div class="analysis-section">
        <h3>水情综合分析</h3>
        <div class="analysis-card">
          <div class="process-type">
            <span class="label">当前水文过程:</span>
            <span class="value">{{ hydrologicalProcess }}</span>
          </div>
          <div class="analysis-text" v-html="formatAnalysisText(waterAnalysis)"></div>
        </div>
      </div>
      
      <div class="analysis-section" v-if="scenarioAnalysis">
        <h3>情景分析</h3>
        <div class="analysis-card">
          <div class="analysis-text" v-html="formatAnalysisText(scenarioAnalysis)"></div>
        </div>
      </div>
      
      <div class="analysis-section warning" v-if="isAnomaly">
        <h3>异常警告</h3>
        <div class="analysis-card warning">
          <div class="analysis-text">{{ anomalyReason }}</div>
        </div>
      </div>
      
      <div class="analysis-section emergency" v-if="emergencyNotification">
        <h3>应急通知</h3>
        <div class="analysis-card emergency">
          <div class="analysis-text" v-html="formatAnalysisText(emergencyNotification)"></div>
        </div>
      </div>
    </div>
    
    <div class="interaction-section">
      <h3>水情咨询</h3>
      <div class="chat-container">
        <div class="chat-messages" ref="chatMessagesContainer">
          <div v-for="(message, index) in chatMessages" :key="index" 
               :class="['message', message.role === 'user' ? 'user-message' : 'ai-message']">
            <div class="message-content" v-html="formatAnalysisText(message.content)"></div>
          </div>
        </div>
        
        <div class="chat-input">
          <textarea 
            v-model="userInput" 
            placeholder="输入您关于水位预测的问题..." 
            @keyup.enter.prevent="sendMessage"
          ></textarea>
          <button @click="sendMessage" :disabled="isLoading">
            <i class="fas fa-paper-plane"></i>
            {{ isLoading ? '发送中...' : '发送' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, nextTick } from 'vue';

export default {
  name: 'LlmAnalysisView',
  emits: ['close'],
  setup() {
    const waterAnalysis = ref('');
    const hydrologicalProcess = ref('涨水段');
    const scenarioAnalysis = ref('');
    const isAnomaly = ref(false);
    const anomalyReason = ref('');
    const emergencyNotification = ref('');
    const chatMessages = ref([]);
    const userInput = ref('');
    const isLoading = ref(false);
    const chatMessagesContainer = ref(null);
    
    // 获取LLM分析结果
    const fetchAnalysisData = async () => {
      try {
        // 实际应用中应该从API获取数据
        // 这里我们模拟从Python脚本输出的数据
        
        waterAnalysis.value = `
## 水情综合分析

根据当前水位数据和预测趋势，钱塘江当前处于**涨水段**，水位呈现持续上涨趋势。当前水位为4.92米，低于警戒水位(5.5米)，但预计在未来12小时内水位将持续上涨，最高可达5.80米，将超过警戒水位。

### 主要影响因素:
- 上游降雨量增加
- 未来三天持续小雨天气
- 当前流速较快(1.8 m/s)

### 关键指标评估:
- 水位上涨速度: 中等
- 预警必要性: 高
- 影响范围: 杭州市下城区、江干区、萧山区北部
`;

        hydrologicalProcess.value = '涨水段';
        
        scenarioAnalysis.value = `
## 涨水段情景分析

### 过程特征分析
当前水文过程处于典型的涨水段，特点是水位持续上涨，流速增加。根据历史数据，此类涨水过程通常持续24-48小时，水位上涨速度为0.1-0.3米/小时。

### 关键风险点
1. 水位超过警戒线(5.5米)的时间点
2. 水位上涨速度突然加快的拐点
3. 下游低洼地区的排水能力

### 预期演变
根据天气预报和上游来水情况，预计水位将在未来12小时内超过警戒水位，并在36小时后达到峰值约5.8米，随后开始缓慢回落。

### 应对策略
1. 增加监测频率至每小时一次
2. 提前部署防汛物资至关键区域
3. 通知下游地区做好防汛准备
`;

        isAnomaly.value = false;
        anomalyReason.value = '';
        
        emergencyNotification.value = `
## 应急通知

### 预警短信
【钱塘江水情预警】当前水位4.92米，预计12小时内将超过警戒水位5.5米，请杭州市下城区、江干区、萧山区北部居民注意防范，关注后续通知。

### 工作人员工单
1. 立即启动黄色预警响应机制
2. 各区防汛办增派人员24小时值守
3. 准备沿江低洼地区的临时排水设备
4. 每2小时向市防汛指挥部报告水情变化
`;

        // 添加初始AI消息
        chatMessages.value = [{
          role: 'assistant',
          content: '您好，我是钱塘江水情分析助手。您可以向我咨询关于当前水位、预测趋势、防汛措施等问题。'
        }];
        
        console.log('初始化聊天消息:', chatMessages.value);
      } catch (error) {
        console.error('获取分析数据失败:', error);
      }
    };
    
    // 格式化分析文本，处理Markdown格式
    const formatAnalysisText = (text) => {
      if (!text) return '';
      
      // 简单的Markdown转HTML处理
      return text
        .replace(/##\s+(.*)/g, '<h2>$1</h2>')
        .replace(/###\s+(.*)/g, '<h3>$1</h3>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n\n/g, '<br><br>')
        .replace(/\n-\s+(.*)/g, '<br>• $1')
        .replace(/\n/g, '<br>'); // 确保所有换行都被转换
    };
    
    // 滚动到聊天底部
    const scrollToBottom = async () => {
      await nextTick();
      if (chatMessagesContainer.value) {
        chatMessagesContainer.value.scrollTop = chatMessagesContainer.value.scrollHeight;
      }
    };
    
    // 发送消息到LLM
    const sendMessage = async () => {
      if (!userInput.value.trim() || isLoading.value) return;
      
      const message = userInput.value.trim();
      userInput.value = '';
      
      console.log('发送消息:', message);
      
      // 添加用户消息到聊天记录
      chatMessages.value.push({
        role: 'user',
        content: message
      });
      
      // 滚动到底部
      await scrollToBottom();
      
      isLoading.value = true;
      
      try {
        console.log('处理用户问题中...');
        
        // 模拟API响应
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        // 根据用户问题生成相关的水情回复
        let response = '';
        const query = message.toLowerCase();
        
        if (query.includes('水位') || query.includes('预测')) {
          response = `根据当前数据分析，钱塘江水位呈现上涨趋势。当前水位为4.92米，预计在未来12小时内将超过警戒水位5.5米，最高可达5.80米。
      
      主要影响因素包括：
      • 上游降雨量增加
      • 未来三天持续小雨天气
      • 当前流速较快(1.8 m/s)
      
      建议密切关注水位变化，特别是杭州市下城区、江干区、萧山区北部地区需做好防汛准备。`;
        } else if (query.includes('防汛') || query.includes('措施')) {
          response = `针对当前水情，建议采取以下防汛措施：
      
      1. 增加监测频率至每小时一次
      2. 提前部署防汛物资至关键区域
      3. 通知下游地区做好防汛准备
      4. 低洼地区居民做好转移准备
      5. 加固堤防薄弱环节
      6. 准备沿江低洼地区的临时排水设备
      
      已启动黄色预警响应机制，各区防汛办已增派人员24小时值守。`;
        } else if (query.includes('天气') || query.includes('降雨')) {
          response = `未来三天天气预报：
      • 今天：小雨，气温18-24℃，降水概率80%
      • 明天：小雨转阴，气温17-23℃，降水概率60%
      • 后天：多云，气温16-25℃，降水概率30%
      
      降雨将对水位产生持续影响，预计降雨量为20-30mm，将导致水位持续上涨。`;
        } else {
          response = `您好，我是钱塘江水情分析助手。您的问题"${message}"我已收到。
      
      根据当前水情数据，钱塘江处于涨水段，水位呈现持续上涨趋势。如果您想了解更具体的信息，可以询问：
      • 当前水位和预测趋势
      • 防汛措施和建议
      • 影响水位的天气因素
      • 特定区域的水情状况
      
      请问您需要了解哪方面的具体信息？`;
        }
        
        console.log('生成回复:', response);
        
        // 添加AI回复到聊天记录
        chatMessages.value.push({
          role: 'assistant',
          content: response
        });
        
        console.log('当前聊天记录:', chatMessages.value);
        
        // 滚动到底部
        await scrollToBottom();
      } catch (error) {
        console.error('处理消息失败:', error);
        
        // 添加错误消息
        chatMessages.value.push({
          role: 'assistant',
          content: '抱歉，处理您的请求时出现错误。请稍后再试。'
        });
        
        await scrollToBottom();
      } finally {
        isLoading.value = false;
      }
    };
    
    onMounted(() => {
      console.log('组件已挂载');
      fetchAnalysisData();
    });
    
    return {
      waterAnalysis,
      hydrologicalProcess,
      scenarioAnalysis,
      isAnomaly,
      anomalyReason,
      emergencyNotification,
      chatMessages,
      userInput,
      isLoading,
      sendMessage,
      formatAnalysisText,
      chatMessagesContainer
    };
  }
}
</script>

<style scoped>
.llm-analysis-view {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.view-header {
  display: flex;
  align-items: center;
  margin-bottom: 2rem;
  border-bottom: 1px solid #eee;
  padding-bottom: 1rem;
}

.back-button {
  background: none;
  border: none;
  font-size: 1rem;
  color: #1976d2;
  cursor: pointer;
  display: flex;
  align-items: center;
  margin-right: 1rem;
}

.back-button i {
  margin-right: 0.5rem;
}

.analysis-section {
  margin-bottom: 2rem;
}

.analysis-card {
  background-color: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  margin-top: 1rem;
}

.analysis-card.warning {
  background-color: #fff3e0;
  border-left: 4px solid #ff9800;
}

.analysis-card.emergency {
  background-color: #ffebee;
  border-left: 4px solid #f44336;
}

.process-type {
  display: flex;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #eee;
}

.process-type .label {
  font-weight: bold;
  margin-right: 0.5rem;
}

.process-type .value {
  background-color: #1976d2;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 16px;
  font-size: 0.9rem;
}

.analysis-text {
  line-height: 1.6;
}

.analysis-text h2 {
  font-size: 1.5rem;
  margin: 1rem 0;
  color: #1976d2;
}

.analysis-text h3 {
  font-size: 1.2rem;
  margin: 0.75rem 0;
  color: #333;
}

.interaction-section {
  margin-top: 3rem;
}

.chat-container {
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  overflow: hidden;
}

.chat-messages {
  height: 400px;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
}

.message {
  margin-bottom: 1rem;
  padding: 0.75rem 1rem;
  border-radius: 8px;
  max-width: 80%;
  word-break: break-word;
}

.user-message {
  background-color: #e3f2fd;
  margin-left: auto;
  text-align: right;
}

.ai-message {
  background-color: #f5f5f5;
  margin-right: auto;
}

.chat-input {
  display: flex;
  border-top: 1px solid #eee;
  padding: 1rem;
}

.chat-input textarea {
  flex: 1;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 0.75rem;
  resize: none;
  height: 80px;
  font-family: inherit;
}

.chat-input button {
  background-color: #1976d2;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 0 1.5rem;
  margin-left: 1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chat-input button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.chat-input button i {
  margin-right: 0.5rem;
}
</style>