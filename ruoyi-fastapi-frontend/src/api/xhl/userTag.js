import request from '@/utils/request'

// 标签列表
export function listTags(query) {
  return request({
    url: '/xhl/user-tag/list',
    method: 'get',
    params: query
  })
}

// 标签分布
export function getTagStats() {
  return request({
    url: '/xhl/user-tag/stats',
    method: 'get'
  })
}

// 某标签下的用户
export function getUsersByTag(tagId, limit = 100) {
  return request({
    url: `/xhl/user-tag/${tagId}/users`,
    method: 'get',
    params: { limit }
  })
}

// 某用户的所有标签
export function getUserTags(userId) {
  return request({
    url: `/xhl/user-tag/user/${userId}`,
    method: 'get'
  })
}

// 给用户打标
export function tagUser(userId, tagId, source = 'manual') {
  return request({
    url: '/xhl/user-tag/tag-user',
    method: 'post',
    data: { userId, tagId, source }
  })
}

// 取消打标
export function untagUser(userId, tagId) {
  return request({
    url: '/xhl/user-tag/untag-user',
    method: 'post',
    data: { userId, tagId }
  })
}

// AI 自动打标
export function autoTag(userId, keywords) {
  return request({
    url: '/xhl/user-tag/auto-tag',
    method: 'post',
    data: { userId, keywords }
  })
}

// 新增标签
export function addTag(data) {
  return request({
    url: '/xhl/user-tag',
    method: 'post',
    data
  })
}

// 编辑标签
export function updateTag(id, data) {
  return request({
    url: `/xhl/user-tag/${id}`,
    method: 'put',
    data
  })
}

// 删除标签
export function deleteTag(id) {
  return request({
    url: `/xhl/user-tag/${id}`,
    method: 'delete'
  })
}
