<template>
  <div class="map-container">
    <el-card class="map-card">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span>附近可用车辆</span>
            <el-tag type="success" effect="plain">共 {{ bikes.length }} 辆可用</el-tag>
          </div>
          <div class="header-right">
            <el-button type="primary" link @click="fetchBikes">
              <el-icon style="vertical-align: middle;"><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="map-wrapper">
        <div class="map-grid" ref="mapRef">
          <div 
            v-for="bike in bikes" 
            :key="bike.id"
            class="bike-marker"
            :style="getMarkerPosition(bike)"
            @click="showBikeInfo(bike)"
          >
            <el-icon :size="28" class="bike-icon" :class="{ 'low-battery': bike.battery < 30 }">
              <Bicycle />
            </el-icon>
            <div class="bike-code">{{ bike.bike_code }}</div>
          </div>
          
          <div class="current-location">
            <el-icon :size="32" color="#409EFF">
              <Location />
            </el-icon>
            <span class="location-text">我的位置</span>
          </div>
        </div>
        
        <div class="map-legend">
          <div class="legend-item">
            <el-icon color="#67C23A"><Bicycle /></el-icon>
            <span>电量充足</span>
          </div>
          <div class="legend-item">
            <el-icon color="#E6A23C"><Bicycle /></el-icon>
            <span>电量不足</span>
          </div>
          <div class="legend-item">
            <el-icon color="#409EFF"><Location /></el-icon>
            <span>我的位置</span>
          </div>
        </div>
      </div>
    </el-card>
    
    <el-dialog
      v-model="dialogVisible"
      title="车辆信息"
      width="400px"
      :close-on-click-modal="false"
    >
      <div v-if="selectedBike" class="bike-detail">
        <div class="detail-item">
          <span class="label">车辆编号：</span>
          <span class="value code">{{ selectedBike.bike_code }}</span>
        </div>
        <div class="detail-item">
          <span class="label">当前状态：</span>
          <el-tag type="success">可用</el-tag>
        </div>
        <div class="detail-item">
          <span class="label">剩余电量：</span>
          <el-progress 
            :percentage="selectedBike.battery" 
            :color="getBatteryColor(selectedBike.battery)"
            :stroke-width="16"
          />
        </div>
        <div class="detail-item">
          <span class="label">所在位置：</span>
          <span class="value">
            ({{ selectedBike.lat.toFixed(4) }}, {{ selectedBike.lng.toFixed(4) }})
          </span>
        </div>
        
        <el-divider content-position="left">计费规则</el-divider>
        
        <div class="pricing-info">
          <el-alert title="计费标准：1元/30分钟" type="success" :closable="false" show-icon>
            <template #default>
              <p>• 不足30分钟按30分钟计算</p>
              <p>• 请确保账户余额充足后扫码用车</p>
            </template>
          </el-alert>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="dialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="goToRide">
          立即扫码用车
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, onActivated, onDeactivated } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { bikeApi, rideApi } from '../../api'

const router = useRouter()
const bikes = ref([])
const selectedBike = ref(null)
const dialogVisible = ref(false)
const currentRide = ref(null)
let refreshTimer = null

const fetchBikes = async () => {
  try {
    const res = await bikeApi.getList()
    if (res.data.success) {
      bikes.value = res.data.data
    }
  } catch (error) {
    console.error(error)
  }
}

const checkCurrentRide = async () => {
  try {
    const res = await rideApi.getCurrent()
    if (res.data.success && res.data.data) {
      currentRide.value = res.data.data
    }
  } catch (error) {
    console.error(error)
  }
}

const getMarkerPosition = (bike) => {
  const baseLat = 39.9042
  const baseLng = 116.4074
  
  const x = ((bike.lng - baseLng + 0.03) / 0.06) * 90 + 5
  const y = ((baseLat - bike.lat + 0.02) / 0.04) * 85 + 5
  
  return {
    left: `${Math.max(5, Math.min(85, x))}%`,
    top: `${Math.max(5, Math.min(85, y))}%`
  }
}

const getBatteryColor = (percentage) => {
  if (percentage >= 50) return '#67C23A'
  if (percentage >= 30) return '#E6A23C'
  return '#F56C6C'
}

const showBikeInfo = (bike) => {
  if (currentRide.value) {
    ElMessage.warning('您有未完成的行程，请先结束行程')
    return
  }
  selectedBike.value = bike
  dialogVisible.value = true
}

const goToRide = () => {
  dialogVisible.value = false
  router.push({
    path: '/ride',
    query: { bikeCode: selectedBike.value?.bike_code }
  })
}

const startRefreshTimer = () => {
  stopRefreshTimer()
  refreshTimer = setInterval(() => {
    fetchBikes()
    checkCurrentRide()
  }, 5000)
}

const stopRefreshTimer = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
}

onMounted(() => {
  fetchBikes()
  checkCurrentRide()
})

onActivated(() => {
  fetchBikes()
  checkCurrentRide()
  startRefreshTimer()
})

onDeactivated(() => {
  stopRefreshTimer()
})

onUnmounted(() => {
  stopRefreshTimer()
})
</script>

<style scoped>
.map-container {
  height: 100%;
}

.map-card {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-right {
  display: flex;
  gap: 10px;
}

.map-wrapper {
  position: relative;
  height: 600px;
}

.map-grid {
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, rgba(103, 194, 58, 0.05) 1px, transparent 1px),
              linear-gradient(rgba(103, 194, 58, 0.05) 1px, transparent 1px);
  background-size: 50px 50px;
  background-color: #f0f9eb;
  border-radius: 8px;
  position: relative;
  overflow: hidden;
  border: 2px solid #e1f3d8;
}

.bike-marker {
  position: absolute;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  transform: translate(-50%, -50%);
  transition: transform 0.2s;
  z-index: 10;
}

.bike-marker:hover {
  transform: translate(-50%, -50%) scale(1.2);
}

.bike-icon {
  color: #67C23A;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2));
}

.bike-icon.low-battery {
  color: #E6A23C;
}

.bike-code {
  font-size: 10px;
  color: #67C23A;
  background: rgba(255, 255, 255, 0.9);
  padding: 1px 4px;
  border-radius: 4px;
  margin-top: 2px;
  font-weight: 600;
  border: 1px solid #67C23A;
}

.current-location {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 5;
}

.location-text {
  font-size: 12px;
  color: #409EFF;
  background: rgba(255, 255, 255, 0.9);
  padding: 2px 6px;
  border-radius: 4px;
  margin-top: 4px;
  font-weight: 500;
  border: 1px solid #409EFF;
}

.map-legend {
  position: absolute;
  bottom: 15px;
  right: 15px;
  background: rgba(255, 255, 255, 0.95);
  padding: 12px 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;
  margin-bottom: 6px;
}

.legend-item:last-child {
  margin-bottom: 0;
}

.bike-detail .detail-item {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.bike-detail .label {
  color: #909399;
  width: 90px;
  flex-shrink: 0;
}

.bike-detail .value {
  color: #303133;
  font-weight: 500;
}

.bike-detail .value.code {
  font-family: monospace;
  font-size: 18px;
  color: #67C23A;
  background: #f0f9eb;
  padding: 4px 12px;
  border-radius: 4px;
  letter-spacing: 2px;
}

.pricing-info {
  margin-top: 10px;
}
</style>
