<template>
  <div class="repair-ticket-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span>报修工单列表</span>
            <el-tag type="success" effect="plain">共 {{ total }} 条</el-tag>
          </div>
          <div class="header-right">
            <el-select v-model="filterStatus" placeholder="全部状态" @change="handleFilterChange" style="width: 150px;">
              <el-option label="全部" value="" />
              <el-option label="待处理" value="pending" />
              <el-option label="已处理" value="resolved" />
            </el-select>
            <el-button type="primary" @click="fetchTickets">
              <el-icon style="vertical-align: middle;"><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="tickets" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="user_phone" label="手机号" width="130">
          <template #default="scope">
            <span class="user-phone">{{ scope.row.user_phone }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="bike_code" label="车辆编号" width="120">
          <template #default="scope">
            <span class="bike-code">{{ scope.row.bike_code }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="fault_type" label="故障类型" width="120">
          <template #default="scope">
            {{ getFaultTypeText(scope.row.fault_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="description" label="故障描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="created_at" label="提交时间" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="light">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button 
              v-if="scope.row.status === 'pending'"
              type="primary" 
              size="small" 
              link
              @click="showResolveDialog(scope.row)"
            >
              处理
            </el-button>
            <el-button 
              v-if="scope.row.status === 'resolved'"
              type="info" 
              size="small" 
              link
              disabled
            >
              已处理
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="limit"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchTickets"
          @current-change="fetchTickets"
        />
      </div>
    </el-card>
    
    <el-dialog
      v-model="resolveDialogVisible"
      title="处理报修工单"
      width="500px"
    >
      <el-form :model="resolveForm" label-width="80px">
        <el-form-item label="工单ID">
          <el-input :value="currentTicket?.id" disabled />
        </el-form-item>
        <el-form-item label="车辆编号">
          <el-input :value="currentTicket?.bike_code" disabled />
        </el-form-item>
        <el-form-item label="故障类型">
          <el-input :value="getFaultTypeText(currentTicket?.fault_type)" disabled />
        </el-form-item>
        <el-form-item label="故障描述">
          <el-input :value="currentTicket?.description" disabled type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="处理备注">
          <el-input
            v-model="resolveForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入处理备注（可选）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        <el-form-item>
          <el-alert title="提示" type="info" :closable="false" show-icon>
            处理完成后，工单状态将变为已处理，对应车辆状态将恢复为可用
          </el-alert>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="resolveDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="resolveLoading" @click="handleResolve">
          确认处理
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '../../api'

const tickets = ref([])
const loading = ref(false)
const filterStatus = ref('')
const page = ref(1)
const limit = ref(10)
const total = ref(0)
const resolveDialogVisible = ref(false)
const resolveLoading = ref(false)
const currentTicket = ref(null)

const resolveForm = reactive({
  remark: ''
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

const getFaultTypeText = (type) => {
  const texts = {
    brake: '刹车故障',
    lock: '车锁故障',
    battery: '电量不足',
    tire: '车胎问题',
    other: '其他问题'
  }
  return texts[type] || type
}

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    resolved: 'success'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待处理',
    resolved: '已处理'
  }
  return texts[status] || status
}

const fetchTickets = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      limit: limit.value
    }
    if (filterStatus.value) {
      params.status = filterStatus.value
    }
    const res = await adminApi.getRepairTickets(params)
    if (res.data.success) {
      tickets.value = res.data.data.list
      total.value = res.data.data.total
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleFilterChange = () => {
  page.value = 1
  fetchTickets()
}

const showResolveDialog = (ticket) => {
  currentTicket.value = ticket
  resolveForm.remark = ''
  resolveDialogVisible.value = true
}

const handleResolve = async () => {
  if (!currentTicket.value) return
  
  try {
    await ElMessageBox.confirm(
      `确定要处理工单 ${currentTicket.value.id} 吗？处理后车辆将恢复可用状态。`,
      '确认处理',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    resolveLoading.value = true
    const res = await adminApi.resolveRepairTicket(currentTicket.value.id, {
      remark: resolveForm.remark
    })
    if (res.data.success) {
      ElMessage.success(res.data.message)
      resolveDialogVisible.value = false
      fetchTickets()
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  } finally {
    resolveLoading.value = false
  }
}

onMounted(() => {
  fetchTickets()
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

.user-phone {
  font-family: monospace;
  letter-spacing: 1px;
}

.bike-code {
  font-family: monospace;
  font-weight: 600;
  color: #67C23A;
  letter-spacing: 2px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>