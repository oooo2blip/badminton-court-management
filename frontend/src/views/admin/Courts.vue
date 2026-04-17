<template>
  <Layout>
    <div class="courts-container">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>场地管理</span>
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              新增场地
            </el-button>
          </div>
        </template>
        
        <el-table :data="courts" style="width: 100%" v-loading="loading">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="场地名称" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column prop="price_per_hour" label="单价(元/小时)" width="150">
            <template #default="{ row }">
              <span style="color: #f56c6c; font-weight: bold">
                ¥{{ row.price_per_hour }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === 'available' ? 'success' : 'danger'">
                {{ row.status === 'available' ? '可用' : '不可用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="handleEdit(row)">
                编辑
              </el-button>
              <el-button type="danger" size="small" @click="handleDelete(row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <el-empty v-if="courts.length === 0 && !loading" description="暂无场地数据" />
      </el-card>
      
      <el-dialog
        v-model="dialogVisible"
        :title="isEdit ? '编辑场地' : '新增场地'"
        width="500px"
      >
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="100px"
        >
          <el-form-item label="场地名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入场地名称" />
          </el-form-item>
          <el-form-item label="描述" prop="description">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="3"
              placeholder="请输入场地描述"
            />
          </el-form-item>
          <el-form-item label="单价(元/小时)" prop="price_per_hour">
            <el-input-number
              v-model="form.price_per_hour"
              :min="0"
              :precision="2"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="状态" prop="status" v-if="isEdit">
            <el-select v-model="form.status" style="width: 100%">
              <el-option label="可用" value="available" />
              <el-option label="维护中" value="maintenance" />
              <el-option label="不可用" value="unavailable" />
            </el-select>
          </el-form-item>
        </el-form>
        
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
            确定
          </el-button>
        </template>
      </el-dialog>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { courtApi } from '@/api'
import Layout from './Layout.vue'

const loading = ref(false)
const submitLoading = ref(false)
const courts = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const form = reactive({
  id: null,
  name: '',
  description: '',
  price_per_hour: 0,
  status: 'available'
})

const rules = {
  name: [
    { required: true, message: '请输入场地名称', trigger: 'blur' }
  ],
  price_per_hour: [
    { required: true, message: '请输入单价', trigger: 'blur' },
    { type: 'number', min: 0, message: '单价必须大于等于0', trigger: 'blur' }
  ]
}

const formatDateTime = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

const fetchCourts = async () => {
  loading.value = true
  try {
    courts.value = await courtApi.getList({})
  } catch (error) {
    console.error('获取场地列表失败:', error)
    ElMessage.error('获取场地列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  form.id = null
  form.name = ''
  form.description = ''
  form.price_per_hour = 0
  form.status = 'available'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  form.id = row.id
  form.name = row.name
  form.description = row.description
  form.price_per_hour = row.price_per_hour
  form.status = row.status
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除场地 "${row.name}" 吗？`,
      '删除确认',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await courtApi.delete(row.id)
    ElMessage.success('删除成功')
    fetchCourts()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    if (isEdit.value) {
      await courtApi.update(form.id, {
        name: form.name,
        description: form.description,
        price_per_hour: form.price_per_hour,
        status: form.status
      })
      ElMessage.success('更新成功')
    } else {
      await courtApi.create({
        name: form.name,
        description: form.description,
        price_per_hour: form.price_per_hour
      })
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    fetchCourts()
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchCourts()
})
</script>

<style scoped>
.courts-container {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
