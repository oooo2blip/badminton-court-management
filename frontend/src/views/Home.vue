<template>
  <Layout>
    <div class="home-container">
      <el-row :gutter="20">
        <el-col :span="24">
          <el-card class="welcome-card">
            <div class="welcome-content">
              <div class="welcome-text">
                <h2>欢迎使用羽毛球场馆管理系统</h2>
                <p>便捷的在线预约，专业的场地管理</p>
              </div>
              <div class="welcome-actions">
                <el-button type="primary" size="large" @click="goToBooking">
                  立即预约场地
                </el-button>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #409eff">
                <el-icon size="30"><OfficeBuilding /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ courtsCount }}</div>
                <div class="stat-label">可用场地</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #67c23a">
                <el-icon size="30"><Calendar /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ pendingOrders }}</div>
                <div class="stat-label">待支付订单</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #e6a23c">
                <el-icon size="30"><Document /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ paidOrders }}</div>
                <div class="stat-label">已支付订单</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #f56c6c">
                <el-icon size="30"><Clock /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ slotsCount }}</div>
                <div class="stat-label">可用时段</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>快速导航</span>
            </template>
            <div class="quick-nav">
              <div class="nav-item" @click="goToCourts">
                <el-icon size="40" color="#409eff"><OfficeBuilding /></el-icon>
                <span>查看场地</span>
              </div>
              <div class="nav-item" @click="goToBooking">
                <el-icon size="40" color="#67c23a"><Calendar /></el-icon>
                <span>在线预约</span>
              </div>
              <div class="nav-item" @click="goToOrders">
                <el-icon size="40" color="#e6a23c"><Document /></el-icon>
                <span>我的订单</span>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>最近订单</span>
            </template>
            <el-table :data="recentOrders" style="width: 100%" v-loading="loading">
              <el-table-column prop="court.name" label="场地" />
              <el-table-column prop="time_slot.start_time" label="时段">
                <template #default="{ row }">
                  {{ row.time_slot?.start_time }} - {{ row.time_slot?.end_time }}
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态">
                <template #default="{ row }">
                  <el-tag :type="getStatusType(row.status)">
                    {{ getStatusText(row.status) }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-if="recentOrders.length === 0 && !loading" description="暂无订单" />
          </el-card>
        </el-col>
      </el-row>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { courtApi, slotApi, orderApi } from '@/api'
import Layout from '@/components/Layout.vue'

const router = useRouter()

const loading = ref(false)
const courtsCount = ref(0)
const slotsCount = ref(0)
const pendingOrders = ref(0)
const paidOrders = ref(0)
const recentOrders = ref([])

const goToCourts = () => router.push('/courts')
const goToBooking = () => router.push('/booking')
const goToOrders = () => router.push('/orders')

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    paid: 'success',
    cancelled: 'danger',
    completed: 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待支付',
    paid: '已支付',
    cancelled: '已取消',
    completed: '已完成'
  }
  return texts[status] || status
}

const fetchData = async () => {
  loading.value = true
  try {
    const [courts, slots, orders] = await Promise.all([
      courtApi.getList({ status: 'available' }),
      slotApi.getList({ is_active: 1 }),
      orderApi.getList({})
    ])
    
    courtsCount.value = courts.length
    slotsCount.value = slots.length
    pendingOrders.value = orders.filter(o => o.status === 'pending').length
    paidOrders.value = orders.filter(o => o.status === 'paid').length
    recentOrders.value = orders.slice(0, 5)
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.welcome-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #fff;
}

.welcome-text h2 {
  margin: 0 0 10px 0;
  font-size: 24px;
}

.welcome-text p {
  margin: 0;
  opacity: 0.9;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.quick-nav {
  display: flex;
  justify-content: space-around;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 20px;
  border-radius: 10px;
  transition: background-color 0.3s;
}

.nav-item:hover {
  background-color: #f5f7fa;
}

.nav-item span {
  font-size: 14px;
  color: #606266;
}
</style>
