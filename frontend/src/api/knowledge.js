import api from './index'

export function getArticles(params) {
  return api.get('/knowledge/articles/', { params })
}

export function getArticleDetail(id) {
  return api.get(`/knowledge/articles/${id}/`)
}
