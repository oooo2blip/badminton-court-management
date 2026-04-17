<template>
  <Layout>
    <div class="booking-container">
      <el-card>
        <template #header>
          <span>在线预约</span>
        </template>
        
        <el-form
          ref="bookingFormRef"
          :model="bookingForm"
          :rules="bookingRules"
          label-width="100px"
          style="max-width: 600px"
        >
          <el-form-item label="选择场地" prop="court_id">
            <el-select
              v-model="bookingForm.court_id"
              placeholder="请选择场地"
              style="width: 100%"
              @change="handleCourtChange"
            >
              <el-option
                v-for="court in courts"
                :key="court.id"
                :label="court.name"
                :value="court.id"
                :disabled="court.status !== 'available'"
              />
            </el-select>
          </el-form-item>
          
          <el-form-item label="预约日期" prop="booking_date">
            <el-date-picker
              v-model="bookingForm.booking_date"
              type="date"
              placeholder="选择日期"
              style="width: 100%"
              :disabled-date="disabledDate"
              value-format="YYYY-MM-DDTHH:mm:ss"
            />
          </el-form-item>
          
          <el-form-item label="选择时段" prop="time_slot_id">
            <el-select
              v-model="bookingForm.time_slot_id"
              placeholder="请选择时段"
              style="width: 100%"
              :disabled="!bookingForm.court_id"
            >
              <el-option
                v-for="slot in availableSlots"
                :key="slot.id"
                :label="`${slot.start_time} - ${slot.end_time} (¥${slot.price})`"
                :value="slot.id"
              />
            </el-select>
          </el-form-item>
          
          <el-form-item label="备注" prop="notes">
            <el-input
              v-model="bookingForm.notes"
              type="textarea"
              :rows="3"
              placeholder="请输入备注信息（选填）"
            />
          </el-form-item>
          
          <el-form-item v-if="selectedSlot">
            <el-alert
              title="预约信息确认"
              type="info"
              :closable="false"
            >
              <template #default>
                <div>
                  <p>场地：{{ selectedCourt?.name }}</p>
                  <p>时段：{{ selectedSlot?.start_time }} - {{ selectedSlot?.end_time }}</p>
                  <p>价格：<strong style="color: #f56c6c; font-size: 18px">¥{{ selectedSlot?.price }}</strong></p>
                </div>
              </template>
            </el-alert>
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              :loading="loading"
              @click="handleSubmit"
            >
              提交预约
            </el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { courtApi, slotApi, orderApi } from '@/api'
import Layout from '@/components/Layout.vue'

const route = useRoute()
const router = useRouter()

const bookingFormRef = ref(null)
const loading = ref(false)
const courts = ref([])
const slots = ref([])

const bookingForm = reactive({
  court_id: null,
  booking_date: null,
  time_slot_id: null,
  notes: ''
})

const bookingRules = {
  court_id: [
    { required: true, message: '请选择场地', trigger: 'change' }
  ],
  booking_date: [
    { required: true, message: '请选择预约日期', trigger: 'change' }
  ],
  time_slot_id: [
    { required: true, message: '请选择时段', trigger: 'change' }
  ]
}

const selectedCourt = computed(() => {
  return courts.value.find(c => c.id === bookingForm.court_id)
})

const selectedSlot = computed(() => {
  return slots.value.find(s => s.id === bookingForm.time_slot_id)
})

const availableSlots = computed(() => {
  if (!bookingForm.court_id) return []
  return slots.value.filter(
    s => s.court_id === bookingForm.court_id && s.is_active
  )
})

const disabledDate = (time) => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return time.getTime() < today.getTime()
}

const handleCourtChange = () => {
  bookingForm.time_slot_id = null
}

const handleReset = () => {
  bookingFormRef.value.resetFields()
}

const handleSubmit = async () => {
  const valid = await bookingFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  loading.value = true
  try {
    await orderApi.create({
      court_id: bookingForm.court_id,
      time_slot_id: bookingForm.time_slot_id,
      booking_date: bookingForm.booking_date,
      notes: bookingForm.notes
    })
    
    ElMessage.success('预约成功！请前往订单页面支付')
    router.push('/orders')
  } catch (error) {
    console.error('预约失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchData = async () => {
  try {
    courts.value = await courtApi.getList({ status: 'available' })
    slots.value = await slotApi.getList({ is_active: 1 })
    
    if (route.query.courtId) {
      bookingForm.court_id = parseInt(route.query.courtId)
    }
  } catch (error) {
    console.error('获取数据失败:', error)
    ElMessage.error('获取数据失败')
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.booking-container {
  max-width: 800px;
  margin: 0 auto;
}
</style>
