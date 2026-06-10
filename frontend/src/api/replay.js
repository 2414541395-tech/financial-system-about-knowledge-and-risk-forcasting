import api from './index'

export function getReplayCrisisEvents() {
  return api.get('/replay/crisis-events/')
}

export function getReplayData(crisisId) {
  return api.get(`/replay/${crisisId}/`)
}
