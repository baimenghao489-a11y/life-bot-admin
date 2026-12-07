import request from '@/utils/request'

export function getDashboardOverview({ days = 7 } = {}) {
  return request({
    url: '/xhl/ai/dashboard/overview',
    method: 'get',
    params: { days }
  })
}
