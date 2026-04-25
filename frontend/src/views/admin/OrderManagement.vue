<template>
  <div class="order-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span>订单列表</span>
          </div>
          <div class="header-right">
            <el-button type="primary" @click="fetchOrders">
              <el-icon style="vertical-align: middle;"><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="6">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon income">
              <el-icon :size="28"><Money /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">¥{{ todayIncome.toFixed(2) }}</div>
              <div class="stat-label">今日收入</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon total">
              <el-icon :size="28"><Document /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ orders.length }}</div>
              <div class="stat-label">订单总数</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon active">
              <el-icon :size="28"><Timer /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ activeOrdersCount }}</div>
              <div class="stat-label">进行中</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon completed">
              <el-icon :size="28"><CircleCheck /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ completedOrdersCount }}</div>
              <div class="stat-label">已完成</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-card class="filter-card">
        <el-form :inline="true" :model="filterForm">
          <el-form-item label="开始日期">
            <el-date-picker
              v-model="filterForm.startDate"
              type="date"
              placeholder="选择开始日期"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
          <el-form-item label="结束日期">
            <el-date-picker
              v-model="filterForm.endDate"
              type="date"
              placeholder="选择结束日期"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="fetchOrders">
              <el-icon style="vertical-align: middle;"><Search /></el-icon>
              查询
            </el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>
      
      <el-table :data="orders" style="width: 100%; margin-top: 20px;" v-loading="loading" stripe>
        <el-table-column prop="order_no" label="订单编号" width="220">
          <template #default="scope">
            <span class="order-no">{{ scope.row.order_no }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="user_phone" label="用户手机" width="130" />
        <el-table-column prop="bike_code" label="车辆编号" width="120" />
        <el-table-column prop="start_time" label="开始时间" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.start_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="end_time" label="结束时间" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.end_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="duration" label="时长" width="100">
          <template #default="scope">
            {{ scope.row.duration ? `${scope.row.duration}分钟` : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="cost" label="费用" width="100">
          <template #default="scope">
            <span :class="{ 'cost-active': scope.row.status === 'active' }">
              {{ scope.row.status === 'active' ? '进行中' : `¥${scope.row.cost?.toFixed(2) || '0.00'}` }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'warning' : 'success'" effect="light">
              {{ scope.row.status === 'active' ? '进行中' : '已完成' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="orders.length === 0 && !loading" description="暂无订单记录" style="margin-top: 40px;" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api'

const orders = ref([])
const loading = ref(false)
const todayIncome = ref(0)

const filterForm = reactive({
  startDate: '',
  endDate: ''
})

const activeOrdersCount = computed(() => {
  return orders.value.filter(o => o.status === 'active').length
})

const completedOrdersCount = computed(() => {
  return orders.value.filter(o => o.status === 'completed').length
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

const fetchOrders = async () => {
  loading.value = true
  try {
    const params = {}
    if (filterForm.startDate) {
      params.start_date = filterForm.startDate
    }
    if (filterForm.endDate) {
      params.end_date = filterForm.endDate
    }
    
    const res = await adminApi.getOrders(params)
    if (res.data.success) {
      orders.value = res.data.data.orders
      todayIncome.value = res.data.data.today_income
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const resetFilter = () => {
  filterForm.startDate = ''
  filterForm.endDate = ''
  fetchOrders()
}

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 500;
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

.stat-card {
  display: flex;
  align-items: center;
  padding: 15px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
}

.stat-icon.income {
  background: linear-gradient(135deg, #67C23A 0%, #529b2e 100%);
  color: #fff;
}

.stat-icon.total {
  background: linear-gradient(135deg, #409EFF 0%, #337ecc 100%);
  color: #fff;
}

.stat-icon.active {
  background: linear-gradient(135deg, #E6A23C 0%, #cf8d2e 100%);
  color: #fff;
}

.stat-icon.completed {
  background: linear-gradient(135deg, #909399 0%, #73767a 100%);
  color: #fff;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}

.filter-card {
  margin-bottom: 0;
}

.order-no {
  font-family: monospace;
  font-size: 13px;
}

.cost-active {
  color: #E6A23C;
  font-weight: 500;
}
</style>
