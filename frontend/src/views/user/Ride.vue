<template>
  <div class="ride-container">
    <el-card v-if="!currentRide" class="ride-card">
      <template #header>
        <div class="card-header">
          <span>扫码用车</span>
        </div>
      </template>
      
      <div class="ride-form">
        <div class="scan-area">
          <div class="mock-scanner">
            <el-icon :size="80" color="#67C23A">
              <QrCode />
            </el-icon>
            <p class="scan-text">对准车辆二维码扫描</p>
          </div>
          
          <el-divider>或</el-divider>
          
          <el-form :model="form" :rules="rules" ref="formRef" label-width="0">
            <el-form-item prop="bikeCode">
              <el-input 
                v-model="form.bikeCode" 
                placeholder="请输入车辆6位编号" 
                maxlength="6"
                size="large"
                prefix-icon="CreditCard"
              >
                <template #append>
                  <el-button type="primary" :loading="loading" @click="handleStartRide">
                    开锁用车
                  </el-button>
                </template>
              </el-input>
            </el-form-item>
          </el-form>
        </div>
        
        <el-divider content-position="left">计费说明</el-divider>
        
        <div class="pricing-rules">
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card shadow="hover" class="pricing-card">
                <div class="pricing-icon">
                  <el-icon :size="40" color="#67C23A"><Wallet /></el-icon>
                </div>
                <div class="pricing-title">起步价</div>
                <div class="pricing-value">¥1.00</div>
                <div class="pricing-desc">含30分钟骑行</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="hover" class="pricing-card">
                <div class="pricing-icon">
                  <el-icon :size="40" color="#E6A23C"><Timer /></el-icon>
                </div>
                <div class="pricing-title">时长计费</div>
                <div class="pricing-value">¥1.00/30分钟</div>
                <div class="pricing-desc">不足30分钟按30分钟计</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="hover" class="pricing-card">
                <div class="pricing-icon">
                  <el-icon :size="40" color="#409EFF"><Coin /></el-icon>
                </div>
                <div class="pricing-title">余额不足</div>
                <div class="pricing-value">无法开锁</div>
                <div class="pricing-desc">请先充值后使用</div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </div>
    </el-card>
    
    <el-card v-else class="riding-card">
      <template #header>
        <div class="card-header riding">
          <span>骑行中</span>
          <el-tag type="warning" effect="dark">
            <el-icon style="vertical-align: middle; margin-right: 4px;"><Timer /></el-icon>
            计时中
          </el-tag>
        </div>
      </template>
      
      <div class="riding-info">
        <el-row :gutter="40">
          <el-col :span="8">
            <div class="info-item">
              <div class="info-label">车辆编号</div>
              <div class="info-value code">{{ currentRide.bike_code }}</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="info-item">
              <div class="info-label">骑行时长</div>
              <div class="info-value duration">{{ formatDuration(currentRide.duration) }}</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="info-item">
              <div class="info-label">当前费用</div>
              <div class="info-value cost">¥{{ currentRide.current_cost?.toFixed(2) || '0.00' }}</div>
            </div>
          </el-col>
        </el-row>
        
        <el-divider />
        
        <div class="riding-actions">
          <el-button type="warning" size="large" @click="showReportDialog">
            <el-icon style="vertical-align: middle; margin-right: 8px;"><Warning /></el-icon>
            车辆故障报修
          </el-button>
          <el-button type="danger" size="large" :loading="endingLoading" @click="handleEndRide">
            <el-icon style="vertical-align: middle; margin-right: 8px;"><CircleClose /></el-icon>
            结束行程
          </el-button>
        </div>
      </div>
    </el-card>
    
    <el-dialog
      v-model="reportDialogVisible"
      title="车辆故障报修"
      width="500px"
    >
      <el-form :model="reportForm" label-width="80px">
        <el-form-item label="车辆编号">
          <el-input :value="currentRide?.bike_code" disabled />
        </el-form-item>
        <el-form-item label="故障类型">
          <el-select v-model="reportForm.faultType" placeholder="请选择故障类型" style="width: 100%;">
            <el-option label="刹车故障" value="brake" />
            <el-option label="车锁故障" value="lock" />
            <el-option label="电量不足" value="battery" />
            <el-option label="车胎问题" value="tire" />
            <el-option label="其他问题" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="故障描述">
          <el-input
            v-model="reportForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请详细描述故障情况（可选）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="reportForm.endRide">
            同时结束当前行程（将按实际骑行时长计费）
          </el-checkbox>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="reportDialogVisible = false">取消</el-button>
        <el-button type="warning" :loading="reportLoading" @click="handleReportFault">
          提交报修
        </el-button>
      </template>
    </el-dialog>
    
    <el-dialog
      v-model="endDialogVisible"
      title="行程结束"
      width="450px"
      :close-on-click-modal="false"
      :show-close="false"
    >
      <div v-if="endResult" class="end-result">
        <div class="success-icon">
          <el-icon :size="60" color="#67C23A"><CircleCheck /></el-icon>
        </div>
        
        <el-descriptions :column="1" border>
          <el-descriptions-item label="订单编号">{{ endResult.order_no }}</el-descriptions-item>
          <el-descriptions-item label="骑行时长">{{ formatDuration(endResult.duration) }}</el-descriptions-item>
          <el-descriptions-item label="本次费用">
            <span class="cost-highlight">¥{{ endResult.cost.toFixed(2) }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="账户余额">¥{{ endResult.balance.toFixed(2) }}</el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button type="primary" @click="endDialogVisible = false; refreshPage()">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { rideApi } from '../../api'

const route = useRoute()
const formRef = ref(null)
const loading = ref(false)
const endingLoading = ref(false)
const currentRide = ref(null)
const endDialogVisible = ref(false)
const endResult = ref(null)
const reportDialogVisible = ref(false)
const reportLoading = ref(false)
let timer = null

const form = reactive({
  bikeCode: route.query.bikeCode || ''
})

const reportForm = reactive({
  faultType: '',
  reason: '',
  endRide: true
})

const updateUserBalance = (newBalance) => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    const user = JSON.parse(userStr)
    user.balance = newBalance
    localStorage.setItem('user', JSON.stringify(user))
  }
}

