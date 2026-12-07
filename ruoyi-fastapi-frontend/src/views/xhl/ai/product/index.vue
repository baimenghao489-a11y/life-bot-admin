<template>
  <div class="app-container">
    <!-- 搜索栏 -->
    <el-form :model="queryParams" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="SKU" prop="skuId">
        <el-input v-model="queryParams.skuId" placeholder="商品 SKU" clearable style="width: 160px" @keyup.enter="handleQuery" />
      </el-form-item>
      <el-form-item label="商品名" prop="name">
        <el-input v-model="queryParams.name" placeholder="商品名" clearable style="width: 200px" @keyup.enter="handleQuery" />
      </el-form-item>
      <el-form-item label="关键词" prop="keyword">
        <el-input v-model="queryParams.keyword" placeholder="搜索描述/标签" clearable style="width: 200px" @keyup.enter="handleQuery" />
      </el-form-item>
      <el-form-item label="状态" prop="status">
        <el-select v-model="queryParams.status" placeholder="全部" clearable style="width: 120px">
          <el-option label="上架" :value="1" />
          <el-option label="下架" :value="0" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="Search" @click="handleQuery">搜索</el-button>
        <el-button icon="Refresh" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <!-- 工具栏 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain icon="Plus" @click="handleAdd" v-hasPermi="['xhl:ai:product:add']">新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="danger" plain icon="Delete" :disabled="multiple" @click="handleDelete" v-hasPermi="['xhl:ai:product:remove']">删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain icon="Refresh" :disabled="multiple" @click="handleSync" v-hasPermi="['xhl:ai:product:sync']">同步向量</el-button>
      </el-col>
      <right-toolbar v-model:showSearch="showSearch" @queryTable="getList" />
    </el-row>

    <!-- 表格 -->
    <el-table
      v-loading="loading"
      :data="productList"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="50" align="center" />
      <el-table-column label="ID" prop="id" width="60" align="center" />
      <el-table-column label="SKU" prop="skuId" width="120" :show-overflow-tooltip="true" />
      <el-table-column label="商品名" prop="name" min-width="180" :show-overflow-tooltip="true" />
      <el-table-column label="品牌" prop="brand" width="100" />
      <el-table-column label="品类" prop="category" width="100" />
      <el-table-column label="价格" prop="price" width="80" align="right">
        <template #default="scope">¥{{ scope.row.price }}</template>
      </el-table-column>
      <el-table-column label="同步" prop="vectorSyncStatus" width="80" align="center">
        <template #default="scope">
          <el-tag :type="syncTagType(scope.row.vectorSyncStatus)" size="small">
            {{ syncLabel(scope.row.vectorSyncStatus) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="浏览/推荐" width="120" align="center">
        <template #default="scope">
          <span>{{ scope.row.viewCount }} / {{ scope.row.recommendCount }}</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" prop="status" width="80" align="center">
        <template #default="scope">
          <el-switch
            v-model="scope.row.status"
            :active-value="1"
            :inactive-value="0"
            @change="handleStatusChange(scope.row)"
            v-hasPermi="['xhl:ai:product:edit']"
          />
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" width="160" class-name="small-padding fixed-width">
        <template #default="scope">
          <el-button link type="primary" icon="Edit" @click="handleEdit(scope.row)" v-hasPermi="['xhl:ai:product:edit']">编辑</el-button>
          <el-button link type="primary" icon="Delete" @click="handleDeleteOne(scope.row)" v-hasPermi="['xhl:ai:product:remove']">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total > 0"
      :total="total"
      v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize"
      @pagination="getList"
    />

    <!-- 新增/编辑对话框 -->
    <el-dialog :title="dialogTitle" v-model="open" width="700px" append-to-body>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row>
          <el-col :span="12">
            <el-form-item label="SKU" prop="skuId">
              <el-input v-model="form.skuId" :disabled="!!form.id" placeholder="如 p_xxx" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品名" prop="name">
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="品牌" prop="brand">
              <el-input v-model="form.brand" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标人群" prop="targetAudience">
              <el-input v-model="form.targetAudience" placeholder="如 银发/中年" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="品类一级" prop="category">
              <el-input v-model="form.category" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="品类二级" prop="subCategory">
              <el-input v-model="form.subCategory" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="价格" prop="price">
              <el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="原价" prop="originalPrice">
              <el-input-number v-model="form.originalPrice" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="主图 URL" prop="imageUrl">
          <el-input v-model="form.imageUrl" placeholder="https://..." />
        </el-form-item>
        <el-form-item label="标签" prop="tags">
          <el-input v-model="form.tags" placeholder="逗号分隔，如 补钙,老年人,无糖" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="精选" prop="isFeatured">
          <el-switch v-model="form.isFeatured" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="open = false">取 消</el-button>
        <el-button type="primary" @click="submitForm">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup name="XhlProduct">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listProducts, getProduct, addProduct, updateProduct, delProducts, toggleStatus, syncVector } from '@/api/xhl/product'

const productList = ref([])
const loading = ref(true)
const showSearch = ref(true)
const total = ref(0)
const multiple = ref(true)
const selectedIds = ref([])

const queryParams = reactive({
  pageNum: 1,
  pageSize: 20,
  skuId: undefined,
  name: undefined,
  keyword: undefined,
  status: undefined
})

const open = ref(false)
const dialogTitle = ref('新增商品')
const form = reactive({})
const formRef = ref(null)

const rules = {
  skuId: [{ required: true, message: '请输入 SKU', trigger: 'blur' }],
  name: [{ required: true, message: '请输入商品名', trigger: 'blur' }]
}

function syncLabel(s) {
  return { 0: '未同步', 1: '同步中', 2: '已同步', 3: '失败' }[s] || '-'
}
function syncTagType(s) {
  return { 0: 'info', 1: 'warning', 2: 'success', 3: 'danger' }[s] || 'info'
}

async function getList() {
  loading.value = true
  try {
    const res = await listProducts(queryParams)
    productList.value = res.data?.rows || []
    total.value = res.data?.total || 0
  } catch (e) {
    console.error('加载商品失败', e)
  } finally {
    loading.value = false
  }
}

function handleQuery() { queryParams.pageNum = 1; getList() }
function resetQuery() {
  Object.assign(queryParams, { skuId: undefined, name: undefined, keyword: undefined, status: undefined })
  handleQuery()
}

function handleSelectionChange(sel) {
  selectedIds.value = sel.map(p => p.id)
  multiple.value = sel.length === 0
}

function resetForm() {
  Object.assign(form, {
    id: undefined,
    skuId: '',
    name: '',
    brand: '',
    category: '',
    subCategory: '',
    price: 0,
    originalPrice: 0,
    imageUrl: '',
    description: '',
    tags: '',
    targetAudience: '',
    isFeatured: 0
  })
}

function handleAdd() {
  resetForm()
  dialogTitle.value = '新增商品'
  open.value = true
}

async function handleEdit(row) {
  resetForm()
  dialogTitle.value = '编辑商品'
  Object.assign(form, row)
  open.value = true
}

async function submitForm() {
  try {
    await formRef.value.validate()
  } catch { return }
  try {
    if (form.id) {
      await updateProduct({ ...form })
      ElMessage.success('编辑成功')
    } else {
      await addProduct({ ...form })
      ElMessage.success('新增成功')
    }
    open.value = false
    getList()
  } catch (e) {
    ElMessage.error('保存失败: ' + (e.message || e))
  }
}

async function handleDeleteOne(row) {
  try {
    await ElMessageBox.confirm(`确认删除「${row.name}」?`, '提示', { type: 'warning' })
  } catch { return }
  await doDelete([row.id])
}

async function handleDelete() {
  if (selectedIds.value.length === 0) return
  try {
    await ElMessageBox.confirm(`确认删除选中的 ${selectedIds.value.length} 个商品?`, '提示', { type: 'warning' })
  } catch { return }
  await doDelete(selectedIds.value)
}

async function doDelete(ids) {
  try {
    await delProducts(ids)
    ElMessage.success('删除成功')
    getList()
  } catch (e) {
    ElMessage.error('删除失败: ' + (e.message || e))
  }
}

async function handleStatusChange(row) {
  try {
    await toggleStatus(row.id, row.status)
    ElMessage.success('状态已更新')
  } catch (e) {
    ElMessage.error('状态更新失败')
    row.status = row.status ? 0 : 1  // 回滚
  }
}

async function handleSync() {
  if (selectedIds.value.length === 0) return
  try {
    await ElMessageBox.confirm(`确认提交 ${selectedIds.value.length} 个商品到向量同步队列?`, '提示', { type: 'warning' })
  } catch { return }
  try {
    const res = await syncVector(selectedIds.value)
    ElMessage.success(res.data?.message || '已提交同步')
    getList()
  } catch (e) {
    ElMessage.error('提交失败: ' + (e.message || e))
  }
}

onMounted(getList)
</script>
