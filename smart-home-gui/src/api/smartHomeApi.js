import { request } from './http'
import { mockState, mockPeople, mockHistory } from './smartHomeMock'

const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'

function wait(data, delay = 180) {
  return new Promise((resolve) => {
    window.setTimeout(() => resolve(structuredClone(data)), delay)
  })
}

export const smartHomeApi = {
  getDashboard() {
    return USE_MOCK ? wait(mockState) : request('/dashboard')
  },
  getPeople() {
    return USE_MOCK ? wait(mockPeople) : request('/authorized-people')
  },
  getHistory(hours = 12) {
    return USE_MOCK ? wait(mockHistory.slice(-hours)) : request(`/history?hours=${hours}`)
  },
  controlDevice(device, payload) {
    return USE_MOCK ? wait({ ok: true, device, ...payload }, 100) : request(`/devices/${device}`, {
      method: 'PATCH',
      body: payload
    })
  },
  recognizeFace(name) {
    const person = mockPeople.find((item) => item.name === name)
    return USE_MOCK
      ? wait({ name, allowed: person?.access === '授权' }, 160)
      : request('/access/face-recognition', { method: 'POST', body: { name } })
  },
  captureSnapshot() {
    const stamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14)
    return USE_MOCK
      ? wait({ fileName: `camera_${stamp}.jpg`, detections: mockState.camera.detections }, 160)
      : request('/camera/snapshot', { method: 'POST' })
  }
}
