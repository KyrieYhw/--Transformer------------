<template>
  <div class="app-container">
    <header class="header">
      <h1>钱塘江流域水位预测系统</h1>
    </header>
    
    <main class="main-content">
      <div class="dashboard">
        <!-- 一级界面：当前水位和预测水位 -->
        <section class="water-level-section">
          <h2>水位监测与预测</h2>
          <div class="water-level-container">
            <div class="current-level">
              <h3>当前水位</h3>
              <div class="level-value">{{ currentWaterLevel }} 米</div>
              <div class="level-status" :class="waterLevelStatusClass">
                {{ waterLevelStatus }}
              </div>
            </div>
            
            <div class="prediction-chart">
              <h3>未来48小时水位预测</h3>
              <!-- 使用iframe替代img标签 -->
              <iframe :src="waterLevelChartUrl" class="chart-iframe" frameborder="0"></iframe>
            </div>
          </div>
        </section>
        
        <!-- 添加天气信息部分 -->
        <section class="weather-section">
          <h2>当前天气状况</h2>
          <div class="weather-container">
            <img :src="weatherImageUrl" alt="天气状况" class="weather-image" />
          </div>
        </section>
        
        <!-- 导航卡片 -->
        <section class="navigation-cards">
          <div class="nav-card" @click="navigateTo('llm-analysis')">
            <h3>LLM水情分析</h3>
            <p>查看AI生成的水情分析报告和预警信息</p>
            <div class="card-icon">
              <i class="fas fa-brain"></i>
            </div>
          </div>
          
          <div class="nav-card" @click="navigateTo('map-view')">
            <h3>流域地图</h3>
            <p>查看钱塘江流域地图和水位监测点</p>
            <div class="card-icon">
              <i class="fas fa-map-marked-alt"></i>
            </div>
          </div>
        </section>
      </div>
    </main>
    
    <!-- 二级界面 -->
    <div v-if="currentView === 'llm-analysis'" class="secondary-view">
      <LlmAnalysisView @close="closeSecondaryView" />
    </div>
    
    <div v-if="currentView === 'map-view'" class="secondary-view">
      <MapView @close="closeSecondaryView" />
    </div>
    
    <footer class="footer">
      <p>© 2025 钱塘江流域水位预测系统</p>
    </footer>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue';
import LlmAnalysisView from './views/LlmAnalysisView.vue';
import MapView from './views/MapView.vue';

export default {
  name: 'App',
  components: {
    LlmAnalysisView,
    MapView
  },
  setup() {
    const waterLevelData = ref([]);
    const currentWaterLevel = ref(0);
    const currentView = ref(null);
    const waterLevelChartUrl = ref('');
    const weatherImageUrl = ref(''); // 添加天气图片URL
    
    // 获取水位数据
    const fetchWaterLevelData = async () => {
      try {
        // 实际应用中应该从API获取数据
        // 这里我们模拟从CSV文件读取的数据
        const data = [
          { datetime: '2025-09-17 00:00:00', predicted_water_level: 4.915035 },
          { datetime: '2025-09-17 12:00:00', predicted_water_level: 5.542969 },
          { datetime: '2025-09-18 00:00:00', predicted_water_level: 5.545991 }
        ];
        
        waterLevelData.value = data;
        currentWaterLevel.value = data[0].predicted_water_level;
        
        // 修正图片路径，使用HTML图表和天气图片
        waterLevelChartUrl.value = '/public/water_level_chart.html';
        weatherImageUrl.value = '/public/weather_.png';
      } catch (error) {
        console.error('获取水位数据失败:', error);
      }
    };
    
    // 计算水位状态
    const waterLevelStatus = computed(() => {
      const level = currentWaterLevel.value;
      if (level >= 6.0) return '危险水位';
      if (level >= 5.5) return '警戒水位';
      if (level >= 5.0) return '注意水位';
      return '正常水位';
    });
    
    // 计算水位状态对应的CSS类
    const waterLevelStatusClass = computed(() => {
      const level = currentWaterLevel.value;
      if (level >= 6.0) return 'danger';
      if (level >= 5.5) return 'warning';
      if (level >= 5.0) return 'caution';
      return 'normal';
    });
    
    // 导航到二级界面
    const navigateTo = (view) => {
      currentView.value = view;
    };
    
    // 关闭二级界面
    const closeSecondaryView = () => {
      currentView.value = null;
    };
    
    onMounted(() => {
      fetchWaterLevelData();
    });
    
    return {
      currentWaterLevel,
      waterLevelData,
      waterLevelStatus,
      waterLevelStatusClass,
      waterLevelChartUrl,
      weatherImageUrl, // 添加到返回值
      currentView,
      navigateTo,
      closeSecondaryView
    };
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Microsoft YaHei', Arial, sans-serif;
  background-color: #f5f7fa;
  color: #333;
}

.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.header {
  background: linear-gradient(135deg, #1976d2, #0d47a1);
  color: white;
  padding: 1rem 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.main-content {
  flex: 1;
  padding: 2rem;
}

.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.water-level-section {
  background-color: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  margin-bottom: 2rem;
}

.water-level-container {
  display: flex;
  flex-wrap: wrap;
  gap: 2rem;
  margin-top: 1rem;
}

.current-level {
  flex: 1;
  min-width: 250px;
  padding: 1.5rem;
  border-radius: 8px;
  background-color: #f9f9f9;
  text-align: center;
}

.level-value {
  font-size: 3rem;
  font-weight: bold;
  margin: 1rem 0;
}

.level-status {
  display: inline-block;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-weight: bold;
}

.level-status.normal {
  background-color: #4caf50;
  color: white;
}

.level-status.caution {
  background-color: #ff9800;
  color: white;
}

.level-status.warning {
  background-color: #ff5722;
  color: white;
}

.level-status.danger {
  background-color: #f44336;
  color: white;
}

.prediction-chart {
  flex: 2;
  min-width: 300px;
}

.chart-image {
  width: 100%;
  max-height: 400px;
  object-fit: contain;
  margin-top: 1rem;
  border-radius: 8px;
  border: 1px solid #eee;
}

.navigation-cards {
  display: flex;
  flex-wrap: wrap;
  gap: 2rem;
}

.nav-card {
  flex: 1;
  min-width: 250px;
  background-color: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  position: relative;
  overflow: hidden;
}

.nav-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 5px 15px rgba(0,0,0,0.1);
}

.card-icon {
  position: absolute;
  bottom: 1rem;
  right: 1rem;
  font-size: 2rem;
  opacity: 0.2;
}

.secondary-view {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: white;
  z-index: 100;
  overflow-y: auto;
}

.footer {
  background-color: #333;
  color: white;
  text-align: center;
  padding: 1rem;
  margin-top: 2rem;
}

/* 添加iframe样式 */
.chart-iframe {
  width: 100%;
  height: 500px;
  border: none;
  border-radius: 4px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

/* 添加天气部分的样式 */
.weather-section {
  background-color: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  margin-bottom: 2rem;
}

.weather-container {
  display: flex;
  justify-content: center;
  margin-top: 1rem;
}

.weather-image {
  max-width: 100%;
  height: auto;
  border-radius: 4px;
}
</style>