<template>
  <el-container class="admin-layout">
    <el-aside width="220px" class="sidebar">
      <div class="logo-container">
        <el-icon :size="32" color="#fff">
          <Setting />
        </el-icon>
        <span class="logo-text">管理后台</span>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#67C23A"
        router
        class="sidebar-menu"
      >
        <el-menu-item index="/admin/bikes">
          <el-icon><Bicycle /></el-icon>
          <span>车辆管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/orders">
          <el-icon><Document /></el-icon>
          <span>订单管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/repair-tickets">
          <el-icon><Warning /></el-icon>
          <span>报修工单</span>
        </el-menu-item>
        
        <el-menu-item index="/map">
          <el-icon><ArrowLeft /></el-icon>
          <span>返回用户端</span>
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
            <el-tag type="danger" effect="dark" size="small">管理员</el-tag>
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
import { computed, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userApi } from '../../api'

const route = useRoute()
const router = useRouter()

const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const titles = {
    '/admin/bikes': '车辆管理',
    '/admin/orders': '订单管理',
    '/admin/users': '用户管理',
    '/admin/repair-tickets': '报修工单'
  }
  return titles[route.path] || '管理后台'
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
</script>

<style scoped>
.admin-layout {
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
