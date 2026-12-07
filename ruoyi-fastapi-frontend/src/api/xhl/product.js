import request from '@/utils/request'

// 分页查询
export function listProducts(query) {
  return request({
    url: '/xhl/ai/product/page',
    method: 'get',
    params: query
  })
}

// 商品详情
export function getProduct(id) {
  return request({
    url: '/xhl/ai/product/' + id,
    method: 'get'
  })
}

// 新增
export function addProduct(data) {
  return request({
    url: '/xhl/ai/product',
    method: 'post',
    data
  })
}

// 编辑
export function updateProduct(data) {
  return request({
    url: '/xhl/ai/product',
    method: 'put',
    data
  })
}

// 删除
export function delProducts(productIds) {
  return request({
    url: '/xhl/ai/product',
    method: 'delete',
    data: { productIds }
  })
}

// 上下架
export function toggleStatus(id, status) {
  return request({
    url: `/xhl/ai/product/${id}/status`,
    method: 'put',
    data: { status }
  })
}

// 同步向量
export function syncVector(productIds) {
  return request({
    url: '/xhl/ai/product/sync-vector',
    method: 'post',
    data: { productIds }
  })
}
