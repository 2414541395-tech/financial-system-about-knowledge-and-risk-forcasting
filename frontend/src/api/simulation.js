import api from './index'

export function getCrisisEvents() {
  return api.get('/simulation/crisis-events/')
}

export function getCorrelationMatrix(crisisId) {
  return api.get('/simulation/correlation-matrix/', { params: { crisis_id: crisisId } })
}

export function runSimulation(params) {
  return api.post('/simulation/run/', params)
}

export function saveSimulation(params) {
  return api.post('/simulation/save/', params)
}

export function getSimulationHistory(params) {
  return api.get('/simulation/history/', { params })
}
