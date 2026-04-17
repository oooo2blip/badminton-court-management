<template>
  <Layout>
    <div class="statistics-container">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background: #409eff">
                <el-icon size="30"><Document /></el-icon>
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
              <div class="card-header">
                <span>每日营收趋势</span>
                <el-select v-model="days" placeholder="选择天数" style="width: 120px" @change="fetchDailyStats">
                  <el-option label="近7天" :value="7" />
                  <el-option label="近14天" :value="14" />
                  <el-option label="近30天" :value="30" />
                </el-select>
              </div>
            </template>
            
            <el-table :data="dailyStats" style="width: 100%" v-loading="loading">
              <el-table-column prop="date" label="日期" width="150" />
              <el-table-column prop="order_count" label="订单数" width="120" />
              <el-table-column prop="revenue" label="营收(元)" width="150">
                <template #default="{ row }">
                  <span style="color: #f56c6c; font-weight: bold">
                    ¥{{ row.revenue }}
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
        
        <el-col :span="12">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>消费排行</span>
                <el-select v-model="topLimit" placeholder="显示数量" style="width: 120px" @change="fetchTopUsers">
                  <el-option label="Top 10" :value="10" />
                  <el-option label="Top 20" :value="20" />
                  <el-option label="Top 50" :value="50" />
                </el-select>
              </div>
            </template>
            
            <el-table :data="topUsers" style="width: 100%" v-loading="loading">
              <el-table-column type="index" label="排名" width="80">
                <template #default="{ $index }">
                  <span :style="{ color: $index < 3 ? '#f56c6c' : '' }">
                    {{ $index + 1 }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="username" label="用户名" />
              <el-table-column prop="order_count" label="订单数" width="100" />
              <el-table-column prop="total_spent" label="消费金额" width="150">
                <template #default="{ row }">
                  <span style="color: #f56c6c; font-weight: bold">
                    ¥{{ row.total_spent }}
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
      
      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>订单状态统计</span>
            </template>
            
            <el-row :gutter="20">
              <el-col :span="6">
                <div class="status-stat">
                  <div class="status-value" style="color: #e6a23c">
                    {{ statistics.pending_orders }}
                  </div>
                  <div class="status-label">待支付</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="status-stat">
                  <div class="status-value" style="color: #67c23a">
                    {{ statistics.completed_orders }}
                  </div>
                  <div class="status-label">已完成</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="status-stat">
                  <div class="status-value" style="color: #f56c6c">
                    {{ statistics.cancelled_orders }}
                  </div>
                  <div class="status-label">已取消</div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { statisticsApi } from '@/api'
import Layout from './Layout.vue'

const loading = ref(false)
const days = ref(7)
const topLimit = ref(10)

const statistics = reactive({
  total_orders: 0,
  total_revenue: 0,
  pending_orders: 0,
  completed_orders: 0,
  cancelled_orders: 0,
  active_users: 0
})

const dailyStats = ref([])
const topUsers = ref([])

const fetchOverview = async () => {
  try {
    const res = await statisticsApi.getOverview()
    Object.assign(statistics, res)
  } catch (error) {
    console.error('获取概览数据失败:', error)
    ElMessage.error('获取概览数据失败')
  }
}

const fetchDailyStats = async () => {
  loading.value = true
  try {
    dailyStats.value = await statisticsApi.getDaily(days.value)
  } catch (error) {
    console.error('获取每日统计失败:', error)
    ElMessage.error('获取每日统计失败')
  } finally {
    loading.value = false
  }
}

const fetchTopUsers = async () => {
  loading.value = true
  try {
    topUsers.value = await statisticsApi.getTopUsers(topLimit.value)
  } catch (error) {
    console.error('获取用户排行失败:', error)
    ElMessage.error('获取用户排行失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchOverview()
  fetchDailyStats()
  fetchTopUsers()
})
</script>

<style scoped>
.statistics-container {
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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-stat {
  text-align: center;
  padding: 20px;
}

.status-value {
  font-size: 32px;
  font-weight: bold;
}

.status-label {
  font-size: 14px;
  color: #909399;
  margin-top: 10px;
}
</style>
