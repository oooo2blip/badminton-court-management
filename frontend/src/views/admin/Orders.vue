<template>
  <Layout>
    <div class="orders-container">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>订单管理</span>
            <el-select
              v-model="filterStatus"
              placeholder="筛选状态"
              clearable
              style="width: 150px"
              @change="fetchOrders"
            >
              <el-option label="待支付" value="pending" />
              <el-option label="已支付" value="paid" />
              <el-option label="已取消" value="cancelled" />
              <el-option label="已完成" value="completed" />
            </el-select>
          </div>
        </template>
        
        <el-table :data="orders" style="width: 100%" v-loading="loading">
          <el-table-column prop="id" label="订单号" width="80" />
          <el-table-column prop="user.username" label="用户" width="100" />
          <el-table-column prop="court.name" label="场地" width="120" />
          <el-table-column label="时段" width="180">
            <template #default="{ row }">
              {{ formatDate(row.booking_date) }}<br />
              {{ row.time_slot?.start_time }} - {{ row.time_slot?.end_time }}
            </template>
          </el-table-column>
          <el-table-column prop="total_price" label="金额" width="100">
            <template #default="{ row }">
              <span style="color: #f56c6c; font-weight: bold">
                ¥{{ row.total_price }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="创建时间" width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="250" fixed="right">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'paid'"
                type="success"
                size="small"
                @click="handleComplete(row)"
              >
                完成订单
              </el-button>
              <el-button
                v-if="row.status === 'pending' || row.status === 'paid'"
                type="danger"
                size="small"
                @click="handleCancel(row)"
              >
                取消
              </el-button>
              <el-button type="primary" size="small" link @click="handleView(row)">
                详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <el-empty v-if="orders.length === 0 && !loading" description="暂无订单数据" />
      </el-card>
      
      <el-dialog
        v-model="detailVisible"
        title="订单详情"
        width="500px"
      >
        <el-descriptions :column="1" border v-if="currentOrder">
          <el-descriptions-item label="订单号">
            {{ currentOrder.id }}
          </el-descriptions-item>
          <el-descriptions-item label="用户">
            {{ currentOrder.user?.username }}
          </el-descriptions-item>
          <el-descriptions-item label="场地">
            {{ currentOrder.court?.name }}
          </el-descriptions-item>
          <el-descriptions-item label="预约日期">
            {{ formatDate(currentOrder.booking_date) }}
          </el-descriptions-item>
          <el-descriptions-item label="时段">
            {{ currentOrder.time_slot?.start_time }} - {{ currentOrder.time_slot?.end_time }}
          </el-descriptions-item>
          <el-descriptions-item label="订单金额">
            <span style="color: #f56c6c; font-weight: bold; font-size: 18px">
              ¥{{ currentOrder.total_price }}
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="订单状态">
            <el-tag :type="getStatusType(currentOrder.status)">
              {{ getStatusText(currentOrder.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDateTime(currentOrder.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="支付时间" v-if="currentOrder.payment_time">
            {{ formatDateTime(currentOrder.payment_time) }}
          </el-descriptions-item>
          <el-descriptions-item label="取消时间" v-if="currentOrder.cancelled_time">
            {{ formatDateTime(currentOrder.cancelled_time) }}
          </el-descriptions-item>
          <el-descriptions-item label="备注" v-if="currentOrder.notes">
            {{ currentOrder.notes }}
          </el-descriptions-item>
        </el-descriptions>
        
        <template #footer>
          <el-button @click="detailVisible = false">关闭</el-button>
          <el-button
            v-if="currentOrder?.status === 'paid'"
            type="success"
            @click="handleComplete(currentOrder)"
          >
            完成订单
          </el-button>
          <el-button
            v-if="currentOrder?.status === 'pending' || currentOrder?.status === 'paid'"
            type="danger"
            @click="handleCancel(currentOrder)"
          >
            取消订单
          </el-button>
        </template>
      </el-dialog>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { orderApi, adminApi } from '@/api'
import Layout from './Layout.vue'

const loading = ref(false)
const orders = ref([])
const filterStatus = ref('')
const detailVisible = ref(false)
const currentOrder = ref(null)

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

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleDateString('zh-CN')
}

const formatDateTime = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const params = filterStatus.value ? { status: filterStatus.value } : {}
    orders.value = await orderApi.getList(params)
  } catch (error) {
    console.error('获取订单列表失败:', error)
    ElMessage.error('获取订单列表失败')
  } finally {
    loading.value = false
  }
}

const handleView = (order) => {
  currentOrder.value = order
  detailVisible.value = true
}

const handleComplete = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确定要完成订单 #${order.id} 吗？`,
      '完成确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await adminApi.completeOrder(order.id)
    ElMessage.success('订单已完成')
    fetchOrders()
    detailVisible.value = false
  } catch (error) {
    if (error !== 'cancel') {
      console.error('完成订单失败:', error)
    }
  }
}

const handleCancel = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消订单 #${order.id} 吗？`,
      '取消确认',
      {
        confirmButtonText: '确定取消',
        cancelButtonText: '再想想',
        type: 'warning'
      }
    )
    
    await orderApi.cancel(order.id)
    ElMessage.success('订单已取消')
    fetchOrders()
    detailVisible.value = false
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
    }
  }
}

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.orders-container {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
