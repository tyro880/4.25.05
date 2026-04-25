<template>
  <el-container class="user-layout">
    <el-aside width="220px" class="sidebar">
      <div class="logo-container">
        <el-icon :size="32" color="#fff">
          <Bicycle />
        </el-icon>
        <span class="logo-text">共享自行车</span>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#67C23A"
        router
        class="sidebar-menu"
      >
        <el-menu-item index="/map">
          <el-icon><MapLocation /></el-icon>
          <span>地图找车</span>
        </el-menu-item>
        
        <el-menu-item index="/ride">
          <el-icon><CreditCard /></el-icon>
          <span>扫码用车</span>
        </el-menu-item>
        
        <el-menu-item index="/profile">
          <el-icon><User /></el-icon>
          <span>个人中心</span>
        </el-menu-item>
        
        <el-menu-item v-if="user?.is_admin" index="/admin/bikes">
          <el-icon><Setting /></el-icon>
          <span>管理后台</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <span class="page-title">{{ pageTitle }}</span>
        </div>
        
        <div class="header-right">
          <div class="user-info">
            <el-avatar :size="32" style="background-color: #67C23A; margin-right: 8px;">
              <el-icon><User /></el-icon>
            </el-avatar>
            <span class="nickname">{{ user?.nickname }}</span>
            <span class="balance">余额: ¥{{ user?.balance?.toFixed(2) || '0.00' }}</span>
          </div>
          
          <el-dropdown @command="handleCommand">
            <span class="dropdown-trigger">
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref, onMounted, onActivated, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userApi } from '../../api'

const route = useRoute()
const router = useRouter()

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

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const titles = {
    '/map': '地图找车',
    '/ride': '扫码用车',
    '/profile': '个人中心'
  }
  return titles[route.path] || '首页'
})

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

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      try {
        await userApi.logout()
        localStorage.removeItem('user')
        ElMessage.success('已退出登录')
        router.push('/login')
      } catch (error) {
        console.error(error)
      }
    }).catch(() => {})
  }
}

onMounted(() => {
  fetchUserInfo()
})

onActivated(() => {
  fetchUserInfo()
})
</script>

<style scoped>
.user-layout {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
  overflow-y: auto;
}

.logo-container {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #263445;
  padding: 0 15px;
}

.logo-text {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  margin-left: 10px;
}

.sidebar-menu {
  border: none;
}

.header {
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.header-left .page-title {
  font-size: 18px;
  font-weight: 500;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-info .nickname {
  color: #303133;
  font-weight: 500;
}

.user-info .balance {
  color: #67C23A;
  font-weight: 600;
  background: #f0f9eb;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 13px;
}

.dropdown-trigger {
  cursor: pointer;
  color: #909399;
  display: flex;
  align-items: center;
}

.main-content {
  background-color: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
