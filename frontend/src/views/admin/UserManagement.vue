<template>
  <div class="user-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span>用户列表</span>
            <el-tag type="primary" effect="plain">共 {{ users.length }} 位用户</el-tag>
          </div>
          <div class="header-right">
            <el-button type="primary" @click="fetchUsers">
              <el-icon style="vertical-align: middle;"><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="8">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon total">
              <el-icon :size="28"><User /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ users.length }}</div>
              <div class="stat-label">总用户数</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon balance">
              <el-icon :size="28"><Wallet /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">¥{{ totalBalance.toFixed(2) }}</div>
              <div class="stat-label">总余额</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-icon ride">
              <el-icon :size="28"><Bicycle /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ totalRides }}</div>
              <div class="stat-label">总骑行次数</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-table :data="users" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="phone" label="手机号" width="140">
          <template #default="scope">
            <span class="phone">{{ maskPhone(scope.row.phone) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="nickname" label="昵称" width="150" />
        <el-table-column prop="balance" label="余额" width="120">
          <template #default="scope">
            <span class="balance" :class="{ 'low-balance': scope.row.balance < 10 }">
              ¥{{ scope.row.balance.toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="ride_count" label="骑行次数" width="100" />
        <el-table-column prop="is_admin" label="角色" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.is_admin ? 'danger' : 'primary'" effect="light" size="small">
              {{ scope.row.is_admin ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" link @click="showUserDetail(scope.row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog
      v-model="detailDialogVisible"
      title="用户详情"
      width="450px"
    >
      <div v-if="selectedUser" class="user-detail">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="用户ID">{{ selectedUser.id }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ selectedUser.phone }}</el-descriptions-item>
          <el-descriptions-item label="昵称">{{ selectedUser.nickname }}</el-descriptions-item>
          <el-descriptions-item label="账户余额">
            <span class="detail-balance">¥{{ selectedUser.balance.toFixed(2) }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="骑行次数">{{ selectedUser.ride_count || 0 }} 次</el-descriptions-item>
          <el-descriptions-item label="用户角色">
            <el-tag :type="selectedUser.is_admin ? 'danger' : 'primary'" effect="light">
              {{ selectedUser.is_admin ? '管理员' : '普通用户' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="注册时间">{{ formatTime(selectedUser.created_at) }}</el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '../../api'

const users = ref([])
const loading = ref(false)
const detailDialogVisible = ref(false)
const selectedUser = ref(null)

const totalBalance = computed(() => {
  return users.value.reduce((sum, user) => sum + user.balance, 0)
})

const totalRides = computed(() => {
  return users.value.reduce((sum, user) => sum + (user.ride_count || 0), 0)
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

const maskPhone = (phone) => {
  if (!phone) return ''
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const res = await adminApi.getUsers()
    if (res.data.success) {
      users.value = res.data.data
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const showUserDetail = (user) => {
  selectedUser.value = user
  detailDialogVisible.value = true
}

onMounted(() => {
  fetchUsers()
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

.stat-icon.total {
  background: linear-gradient(135deg, #409EFF 0%, #337ecc 100%);
  color: #fff;
}

.stat-icon.balance {
  background: linear-gradient(135deg, #67C23A 0%, #529b2e 100%);
  color: #fff;
}

.stat-icon.ride {
  background: linear-gradient(135deg, #E6A23C 0%, #cf8d2e 100%);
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

.phone {
  font-family: monospace;
}

.balance {
  font-weight: 600;
  color: #67C23A;
}

.balance.low-balance {
  color: #F56C6C;
}

.detail-balance {
  font-size: 18px;
  font-weight: 600;
  color: #67C23A;
}
</style>
