<template>
  <div class="map-view">
    <div class="view-header">
      <button class="back-button" @click="$emit('close')">
        <i class="fas fa-arrow-left"></i> 返回
      </button>
      <h2>钱塘江流域地图</h2>
    </div>
    
    <div class="map-controls">
      <div class="search-box">
        <input 
          type="text" 
          v-model="searchQuery" 
          placeholder="输入经纬度 (例如: 30.2, 120.1)" 
          @keyup.enter="searchLocation"
        />
        <button @click="searchLocation">
          <i class="fas fa-search"></i> 搜索
        </button>
      </div>
      
      <div class="zoom-controls">
        <button @click="zoomIn">
          <i class="fas fa-plus"></i>
        </button>
        <button @click="zoomOut">
          <i class="fas fa-minus"></i>
        </button>
        <button @click="resetView">
          <i class="fas fa-home"></i>
        </button>
      </div>
    </div>
    
    <div class="map-container" ref="mapContainer"></div>
    
    <div class="map-legend">
      <h3>水位状态</h3>
      <div class="legend-item">
        <span class="legend-color normal"></span>
        <span>正常水位 (&lt; 5.0米)</span>
      </div>
      <div class="legend-item">
        <span class="legend-color caution"></span>
        <span>注意水位 (5.0-5.5米)</span>
      </div>
      <div class="legend-item">
        <span class="legend-color warning"></span>
        <span>警戒水位 (5.5-6.0米)</span>
      </div>
      <div class="legend-item">
        <span class="legend-color danger"></span>
        <span>危险水位 (&gt; 6.0米)</span>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue';
// 注意：需要在index.html中添加Leaflet的CSS和JS引用

export default {
  name: 'MapView',
  emits: ['close'],
  setup() {
    const mapContainer = ref(null);
    const searchQuery = ref('');
    let map = null;
    let markers = [];
    
    // 初始化地图
    const initMap = () => {
      if (!window.L) {
        console.error('Leaflet库未加载');
        return;
      }
      
      // 创建地图实例
      map = L.map(mapContainer.value).setView([30.2, 120.1], 10);
      
      // 添加OpenStreetMap图层
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      }).addTo(map);
      
      // 添加钱塘江流域监测点
      const monitoringPoints = [
        { name: '杭州闸口', lat: 30.2, lng: 120.1, waterLevel: 4.92, status: 'normal' },
        { name: '萧山', lat: 30.15, lng: 120.25, waterLevel: 5.2, status: 'caution' },
        { name: '海宁', lat: 30.5, lng: 120.7, waterLevel: 5.6, status: 'warning' }
      ];
      
      // 为每个监测点添加标记
      monitoringPoints.forEach(point => {
        const markerColor = getMarkerColor(point.status);
        const marker = L.circleMarker([point.lat, point.lng], {
          radius: 8,
          fillColor: markerColor,
          color: '#000',
          weight: 1,
          opacity: 1,
          fillOpacity: 0.8
        }).addTo(map);
        
        // 添加弹出信息
        marker.bindPopup(`
          <strong>${point.name}</strong><br>
          水位: ${point.waterLevel} 米<br>
          状态: ${getStatusText(point.status)}
        `);
        
        markers.push(marker);
      });
    };
    
    // 根据状态获取标记颜色
    const getMarkerColor = (status) => {
      switch (status) {
        case 'normal': return '#4caf50';
        case 'caution': return '#ff9800';
        case 'warning': return '#f44336';
        case 'danger': return '#9c27b0';
        default: return '#4caf50';
      }
    };
    
    // 获取状态文本
    const getStatusText = (status) => {
      switch (status) {
        case 'normal': return '正常水位';
        case 'caution': return '注意水位';
        case 'warning': return '警戒水位';
        case 'danger': return '危险水位';
        default: return '正常水位';
      }
    };
    
    // 搜索位置
    const searchLocation = () => {
      const coords = searchQuery.value.split(',').map(coord => parseFloat(coord.trim()));
      if (coords.length === 2 && !isNaN(coords[0]) && !isNaN(coords[1])) {
        map.setView([coords[0], coords[1]], 13);
      }
    };
    
    // 缩放控制
    const zoomIn = () => map && map.zoomIn();
    const zoomOut = () => map && map.zoomOut();
    const resetView = () => map && map.setView([30.2, 120.1], 10);
    
    onMounted(() => {
      // 动态加载Leaflet库
      const linkElement = document.createElement('link');
      linkElement.rel = 'stylesheet';
      linkElement.href = 'https://unpkg.com/leaflet@1.7.1/dist/leaflet.css';
      document.head.appendChild(linkElement);
      
      const scriptElement = document.createElement('script');
      scriptElement.src = 'https://unpkg.com/leaflet@1.7.1/dist/leaflet.js';
      scriptElement.onload = initMap;
      document.head.appendChild(scriptElement);
    });
    
    onUnmounted(() => {
      if (map) {
        map.remove();
        map = null;
      }
    });
    
    return {
      mapContainer,
      searchQuery,
      searchLocation,
      zoomIn,
      zoomOut,
      resetView
    };
  }
}
</script>

<style scoped>
.map-view {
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

.map-controls {
  display: flex;
  justify-content: space-between;
  margin-bottom: 1rem;
}

.search-box {
  display: flex;
}

.search-box input {
  width: 300px;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px 0 0 4px;
}

.search-box button {
  background-color: #1976d2;
  color: white;
  border: none;
  border-radius: 0 4px 4px 0;
  padding: 0 1rem;
  cursor: pointer;
}

.zoom-controls {
  display: flex;
}

.zoom-controls button {
  background-color: white;
  border: 1px solid #ddd;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  margin-left: 0.5rem;
}

.zoom-controls button:hover {
  background-color: #f5f5f5;
}

.map-container {
  width: 100%;
  height: 600px;
  background-color: #e8f5e9;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.map-legend {
  margin-top: 1rem;
  background-color: white;
  border-radius: 8px;
  padding: 1rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.legend-item {
  display: flex;
  align-items: center;
  margin: 0.5rem 0;
}

.legend-color {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  margin-right: 0.5rem;
}

.legend-color.normal {
  background-color: #4caf50;
}

.legend-color.caution {
  background-color: #ff9800;
}

.legend-color.warning {
  background-color: #ff5722;
}

.legend-color.danger {
  background-color: #f44336;
}
</style>