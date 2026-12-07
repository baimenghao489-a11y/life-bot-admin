import request from '@/utils/request'

// 查某用户所有记忆
export function listUserMemories(userId, category) {
  return request({
    url: '/xhl/user-memory/list',
    method: 'get',
    params: { userId, category }
  })
}

// 白名单 key
export function getAllowedKeys() {
  return request({
    url: '/xhl/user-memory/keys',
    method: 'get'
  })
}

// 新增
export function addMemory(data) {
  return request({
    url: '/xhl/user-memory',
    method: 'post',
    data
  })
}

// 编辑
export function updateMemory(id, data) {
  return request({
    url: `/xhl/user-memory/${id}`,
    method: 'put',
    data
  })
}

// 删除
export function deleteMemory(id) {
  return request({
    url: `/xhl/user-memory/${id}`,
    method: 'delete'
  })
}

// 从对话提取
export function extractMemories(userId, messages) {
  return request({
    url: '/xhl/user-memory/extract',
    method: 'post',
    data: { userId, messages }
  })
}
