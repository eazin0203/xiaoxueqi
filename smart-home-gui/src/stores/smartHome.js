import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { smartHomeApi } from '../api/smartHomeApi'

export const useSmartHomeStore = defineStore('smartHome', () => {
  const isOnline = ref(false)
  const syncTime = ref('--:--:--')
  const loading = ref(false)
  const accessLogs = ref([])
  const faceCursor = ref(0)
  const people = ref([])
  const history = ref([])
  const dashboard = ref({
    temperature: 0,
    threshold: 30,
    fanOn: false,
    doorOpen: false,
    brightness: 0,
    lightOn: false,
    acOn: false,
    windowOpen: false,
    balconyOpen: false,
    camera: {
      fileName: '',
      status: '监控中',
      faceResult: '等待识别',
      detections: []
    },
    lastAccess: '等待识别'
  })

  const isHot = computed(() => dashboard.value.temperature >= dashboard.value.threshold)
  const fanText = computed(() => dashboard.value.fanOn ? '风扇运行中' : '风扇待机')
  const doorText = computed(() => dashboard.value.doorOpen ? '已开门' : '已上锁')

  function markSynced() {
    syncTime.value = new Date().toLocaleTimeString('zh-CN', { hour12: false })
    isOnline.value = true
  }

  async function bootstrap() {
    if (loading.value || people.value.length) return
    loading.value = true
    const [dashboardData, peopleData, historyData] = await Promise.all([
      smartHomeApi.getDashboard(),
      smartHomeApi.getPeople(),
      smartHomeApi.getHistory(12)
    ])
    dashboard.value = dashboardData
    people.value = peopleData
    history.value = historyData
    addAccessLog('系统启动，等待门禁识别。')
    markSynced()
    loading.value = false
  }

  function addAccessLog(message) {
    accessLogs.value.unshift({
      id: `${Date.now()}-${Math.random()}`,
      time: new Date().toLocaleTimeString('zh-CN', { hour12: false }),
      message
    })
  }

  async function setDevice(device, payload) {
    await smartHomeApi.controlDevice(device, payload)
    dashboard.value = { ...dashboard.value, ...payload }
    markSynced()
  }

  async function setBrightness(value) {
    const brightness = Number(value)
    await setDevice('light', { brightness, lightOn: brightness > 0 })
  }

  async function toggleDoor() {
    await setDevice('door', { doorOpen: !dashboard.value.doorOpen })
    dashboard.value.lastAccess = dashboard.value.doorOpen ? '远程开门' : '远程上锁'
  }

  async function toggleFan() {
    await setDevice('fan', { fanOn: !dashboard.value.fanOn })
  }

  async function toggleAc() {
    await setDevice('ac', { acOn: !dashboard.value.acOn })
  }

  async function toggleLight() {
    const next = !dashboard.value.lightOn
    await setDevice('light', { lightOn: next, brightness: next ? Math.max(dashboard.value.brightness, 62) : 0 })
  }

  async function toggleWindow() {
    await setDevice('window', { windowOpen: !dashboard.value.windowOpen })
  }

  async function setThreshold(value) {
    const threshold = Number(value)
    dashboard.value.threshold = threshold
    if (dashboard.value.temperature >= threshold) {
      dashboard.value.fanOn = true
    }
    markSynced()
  }

  async function captureSnapshot() {
    const snapshot = await smartHomeApi.captureSnapshot()
    dashboard.value.camera = {
      ...dashboard.value.camera,
      fileName: snapshot.fileName,
      status: '已保存',
      detections: snapshot.detections
    }
    markSynced()
    window.setTimeout(() => {
      dashboard.value.camera.status = '监控中'
    }, 1400)
  }

  async function recognizeFace(name) {
    const result = await smartHomeApi.recognizeFace(name)
    dashboard.value.doorOpen = result.allowed
    dashboard.value.camera.faceResult = result.allowed ? `授权人员：${result.name}` : `非授权人员：${result.name}`
    dashboard.value.lastAccess = result.allowed ? `${result.name} 已通过` : `${result.name} 被拒绝`
    addAccessLog(result.allowed ? `${result.name} 人脸识别通过，门禁已打开。` : `${result.name} 未授权，门禁保持上锁。`)
    markSynced()
  }

  async function simulateFaceRecognition() {
    const sequence = ['李同学', '王同学', '陌生人']
    await recognizeFace(sequence[faceCursor.value])
    faceCursor.value = (faceCursor.value + 1) % sequence.length
  }

  async function detectLampAndTurnOn() {
    dashboard.value.camera.status = '检测到灯泡'
    await setDevice('light', { lightOn: true, brightness: 100 })
    window.setTimeout(() => {
      dashboard.value.camera.status = '监控中'
    }, 1600)
  }

  async function loadHistory(hours) {
    history.value = await smartHomeApi.getHistory(hours)
    markSynced()
  }

  return {
    isOnline,
    syncTime,
    loading,
    accessLogs,
    people,
    history,
    dashboard,
    isHot,
    fanText,
    doorText,
    bootstrap,
    setBrightness,
    toggleDoor,
    toggleFan,
    toggleAc,
    toggleLight,
    toggleWindow,
    setThreshold,
    captureSnapshot,
    recognizeFace,
    simulateFaceRecognition,
    detectLampAndTurnOn,
    loadHistory
  }
})
