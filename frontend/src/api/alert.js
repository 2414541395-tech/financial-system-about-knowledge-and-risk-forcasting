import api from './index'

export function getCountriesStatus() {
  return api.get('/alert/countries-status/')
}

export function runPredict(countryId) {
  return api.post('/alert/predict/', { country_id: countryId })
}

export function getAlertHistory(params) {
  return api.get('/alert/history/', { params })
}

export function getAiAnalysis(countryId, indicatorSnapshot) {
  return api.post('/alert/ai-analysis/', {
    country_id: countryId,
    indicator_snapshot: indicatorSnapshot
  })
}
