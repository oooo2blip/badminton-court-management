<template>
  <Layout>
    <div class="slots-container">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>时段配置</span>
            <el-select
              v-model="selectedCourtId"
              placeholder="选择场地"
              style="width: 200px"
              @change="fetchSlots"
              clearable
            >
              <el-option
                v-for="court in courts"
                :key="court.id"
                :label="court.name"
                :value="court.id"
              />
            </el-select>
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              新增时段
            </el-button>
          </div>
        </template>
        
        <el-table :data="slots" style="width: 100%" v-loading="loading">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="court.name" label="所属场地" />
          <el-table-column prop="start_time" label="开始时间" width="120" />
          <el-table-column prop="end_time" label="结束时间" width="120" />
          <el-table-column prop="price" label="价格(元)" width="120">
            <template #default="{ row }">
              <span style="color: #f56c6c; font-weight: bold">
                ¥{{ row.price }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="is_active" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'danger'">
                {{ row.is_active ? '启用' : '禁用' }}
              </el-tag>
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
        
        <el-empty v-if="slots.length === 0 && !loading" description="暂无时段数据" />
      </el-card>
      
      <el-dialog
        v-model="dialogVisible"
        :title="isEdit ? '编辑时段' : '新增时段'"
        width="500px"
      >
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="100px"
        >
          <el-form-item label="选择场地" prop="court_id">
            <el-select v-model="form.court_id" placeholder="请选择场地" style="width: 100%">
              <el-option
                v-for="court in courts"
                :key="court.id"
                :label="court.name"
                :value="court.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="开始时间" prop="start_time">
            <el-time-select
              v-model="form.start_time"
              placeholder="选择开始时间"
              start="08:00"
              step="00:30"
              end="22:00"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="结束时间" prop="end_time">
            <el-time-select
              v-model="form.end_time"
              placeholder="选择结束时间"
              start="08:00"
              step="00:30"
              end="22:00"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="价格(元)" prop="price">
            <el-input-number
              v-model="form.price"
              :min="0"
              :precision="2"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="状态" prop="is_active" v-if="isEdit">
            <el-radio-group v-model="form.is_active">
              <el-radio :label="1">启用</el-radio>
              <el-radio :label="0">禁用</el-radio>
            </el-radio-group>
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
import { courtApi, slotApi } from '@/api'
import Layout from './Layout.vue'

const loading = ref(false)
const submitLoading = ref(false)
const courts = ref([])
const slots = ref([])
const selectedCourtId = ref(null)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const form = reactive({
  id: null,
  court_id: null,
  start_time: '',
  end_time: '',
  price: 0,
  is_active: 1
})

const rules = {
  court_id: [
    { required: true, message: '请选择场地', trigger: 'change' }
  ],
  start_time: [
    { required: true, message: '请选择开始时间', trigger: 'change' }
  ],
  end_time: [
    { required: true, message: '请选择结束时间', trigger: 'change' }
  ],
  price: [
    { required: true, message: '请输入价格', trigger: 'blur' },
    { type: 'number', min: 0, message: '价格必须大于等于0', trigger: 'blur' }
  ]
}

const fetchCourts = async () => {
  try {
    courts.value = await courtApi.getList({})
  } catch (error) {
    console.error('获取场地列表失败:', error)
    ElMessage.error('获取场地列表失败')
  }
}

const fetchSlots = async () => {
  loading.value = true
  try {
    const params = selectedCourtId.value ? { court_id: selectedCourtId.value } : {}
    slots.value = await slotApi.getList(params)
  } catch (error) {
    console.error('获取时段列表失败:', error)
    ElMessage.error('获取时段列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  form.id = null
  form.court_id = selectedCourtId.value || null
  form.start_time = ''
  form.end_time = ''
  form.price = 0
  form.is_active = 1
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  form.id = row.id
  form.court_id = row.court_id
  form.start_time = row.start_time
  form.end_time = row.end_time
  form.price = row.price
  form.is_active = row.is_active
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除时段 "${row.start_time} - ${row.end_time}" 吗？`,
      '删除确认',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await slotApi.delete(row.id)
    ElMessage.success('删除成功')
    fetchSlots()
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
      await slotApi.update(form.id, {
        start_time: form.start_time,
        end_time: form.end_time,
        price: form.price,
        is_active: form.is_active
      })
      ElMessage.success('更新成功')
    } else {
      await slotApi.create({
        court_id: form.court_id,
        start_time: form.start_time,
        end_time: form.end_time,
        price: form.price
      })
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    fetchSlots()
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchCourts()
  fetchSlots()
})
</script>

<style scoped>
.slots-container {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}
</style>
