<template>
  <Layout>
    <div class="settings-container">
      <el-card>
        <template #header>
          <span>系统设置</span>
        </template>
        
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="120px"
          style="max-width: 600px"
        >
          <el-divider content-position="left">基本设置</el-divider>
          
          <el-form-item label="场馆名称" prop="venueName">
            <el-input v-model="form.venueName" placeholder="请输入场馆名称" />
          </el-form-item>
          
          <el-form-item label="联系电话" prop="contactPhone">
            <el-input v-model="form.contactPhone" placeholder="请输入联系电话" />
          </el-form-item>
          
          <el-form-item label="场馆地址" prop="address">
            <el-input
              v-model="form.address"
              type="textarea"
              :rows="2"
              placeholder="请输入场馆地址"
            />
          </el-form-item>
          
          <el-form-item label="营业时间" prop="businessHours">
            <el-time-select
              v-model="form.openTime"
              placeholder="开始时间"
              style="width: 150px"
            />
            <span style="margin: 0 10px">至</span>
            <el-time-select
              v-model="form.closeTime"
              placeholder="结束时间"
              style="width: 150px"
            />
          </el-form-item>
          
          <el-divider content-position="left">预约设置</el-divider>
          
          <el-form-item label="提前预约天数" prop="advanceDays">
            <el-input-number
              v-model="form.advanceDays"
              :min="1"
              :max="30"
              style="width: 200px"
            />
            <span style="margin-left: 10px; color: #909399">天</span>
          </el-form-item>
          
          <el-form-item label="取消预约时限" prop="cancelHours">
            <el-input-number
              v-model="form.cancelHours"
              :min="1"
              :max="48"
              style="width: 200px"
            />
            <span style="margin-left: 10px; color: #909399">小时前可取消</span>
          </el-form-item>
          
          <el-divider content-position="left">通知设置</el-divider>
          
          <el-form-item label="预约提醒" prop="enableReminder">
            <el-switch v-model="form.enableReminder" />
            <span style="margin-left: 10px; color: #909399">开启预约前提醒</span>
          </el-form-item>
          
          <el-form-item label="提醒时间" prop="reminderMinutes" v-if="form.enableReminder">
            <el-input-number
              v-model="form.reminderMinutes"
              :min="30"
              :max="1440"
              style="width: 200px"
            />
            <span style="margin-left: 10px; color: #909399">分钟前提醒</span>
          </el-form-item>
          
          <el-form-item>
            <el-button type="primary" @click="handleSave" :loading="loading">
              保存设置
            </el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>
      
      <el-card style="margin-top: 20px">
        <template #header>
          <span>系统信息</span>
        </template>
        
        <el-descriptions :column="2" border>
          <el-descriptions-item label="系统版本">v1.0.0</el-descriptions-item>
          <el-descriptions-item label="前端框架">Vue 3</el-descriptions-item>
          <el-descriptions-item label="后端框架">FastAPI</el-descriptions-item>
          <el-descriptions-item label="数据库">SQLite</el-descriptions-item>
          <el-descriptions-item label="开发状态" :span="2">
            <el-tag type="success">开发完成</el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import Layout from './Layout.vue'

const loading = ref(false)
const formRef = ref(null)

const form = reactive({
  venueName: '羽毛球场馆',
  contactPhone: '400-123-4567',
  address: '北京市朝阳区XX路XX号',
  openTime: '08:00',
  closeTime: '22:00',
  advanceDays: 7,
  cancelHours: 24,
  enableReminder: true,
  reminderMinutes: 60
})

const rules = {
  venueName: [
    { required: true, message: '请输入场馆名称', trigger: 'blur' }
  ],
  contactPhone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' }
  ]
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  loading.value = true
  try {
    // 模拟保存操作
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('设置保存成功')
  } catch (error) {
    console.error('保存失败:', error)
    ElMessage.error('保存失败')
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  formRef.value.resetFields()
  ElMessage.info('已重置为默认值')
}
</script>

<style scoped>
.settings-container {
  max-width: 900px;
  margin: 0 auto;
}
</style>
