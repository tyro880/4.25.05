<template>
  <div class="profile-container">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card class="user-card">
          <div class="user-avatar">
            <el-avatar :size="80" style="background-color: #67C23A;">
              <el-icon :size="48"><User /></el-icon>
            </el-avatar>
          </div>
          <div class="user-name">{{ user?.nickname }}</div>
          <div class="user-phone">{{ user?.phone }}</div>
          
          <div class="user-stats">
            <el-row>
              <el-col :span="8">
                <div class="stat-value">{{ user?.ride_count || 0 }}</div>
                <div class="stat-label">骑行次数</div>
              </el-col>
              <el-col :span="8">
                <div class="stat-value balance">¥{{ user?.balance?.toFixed(2) || '0.00' }}</div>
                <div class="stat-label">账户余额</div>
              </el-col>
              <el-col :span="8">
                <div class="stat-value">{{ user?.is_admin ? '管理员' : '普通用户' }}</div>
                <div class="stat-label">账户类型</div>
              </el-col>
            </el-row>
          </div>
          
          <el-button type="primary" style="width: 100%; margin-top: 15px;" @click="rechargeDialogVisible = true">
            <el-icon style="vertical-align: middle; margin-right: 5px;"><Wallet /></el-icon>
            账户充值
          </el-button>
        </el-card>
      </el-col>
      
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>历史订单</span>
              <el-button type="primary" link @click="fetchOrders">
                <el-icon style="vertical-align: middle;"><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>
          
          <el-table :data="orders" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="order_no" label="订单编号" width="220">
              <template #default="scope">
                <span class="order-no">{{ scope.row.order_no }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="bike_code" label="车辆编号" width="120" />
            <el-table-column prop="start_time" label="开始时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.start_time) }}
              </template>
            </el-table-column>
            <el-table-column prop="duration" label="骑行时长" width="100">
              <template #default="scope">
                {{ scope.row.duration ? `${scope.row.duration}分钟` : '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="cost" label="费用" width="100">
              <template #default="scope">
                <span :class="{ 'cost-active': scope.row.status === 'active' }">
                  {{ scope.row.status === 'active' ? '进行中' : `¥${scope.row.cost.toFixed(2)}` }}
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
          
          <el-empty v-if="orders.length === 0 && !loading" description="暂无订单记录" />
        </el-card>
      </el-col>
    </el-row>
    
    <el-dialog
      v-model="rechargeDialogVisible"
      title="账户充值"
      width="420px"
    >
      <el-form :model="rechargeForm" label-width="80px">
        <el-form-item label="充值金额">
          <el-input-number 
            v-model="rechargeForm.amount" 
            :min="10" 
            :max="1000"
            :step="10"
            size="large"
            style="width: 100%;"
          />
        </el-form-item>
        
        <el-form-item label="快捷选择">
          <div class="quick-amounts">
            <el-button 
              v-for="amount in [10, 20, 50, 100, 200, 500]" 
              :key="amount"
              :type="rechargeForm.amount === amount ? 'primary' : 'default'"
              @click="rechargeForm.amount = amount"
            >
              ¥{{ amount }}
            </el-button>
          </div>
        </el-form-item>
        
        <el-form-item>
          <el-alert 
            title="充值说明" 
            type="info" 
            :closable="false"
            show-icon
          >
            <template #default>
              <p>• 最低充值10元，最高充值1000元</p>
              <p>• 余额可用于支付骑行费用</p>
            </template>
          </el-alert>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="rechargeDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="rechargeLoading" @click="handleRecharge">
          确认充值 ¥{{ rechargeForm.amount }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onActivated, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '../../api'

const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

watch(
  () => localStorage.getItem('user'),
  (newVal) => {
    if (newVal) {
      user.value = JSON.parse(newVal)
    }
  },
  { immediate: true }
)
const orders = ref([])
const loading = ref(false)
const rechargeDialogVisible = ref(false)
const rechargeLoading = ref(false)

const rechargeForm = reactive({
  amount: 50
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

const fetchUserInfo = async () => {
  try {
    const res = await userApi.getInfo()
    if (res.data.success) {
      user.value = res.data.data
      localStorage.setItem('user', JSON.stringify(res.data.data))
    }
  } catch (error) {
    console.error(error)
  }
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const res = await userApi.getOrders()
    if (res.data.success) {
      orders.value = res.data.data
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleRecharge = async () => {
  rechargeLoading.value = true
  try {
    const res = await userApi.recharge(rechargeForm.amount)
    if (res.data.success) {
      ElMessage.success(`充值成功！已充值 ¥${rechargeForm.amount}`)
      rechargeDialogVisible.value = false
      fetchUserInfo()
      fetchOrders()
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    console.error(error)
  } finally {
    rechargeLoading.value = false
  }
}

onMounted(() => {
  fetchUserInfo()
  fetchOrders()
})

onActivated(() => {
  fetchUserInfo()
  fetchOrders()
})
</script>

<style scoped>
.profile-container {
  height: 100%;
}

.user-card {
  text-align: center;
}

.user-avatar {
  margin-bottom: 15px;
}

.user-name {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.user-phone {
  font-size: 14px;
  color: #909399;
  margin-bottom: 20px;
}

.user-stats {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 15px 0;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.stat-value.balance {
  color: #67C23A;
}

.stat-label {
  font-size: 12px;
  color: #909399;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.order-no {
  font-family: monospace;
  font-size: 13px;
}

.cost-active {
  color: #E6A23C;
  font-weight: 500;
}

.quick-amounts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.quick-amounts .el-button {
  min-width: 80px;
}
</style>
