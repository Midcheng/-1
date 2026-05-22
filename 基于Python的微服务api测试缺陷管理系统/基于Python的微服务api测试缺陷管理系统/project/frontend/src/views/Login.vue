<template>
  <div class="login-page">
    <!-- Left Panel - Dark with illustration -->
    <div class="login-left">
      <div class="left-content">
        <div class="brand">
          <el-icon :size="28" color="#409eff"><Folder /></el-icon>
          <h1>API测试缺陷管理系统</h1>
        </div>
        <p class="subtitle">基于Python的微服务</p>
        <div class="illustration">
          <div class="cube-container">
            <div class="cube">
              <span class="cube-text">API</span>
            </div>
            <div class="floating-icons">
              <div class="float-icon icon-1"><el-icon><DataLine /></el-icon></div>
              <div class="float-icon icon-2"><el-icon><Setting /></el-icon></div>
              <div class="float-icon icon-3"><el-icon><Clock /></el-icon></div>
              <div class="float-icon icon-4"><el-icon><Edit /></el-icon></div>
              <div class="float-icon icon-5"><el-icon><Code /></el-icon></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Right Panel - Login Form -->
    <div class="login-right">
      <div class="login-form-container">
        <h2>用户登录</h2>
        <p class="welcome-text">欢迎使用 API测试缺陷管理系统</p>

        <el-form ref="formRef" :model="form" :rules="rules" size="large">
          <div class="form-label">用户名</div>
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              :prefix-icon="User"
            />
          </el-form-item>

          <div class="form-label">密码</div>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              :prefix-icon="Lock"
              show-password
            />
          </el-form-item>

          <div class="form-label">角色</div>
          <el-form-item prop="role">
            <el-select v-model="form.role" placeholder="请选择角色" style="width: 100%">
              <el-option label="管理员" value="admin">
                <el-icon><User /></el-icon>
                <span style="margin-left: 8px">管理员</span>
              </el-option>
              <el-option label="测试人员" value="tester">
                <el-icon><User /></el-icon>
                <span style="margin-left: 8px">测试人员</span>
              </el-option>
              <el-option label="开发人员" value="developer">
                <el-icon><User /></el-icon>
                <span style="margin-left: 8px">开发人员</span>
              </el-option>
            </el-select>
          </el-form-item>

          <div class="form-options">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
            <a href="#" class="forgot-link">忘记密码？</a>
          </div>

          <el-form-item>
            <el-button type="primary" class="login-btn" @click="handleLogin" :loading="loading">
              登录
            </el-button>
          </el-form-item>
        </el-form>

        <div class="login-footer">
          <el-icon><CircleCheck /></el-icon>
          <span>支持管理员、测试人员、开发人员登录</span>
        </div>

        <div class="account-hints">
          <div class="hint-title">测试账号：</div>
          <div class="hint-item" @click="fillAccount('admin', 'admin123')">管理员: admin / admin123</div>
          <div class="hint-item" @click="fillAccount('tester01', '123456')">测试人员: tester01 / 123456</div>
          <div class="hint-item" @click="fillAccount('developer01', '123456')">开发人员: developer01 / 123456</div>
        </div>
      </div>
    </div>

    <!-- Bottom Copyright -->
    <div class="copyright">
      © 2024 基于Python的微服务API测试缺陷管理系统
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { ElMessage } from 'element-plus'
import {
  User, Lock, Folder, DataLine, Setting,
  Clock, Edit, CircleCheck
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const rememberMe = ref(false)

const form = reactive({
  username: '',
  password: '',
  role: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

function fillAccount(username, password) {
  form.username = username
  form.password = password
}

async function handleLogin() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await userStore.login({
      username: form.username,
      password: form.password,
      role: form.role
    })
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (err) {
    // Error handled by interceptor
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  display: flex;
  min-height: 100vh;
  position: relative;
}

.login-left {
  width: 45%;
  background: linear-gradient(135deg, #1a1f36 0%, #252b48 50%, #1a2332 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;

  .left-content {
    text-align: left;
    padding: 40px;
    z-index: 2;

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;

      h1 {
        color: #fff;
        font-size: 22px;
        font-weight: 600;
      }
    }

    .subtitle {
      color: rgba(255, 255, 255, 0.6);
      margin-top: 8px;
      font-size: 14px;
    }
  }

  .illustration {
    margin-top: 60px;
    display: flex;
    justify-content: center;

    .cube-container {
      position: relative;
      width: 200px;
      height: 200px;

      .cube {
        width: 120px;
        height: 120px;
        background: linear-gradient(135deg, #409eff 0%, #2d8cf0 100%);
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 40px auto;
        box-shadow: 0 20px 60px rgba(64, 158, 255, 0.3);
        transform: rotate(-5deg);

        .cube-text {
          color: #fff;
          font-size: 28px;
          font-weight: 700;
        }
      }

      .floating-icons {
        .float-icon {
          position: absolute;
          width: 36px;
          height: 36px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          color: rgba(255, 255, 255, 0.8);
          font-size: 18px;

          &.icon-1 { top: 0; right: 20px; background: rgba(64, 158, 255, 0.3); }
          &.icon-2 { top: 40px; left: 0; background: rgba(103, 194, 58, 0.3); }
          &.icon-3 { bottom: 40px; right: 0; background: rgba(230, 162, 60, 0.3); }
          &.icon-4 { bottom: 0; left: 20px; background: rgba(144, 147, 153, 0.3); }
          &.icon-5 { top: 80px; right: -10px; background: rgba(64, 158, 255, 0.3); }
        }
      }
    }
  }
}

.login-right {
  width: 55%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;

  .login-form-container {
    width: 380px;

    h2 {
      font-size: 28px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 8px;
    }

    .welcome-text {
      color: #909399;
      font-size: 14px;
      margin-bottom: 32px;
    }

    .form-label {
      font-size: 14px;
      color: #606266;
      margin-bottom: 8px;
      font-weight: 500;
    }

    .form-options {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;

      .forgot-link {
        color: #409eff;
        font-size: 13px;
        text-decoration: none;
      }
    }

    .login-btn {
      width: 100%;
      height: 44px;
      font-size: 16px;
      border-radius: 8px;
    }

    .login-footer {
      text-align: center;
      margin-top: 24px;
      color: #909399;
      font-size: 13px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
    }
  }
}

.account-hints {
  margin-top: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 12px;

  .hint-title {
    color: #909399;
    margin-bottom: 6px;
  }

  .hint-item {
    color: #606266;
    cursor: pointer;
    padding: 3px 0;

    &:hover {
      color: #409eff;
    }
  }
}

.copyright {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  color: #909399;
  font-size: 12px;
}
</style>
