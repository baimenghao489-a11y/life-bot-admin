import request from '@/utils/request'

// Token 用量总览（带趋势/模型/TOP 用户）
export function getTokenOverview({ days = 30, userId } = {}) {
  return request({
    url: '/xhl/ai/token/overview',
    method: 'get',
    params: { days, userId }
  })
}

// 每日趋势
export function getTokenDaily(days = 30) {
  return request({
    url: '/xhl/ai/token/daily',
    method: 'get',
    params: { days }
  })
}
