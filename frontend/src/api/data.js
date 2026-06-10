import api from './index'

export function getRiskOverview() {
  return api.get('/home/risk-overview/')
}

export function getHomeNotice() {
  return api.get('/home/notice/')
}

export function getHomeStats() {
  return api.get('/home/stats/')
}

export function getCountries() {
  return api.get('/data/countries/')
}

export function getIndicatorTypes() {
  return api.get('/data/indicator-types/')
}

export function getMacroData(params, options = {}) {
  return api.get('/data/macro/', { params, ...options })
}

export function getMarketData(params, options = {}) {
  return api.get('/data/market/', { params, ...options })
}

export function getTimeseries(params, options = {}) {
  return api.get('/data/timeseries/', { params, ...options })
}