const rules = {
  bikeCode: [
    { required: true, message: '请输入车辆编号', trigger: 'blur' },
    { pattern: /^\d{6}$/, message: '请输入6位数字编号', trigger: 'blur' }
  ]
}

const fetchCurrentRide = async () => {
  try {
    const res = await rideApi.getCurrent()
    if (res.data.success) {
      currentRide.value = res.data.data
    }
  } catch (error) {
    console.error(error)
  }
}

const formatDuration = (minutes) => {
  if (!minutes) return '0分0秒'
  const mins = Math.floor(minutes)
  const secs = Math.floor((minutes - mins) * 60)
  return `${mins}分${secs}秒`
}

const calculateCost = (duration) => {
  const intervals = Math.ceil((duration || 0) / 30)
  return intervals * 1.0
}

const updateRideInfo = () => {
  if (currentRide.value) {
    const startTime = new Date(currentRide.value.start_time)
    const now = new Date()
    const durationMinutes = (now - startTime) / (1000 * 60)
    
    currentRide.value.duration = durationMinutes
    currentRide.value.current_cost = calculateCost(durationMinutes)
  }
}

const handleStartRide = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  loading.value = true
  try {
    const res = await rideApi.start(form.bikeCode)
    if (res.data.success) {
      ElMessage.success('开锁成功！祝您骑行愉快')
      currentRide.value = {
        ...res.data.data,
        duration: 0,
        current_cost: 0
      }
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const showReportDialog = () => {
  reportForm.faultType = ''
  reportForm.reason = ''
  reportForm.endRide = true
  reportDialogVisible.value = true
}

const handleReportFault = async () => {
  if (!reportForm.faultType) {
    ElMessage.warning('请选择故障类型')
    return
  }
  
  reportLoading.value = true
  try {
    const res = await rideApi.reportFault(
      currentRide.value.bike_code,
      reportForm.reason,
      reportForm.endRide
    )
    if (res.data.success) {
      ElMessage.success(res.data.message)
      reportDialogVisible.value = false
      
      if (res.data.data.order_ended) {
        endResult.value = {
          order_no: currentRide.value.order_no,
          duration: currentRide.value.duration,
          cost: res.data.data.cost || 0,
          balance: res.data.data.balance
        }
        if (res.data.data.balance !== undefined) {
          updateUserBalance(res.data.data.balance)
        }
        endDialogVisible.value = true
      }
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    console.error(error)
  } finally {
    reportLoading.value = false
  }
}

const handleEndRide = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要结束本次行程吗？费用将从您的账户余额扣除。',
      '结束行程',
      {
        confirmButtonText: '确定结束',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    endingLoading.value = true
    const res = await rideApi.end()
    if (res.data.success) {
      endResult.value = res.data.data
      updateUserBalance(res.data.data.balance)
      endDialogVisible.value = true
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  } finally {
    endingLoading.value = false
  }
}

const refreshPage = () => {
  currentRide.value = null
  form.bikeCode = ''
  fetchCurrentRide()
}

onMounted(() => {
  fetchCurrentRide()
  timer = setInterval(updateRideInfo, 1000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})
</script>

<style scoped>
.ride-container {
  height: 100%;
}

.ride-card, .riding-card {
  min-height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 500;
}

.ride-form {
  max-width: 600px;
  margin: 0 auto;
}

.scan-area {
  text-align: center;
  padding: 40px 0;
}

.mock-scanner {
  padding: 30px;
  background: #f0f9eb;
  border-radius: 12px;
  border: 2px dashed #67C23A;
  display: inline-block;
}

.scan-text {
  margin-top: 15px;
  color: #67C23A;
  font-size: 14px;
}

.pricing-rules {
  margin-top: 20px;
}

.pricing-card {
  text-align: center;
  cursor: default;
}

.pricing-icon {
  margin-bottom: 10px;
}

.pricing-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 5px;
}

.pricing-value {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.pricing-desc {
  font-size: 12px;
  color: #909399;
}

.riding-card {
  background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
}

.card-header.riding {
  color: #E6A23C;
}

.riding-info {
  padding: 20px;
}

.info-item {
  text-align: center;
  padding: 20px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 12px;
}

.info-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.info-value {
  font-size: 28px;
  font-weight: 600;
}

.info-value.code {
  color: #67C23A;
  font-family: monospace;
  letter-spacing: 4px;
}

.info-value.duration {
  color: #E6A23C;
}

.info-value.cost {
  color: #F56C6C;
}

.riding-actions {
  text-align: center;
  margin-top: 30px;
}

.riding-actions .el-button {
  width: 200px;
  height: 50px;
  font-size: 18px;
  margin: 0 10px;
}

.end-result {
  text-align: center;
}

.success-icon {
  margin-bottom: 20px;
}

.cost-highlight {
  font-size: 24px;
  font-weight: 600;
  color: #F56C6C;
}
</style>
