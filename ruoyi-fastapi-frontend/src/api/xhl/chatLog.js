import request from '@/utils/request'

// 查询 AI 对话会话列表
export function listSessions(query) {
  return request({
    url: '/xhl/ai/chat/session/list',
    method: 'get',
    params: query
  })
}

// 查询会话详情（含消息流）
export function getSessionDetail(conversationId) {
  return request({
    url: '/xhl/ai/chat/session/' + conversationId,
    method: 'get'
  })
}

// 删除会话
export function delSession(conversationId) {
  return request({
    url: '/xhl/ai/chat/session/' + conversationId,
    method: 'delete'
  })
}

// 批量删除会话（一次请求,避免 N+1）
export function delSessions(conversationIds) {
  return request({
    url: '/xhl/ai/chat/session/batch',
    method: 'delete',
    data: { conversationIds }
  })
}

// 总览统计
export function getOverview() {
  return request({
    url: '/xhl/ai/chat/overview',
    method: 'get'
  })
}
