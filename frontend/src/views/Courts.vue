<template>
  <Layout>
    <div class="courts-container">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>场地列表</span>
            <el-input
              v-model="searchKeyword"
              placeholder="搜索场地名称"
              style="width: 200px"
              clearable
              @clear="handleSearch"
              @keyup.enter="handleSearch"
            >
              <template #append>
                <el-button icon="Search" @click="handleSearch" />
              </template>
            </el-input>
          </div>
        </template>
        
        <el-row :gutter="20">
          <el-col :span="8" v-for="court in filteredCourts" :key="court.id">
            <el-card class="court-card" shadow="hover">
              <div class="court-image">
                <el-icon size="80" color="#409eff"><OfficeBuilding /></el-icon>
              </div>
              <div class="court-info">
                <h3 class="court-name">{{ court.name }}</h3>
                <p class="court-desc" v-if="court.description">{{ court.description }}</p>
                <div class="court-price">
                  <span class="price-label">价格：</span>
                  <span class="price-value">¥{{ court.price_per_hour }}/小时</span>
                </div>
                <div class="court-status">
                  <el-tag :type="court.status === 'available' ? 'success' : 'danger'">
                    {{ court.status === 'available' ? '可用' : '不可用' }}
                  </el-tag>
                </div>
              </div>
              <div class="court-actions">
                <el-button
                  type="primary"
                  :disabled="court.status !== 'available'"
                  @click="handleBook(court)"
                >
                  立即预约
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>
        
        <el-empty v-if="filteredCourts.length === 0" description="暂无场地数据" />
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { courtApi } from '@/api'
import Layout from '@/components/Layout.vue'

const router = useRouter()

const courts = ref([])
const searchKeyword = ref('')

const filteredCourts = computed(() => {
  if (!searchKeyword.value) return courts.value
  return courts.value.filter(court => 
    court.name.includes(searchKeyword.value)
  )
})

const handleSearch = () => {
  // 已经通过computed过滤
}

const handleBook = (court) => {
  router.push({
    path: '/booking',
    query: { courtId: court.id }
  })
}

const fetchCourts = async () => {
  try {
    courts.value = await courtApi.getList({})
  } catch (error) {
    console.error('获取场地列表失败:', error)
    ElMessage.error('获取场地列表失败')
  }
}

onMounted(() => {
  fetchCourts()
})
</script>

<style scoped>
.courts-container {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.court-card {
  margin-bottom: 20px;
  transition: transform 0.3s, box-shadow 0.3s;
}

.court-card:hover {
  transform: translateY(-5px);
}

.court-image {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px 0;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 4px;
}

.court-info {
  padding: 20px 0;
}

.court-name {
  margin: 0 0 10px 0;
  font-size: 18px;
  color: #303133;
}

.court-desc {
  margin: 0 0 15px 0;
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.court-price {
  margin-bottom: 15px;
}

.price-label {
  font-size: 14px;
  color: #606266;
}

.price-value {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.court-status {
  margin-bottom: 15px;
}

.court-actions {
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
  text-align: center;
}
</style>
