export const mockState = {
  temperature: 28.4,
  threshold: 30,
  fanOn: false,
  doorOpen: false,
  brightness: 62,
  lightOn: true,
  acOn: false,
  windowOpen: true,
  balconyOpen: false,
  camera: {
    fileName: 'camera_20260706_1008.jpg',
    status: '监控中',
    faceResult: '授权人员：李同学',
    detections: [
      { label: 'person', confidence: 0.94 },
      { label: 'lamp', confidence: 0.87 }
    ]
  },
  lastAccess: '等待识别'
}

export const mockPeople = [
  { id: 1, name: '李同学', role: '组员', access: '授权', last: '10:08' },
  { id: 2, name: '王同学', role: '组员', access: '授权', last: '09:42' },
  { id: 3, name: '陌生人', role: '访客', access: '拒绝', last: '无记录' }
]

export const mockHistory = [
  { time: '08:00', temperature: 26.8, brightness: 48, door: '关', window: '关' },
  { time: '09:00', temperature: 27.2, brightness: 55, door: '关', window: '开' },
  { time: '10:00', temperature: 28.4, brightness: 62, door: '关', window: '开' },
  { time: '11:00', temperature: 29.1, brightness: 66, door: '关', window: '开' },
  { time: '12:00', temperature: 30.3, brightness: 72, door: '关', window: '关' },
  { time: '13:00', temperature: 31.0, brightness: 70, door: '关', window: '关' },
  { time: '14:00', temperature: 29.7, brightness: 58, door: '开', window: '关' },
  { time: '15:00', temperature: 28.9, brightness: 54, door: '关', window: '关' },
  { time: '16:00', temperature: 28.1, brightness: 60, door: '关', window: '开' },
  { time: '17:00', temperature: 27.5, brightness: 65, door: '关', window: '开' },
  { time: '18:00', temperature: 27.0, brightness: 72, door: '关', window: '关' },
  { time: '19:00', temperature: 26.6, brightness: 80, door: '关', window: '关' }
]
