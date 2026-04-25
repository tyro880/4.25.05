<template>
  <div class="bike-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span>车辆列表</span>
            <el-tag type="success" effect="plain">共 {{ bikes.length }} 辆</el-tag>
          </div>
          <div class="header-right">
            <el-button type="primary" @click="fetchBikes">
              <el-icon style="vertical-align: middle;"><Refresh /></el-icon>
              刷新
            </el-button>
            <el-button type="success" @click="showAddDialog = true">
              <el-icon style="vertical-align: middle;"><Plus /></el-icon>
              添加车辆
            </el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="bikes" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="bike_code" label="车辆编号" width="150">
          <template #default="scope">
            <span class="bike-code">{{ scope.row.bike_code }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="light">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="battery" label="电量" width="150">
          <template #default="scope">
            <el-progress 
              :percentage="scope.row.battery" 
              :color="getBatteryColor(scope.row.battery)"
              :stroke-width="12"
            />
          </template>
        </el-table-column>
        <el-table-column prop="location" label="位置" min-width="200">
          <template #default="scope">
            <span class="location">
              ({{ scope.row.lat.toFixed(4) }}, {{ scope.row.lng.toFixed(4) }})
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button 
              v-if="scope.row.status === 'available'"
              type="warning" 
              size="small" 
              link
              @click="handleMarkFault(scope.row)"
            >
              标记故障
            </el-button>
            <el-button 
              v-if="scope.row.status === 'fault'"
              type="success" 
              size="small" 
              link
              @click="handleRepair(scope.row)"
            >
              修复完成
            </el-button>
            <el-button 
              v-else-if="scope.row.status === 'in_use'"
              type="info" 
              size="small" 
              link
              disabled
            >
              使用中
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog
      v-model="showAddDialog"
      title="添加车辆"
      width="400px"
    >
      <el-form :model="addForm" label-width="80px">
        <el-form-item label="车辆编号">
          <el-input v-model="addForm.bikeCode" placeholder="自动生成" disabled>
            <template #append>自动生成</template>
          </el-input>
        </el-form-item>
        <el-form-item label="纬度">
          <el-input-number 
            v-model="addForm.lat" 
            :precision="6"
            :step="0.0001"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="经度">
          <el-input-number 
            v-model="addForm.lng" 
            :precision="6"
            :step="0.0001"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item>
          <el-alert title="提示" type="info" :closable="false" show-icon>
            新车辆将自动生成6位编号，默认电量100%，状态为可用
          </el-alert>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" :loading="addLoading" @click="handleAddBike">
          添加
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '../../api'

const bikes = ref([])
const loading = ref(false)
const showAddDialog = ref(false)
const addLoading = ref(false)

const addForm = reactive({
  bikeCode: '',
  lat: 39.9042,
  lng: 116.4074
})

const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getStatusType = (status) => {
  const types = {
    available: 'success',
    in_use: 'warning',
    fault: 'danger'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    available: '可用',
    in_use: '使用中',
    fault: '故障'
  }
  return texts[status] || status
}

const getBatteryColor = (percentage) => {
  if (percentage >= 50) return '#67C23A'
  if (percentage >= 30) return '#E6A23C'
  return '#F56C6C'
}

const fetchBikes = async () => {
  loading.value = true
  try {
    const res = await adminApi.getBikes()
    if (res.data.success) {
      bikes.value = res.data.data
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleAddBike = async () => {
  addLoading.value = true
  try {
    const res = await adminApi.addBike({
      lat: addForm.lat,
      lng: addForm.lng
    })
    if (res.data.success) {
      ElMessage.success(`添加成功，车辆编号：${res.data.data.bike_code}`)
      showAddDialog.value = false
      fetchBikes()
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    console.error(error)
  } finally {
    addLoading.value = false
  }
}

const handleMarkFault = async (bike) => {
  try {
    await ElMessageBox.confirm(
      `确定要将车辆 ${bike.bike_code} 标记为故障吗？`,
      '标记故障',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await adminApi.markFault(bike.id)
    if (res.data.success) {
      ElMessage.success('已标记为故障车')
      fetchBikes()
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

const handleRepair = async (bike) => {
  try {
    await ElMessageBox.confirm(
      `确定车辆 ${bike.bike_code} 已修复完成吗？`,
      '修复完成',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'success'
      }
    )
    
    const res = await adminApi.repairBike(bike.id)
    if (res.data.success) {
      ElMessage.success('车辆已修复，电量已恢复至100%')
      fetchBikes()
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

onMounted(() => {
  fetchBikes()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 500;
}

.header-right {
  display: flex;
  gap: 10px;
}

.bike-code {
  font-family: monospace;
  font-weight: 600;
  color: #67C23A;
  letter-spacing: 2px;
}

.location {
  font-family: monospace;
  font-size: 12px;
  color: #909399;
}
</style>
