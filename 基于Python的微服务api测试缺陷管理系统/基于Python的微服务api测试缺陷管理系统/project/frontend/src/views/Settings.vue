<template>
  <div class="settings-page">
    <div class="card">
      <div class="card-title">系统设置</div>
      <el-tabs v-model="activeTab">
        <el-tab-pane label="用户管理" name="users">
          <el-button type="primary" size="small" style="margin-bottom: 16px" @click="openAddUser">
            + 新增用户
          </el-button>
          <el-table :data="users" style="width: 100%">
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="role" label="角色" width="100">
              <template #default="{ row }">
                <el-tag size="small">{{ roleMap[row.role] || row.role }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="is_active" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
                  {{ row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="180" />
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="角色权限" name="roles">
          <p style="color: #909399">角色权限配置（管理员、测试人员、开发人员）</p>
          <el-table :data="roleData" style="width: 100%; margin-top: 16px;">
            <el-table-column prop="name" label="角色名称" width="120" />
            <el-table-column prop="description" label="描述" />
            <el-table-column prop="permissions" label="权限" min-width="200" />
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="系统参数" name="params">
          <el-form label-width="120px" style="max-width: 500px; margin-top: 16px;">
            <el-form-item label="系统名称">
              <el-input v-model="sysParams.name" placeholder="API测试缺陷管理系统" />
            </el-form-item>
            <el-form-item label="分页默认条数">
              <el-select v-model="sysParams.pageSize" style="width: 100%">
                <el-option :label="10" :value="10" />
                <el-option :label="20" :value="20" />
                <el-option :label="50" :value="50" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="ElMessage.success('参数保存成功')">保存</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </div>

    <el-dialog v-model="showAddUser" title="新增用户" width="400px">
      <el-form :model="userForm" label-width="70px">
        <el-form-item label="用户名"><el-input v-model="userForm.username" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="userForm.email" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="userForm.password" type="password" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="userForm.role" style="width: 100%">
            <el-option label="管理员" value="admin" />
            <el-option label="测试人员" value="tester" />
            <el-option label="开发人员" value="developer" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddUser = false">取消</el-button>
        <el-button type="primary" @click="handleAddUser">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { authApi } from '@/api'
import { ElMessage } from 'element-plus'

const activeTab = ref('users')
const users = ref([])
const showAddUser = ref(false)
const roleMap = { admin: '管理员', tester: '测试人员', developer: '开发人员' }
const userForm = reactive({ username: '', email: '', password: '', role: 'tester' })

const roleData = ref([
  { name: '管理员', description: '系统管理员，拥有所有权限', permissions: '用户管理、项目管理、模块管理、用例管理、执行管理、缺陷管理、统计报表' },
  { name: '测试人员', description: '负责测试用例编写和执行', permissions: '项目查看、模块查看、用例管理、执行管理、缺陷提交' },
  { name: '开发人员', description: '负责缺陷修复', permissions: '项目查看、缺陷处理、缺陷状态流转' }
])

const sysParams = reactive({ name: 'API测试缺陷管理系统', pageSize: 10 })

function openAddUser() {
  userForm.username = ''
  userForm.email = ''
  userForm.password = ''
  userForm.role = 'tester'
  showAddUser.value = true
}

async function fetchUsers() {
  try {
    const res = await authApi.getUsers()
    users.value = Array.isArray(res) ? res : (res.items || [])
  } catch (e) {}
}

async function handleAddUser() {
  if (!userForm.username || !userForm.password) {
    ElMessage.warning('请填写用户名和密码')
    return
  }
  try {
    await authApi.createUser(userForm)
    ElMessage.success('用户创建成功')
    showAddUser.value = false
    fetchUsers()
  } catch (e) {}
}

onMounted(fetchUsers)
</script>
