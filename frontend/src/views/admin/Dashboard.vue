<template>
  <Layout>
    <div class="dashboard-container">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #409eff">
                <el-icon size="30"><OfficeBuilding /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ statistics.total_orders }}</div>
                <div class="stat-label">总订单数</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #67c23a">
                <el-icon size="30"><Money /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">¥{{ statistics.total_revenue }}</div>
                <div class="stat-label">总营收</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #e6a23c">
                <el-icon size="30"><Clock /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ statistics.pending_orders }}</div>
                <div class="stat-label">待处理订单</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #f56c6c">
                <el-icon size="30"><User /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ statistics.active_users }}</div>
                <div class="stat-label">活跃用户</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>最近订单</span>
            </template>
            <el-table :data="recentOrders" style="width: 100%" v-loading="loading">
              <el-table-column prop="id" label="订单号" width="80" />
              <el-table-column prop="user.username" label="用户" width="100" />
              <el-table-column prop="court.name" label="场地" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="getStatusType(row.status)">
                    {{ getStatusText(row.status) }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
        
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>热门用户排行</span>
            </template>
            <el-table :data="topUsers" style="width: 100%" v-loading="loading">
              <el-table-column prop="id" label="ID" width="60" />
              <el-table-column prop="username" label="用户名" />
              <el-table-column prop="order_count" label="订单数" width="100" />
              <el-table-column prop="total_spent" label="消费金额" width="120">
                <template #default="{ row }">
                  <span style="color: #f56c6c">¥{{ row.total_spent }}</span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { statisticsApi, orderApi } from '@/api'
import Layout from './Layout.vue'

const loading = ref(false)
const statistics = reactive({
  total_orders: 0,
  total_revenue: 0,
  pending_orders: 0,
  completed_orders: 0,
  cancelled_orders: 0,
  active_users: 0
})
const recentOrders = ref([])
const topUsers = ref([])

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
    const [stats, orders, users] = await Promise.all([
      statisticsApi.getOverview(),
      orderApi.getList({}),
      statisticsApi.getTopUsers(10)
    ])
    
    Object.assign(statistics, stats)
    recentOrders.value = orders.slice(0, 10)
    topUsers.value = users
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
.dashboard-container {
  max-width: 1400px;
  margin: 0 auto;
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
</style>
