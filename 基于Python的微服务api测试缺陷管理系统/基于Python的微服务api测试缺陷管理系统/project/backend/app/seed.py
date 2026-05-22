"""Seed database with realistic test data"""
from datetime import datetime, timedelta
import random

from app.database import SessionLocal
from app.models.user import User
from app.models.project import Project
from app.models.module import Module
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.defect import Defect, DefectComment
from app.utils.auth import get_password_hash


def seed_database():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            return  # Already seeded

        # === Users ===
        users = [
            User(username="admin", email="admin@example.com",
                 hashed_password=get_password_hash("admin123"), role="admin"),
            User(username="tester01", email="tester01@example.com",
                 hashed_password=get_password_hash("123456"), role="tester"),
            User(username="developer01", email="dev01@example.com",
                 hashed_password=get_password_hash("123456"), role="developer"),
            User(username="张三", email="zhangsan@example.com",
                 hashed_password=get_password_hash("123456"), role="developer"),
            User(username="李四", email="lisi@example.com",
                 hashed_password=get_password_hash("123456"), role="developer"),
            User(username="王五", email="wangwu@example.com",
                 hashed_password=get_password_hash("123456"), role="tester"),
            User(username="赵六", email="zhaoliu@example.com",
                 hashed_password=get_password_hash("123456"), role="tester"),
            User(username="孙七", email="sunqi@example.com",
                 hashed_password=get_password_hash("123456"), role="developer"),
        ]
        db.add_all(users)
        db.commit()

        # === Projects ===
        projects_data = [
            Project(name="用户中心项目", owner_id=1, status="进行中", description="用户认证与权限管理"),
            Project(name="订单服务项目", owner_id=2, status="进行中", description="订单管理服务"),
            Project(name="支付服务项目", owner_id=3, status="已完成", description="支付网关服务"),
            Project(name="商品管理项目", owner_id=1, status="进行中", description="商品信息管理"),
            Project(name="通知服务项目", owner_id=2, status="已暂停", description="消息通知服务"),
            Project(name="报表统计项目", owner_id=6, status="已完成", description="数据报表服务"),
            Project(name="权限管理项目", owner_id=1, status="进行中", description="RBAC权限管理"),
            Project(name="日志服务项目", owner_id=3, status="已暂停", description="日志采集与分析"),
            Project(name="文件服务项目", owner_id=4, status="进行中", description="文件上传下载"),
            Project(name="网关服务项目", owner_id=5, status="进行中", description="API网关"),
            Project(name="缓存服务项目", owner_id=3, status="进行中", description="Redis缓存管理"),
            Project(name="搜索服务项目", owner_id=4, status="进行中", description="全文搜索服务"),
        ]
        db.add_all(projects_data)
        db.commit()

        # === Modules ===
        modules_data = [
            Module(project_id=1, name="用户认证服务", api_prefix="/auth", manager_id=4),
            Module(project_id=2, name="订单管理服务", api_prefix="/order", manager_id=5),
            Module(project_id=3, name="支付服务", api_prefix="/payment", manager_id=4),
            Module(project_id=4, name="商品服务", api_prefix="/product", manager_id=5),
            Module(project_id=5, name="通知服务", api_prefix="/notify", manager_id=4),
            Module(project_id=6, name="报表服务", api_prefix="/report", manager_id=8),
            Module(project_id=7, name="权限服务", api_prefix="/permission", manager_id=3),
            Module(project_id=8, name="日志服务", api_prefix="/log", manager_id=5),
            Module(project_id=9, name="文件服务", api_prefix="/file", manager_id=4),
            Module(project_id=10, name="网关服务", api_prefix="/gateway", manager_id=3),
        ]
        db.add_all(modules_data)
        db.commit()

        # === Test Cases ===
        case_templates = [
            ("用户登录成功", 1, 1, "/api/v1/auth/login", "POST", "返回 200，登录成功，返回用户信息及 token"),
            ("用户登录-密码错误", 1, 1, "/api/v1/auth/login", "POST", "返回 401，提示密码错误"),
            ("获取用户信息成功", 1, 1, "/api/v1/users/info", "GET", "返回 200，返回用户详细信息"),
            ("创建项目成功", 2, 2, "/api/v1/projects", "POST", "项目创建成功并返回项目ID"),
            ("创建项目-名称重复", 2, 2, "/api/v1/projects", "POST", "返回 400，提示项目名称已存在"),
            ("更新项目信息成功", 2, 2, "/api/v1/projects/{id}", "PUT", "项目更新成功"),
            ("删除项目成功", 2, 2, "/api/v1/projects/{id}", "DELETE", "返回 204，项目删除成功"),
            ("获取项目列表", 2, 2, "/api/v1/projects", "GET", "返回项目列表数据"),
            ("添加用例成功", 1, 1, "/api/v1/testcases", "POST", "返回 201，用例添加成功"),
            ("获取用例详情", 1, 1, "/api/v1/testcases/{id}", "GET", "返回 200，返回用例详细信息"),
            ("支付回调处理", 3, 3, "/api/v1/orders/pay/callback", "POST", "返回 200，支付回调处理成功"),
            ("订单取消权限校验", 2, 2, "/api/v1/orders/cancel", "PUT", "无权限用户取消订单时返回权限不足提示"),
            ("商品列表查询", 4, 4, "/api/v1/products", "GET", "返回 200，返回商品列表"),
            ("商品详情接口", 4, 4, "/api/v1/products/{id}", "GET", "返回 200，返回商品详情"),
            ("发送短信通知", 5, 5, "/api/v1/notify/sms", "POST", "返回 200，短信发送成功"),
            ("用户注册接口", 1, 1, "/api/v1/auth/register", "POST", "返回 201，注册成功"),
            ("密码重置接口", 1, 1, "/api/v1/auth/reset-password", "POST", "返回 200，密码重置成功"),
            ("短信验证码接口", 5, 5, "/api/v1/notify/sms/code", "POST", "返回 200，验证码发送成功"),
            ("上传头像接口", 9, 9, "/api/v1/files/avatar", "POST", "返回 200，头像上传成功"),
            ("导出报表数据", 6, 6, "/api/v1/reports/export", "GET", "返回文件流，报表导出成功"),
        ]

        cases = []
        for i, (name, proj, mod, endpoint, method, expected) in enumerate(case_templates, 1):
            result = random.choice(["通过", "通过", "通过", "失败", "通过"])
            cases.append(TestCase(
                case_no=f"TC-20240521-{str(i).zfill(3)}",
                name=name, project_id=proj, module_id=mod,
                api_endpoint=endpoint, http_method=method,
                expected_result=expected, last_result=result, creator_id=2
            ))
        db.add_all(cases)
        db.commit()

        # === Executions ===
        exec_data = []
        now = datetime.now()
        base_time = now - timedelta(hours=2)  # Start from 2 hours ago
        exec_names = [
            "登录接口", "获取用户信息", "订单创建接口", "支付接口", "商品列表查询",
            "用户注册接口", "密码重置接口", "修改用户信息", "上传头像接口", "短信验证码接口",
            "商品详情接口", "订单取消接口", "支付回调接口", "导出报表", "权限校验接口",
            "日志查询接口", "文件下载接口", "通知发送接口", "用户列表接口", "模块查询接口",
            "项目创建接口", "项目删除接口", "用例执行接口", "缺陷创建接口", "统计查询接口",
        ]
        for i in range(85):
            idx = 85 - i
            result = random.choice(["通过", "通过", "失败", "通过", "通过", "失败", "通过"])
            resp_time = random.randint(100, 1500)
            exec_data.append(TestExecution(
                execution_no=f"EXE-20240521-{str(idx).zfill(5)}",
                case_id=random.randint(1, 20),
                case_name=random.choice(exec_names),
                executor_id=random.choice([2, 6, 7]),
                result=result,
                response_time=resp_time,
                actual_status_code=200 if result == "通过" else random.choice([400, 401, 403, 500]),
                executed_at=base_time - timedelta(minutes=i * 3)
            ))
        db.add_all(exec_data)
        db.commit()

        # === Defects (196 total to match the design) ===
        defect_titles = [
            "登录接口返回500错误", "订单创建成功但库存未扣减", "支付回调接口幂等性异常",
            "商品详情接口响应时间过长", "短信发送失败未记录日志", "用户注册时密码强度校验不准确",
            "导出报表数据格式不正确", "文件上传后无法预览", "角色权限分配不生效",
            "移动端页面在iOS下显示异常", "订单状态更新延迟", "支付金额精度丢失",
            "用户头像上传超时", "验证码过期时间不准确", "商品搜索结果排序错误",
            "通知消息重复发送", "日志查询分页异常", "权限缓存未及时更新",
            "文件下载链接过期", "网关限流配置失效", "订单退款接口异常",
            "用户信息修改后缓存未更新", "商品库存扣减并发问题", "支付渠道切换失败",
            "短信模板变量替换错误", "报表统计数据不一致", "文件格式校验绕过",
            "角色删除后权限残留", "日志级别动态调整失败", "网关路由匹配错误",
            "登录token刷新机制异常", "订单超时自动取消失败", "支付对账数据差异",
            "商品上下架状态同步延迟", "通知渠道降级策略失效", "用户批量导入格式错误",
            "报表导出内存溢出", "文件断点续传失败", "权限继承关系计算错误",
            "网关熔断恢复异常", "库存扣减后发下数据不一致", "物流轨迹查询返回空数据",
            "优惠券发放接口参数校验缺失", "网关限流规则未生效",
        ]

        severities = ["严重", "高", "中", "低"]
        priorities = ["高", "中", "低"]
        statuses_pool = (
            ["新建"] * 42 + ["处理中"] * 65 + ["待验证"] * 38 + ["已关闭"] * 51
        )
        random.shuffle(statuses_pool)

        defects = []
        for i in range(196):
            idx = i + 1
            day_offset = random.randint(0, 6)
            hour = random.randint(8, 18)
            minute = random.randint(0, 59)
            # Use dates relative to now so trend charts work
            now = datetime.now()
            base_date = now - timedelta(days=6)  # 7 days ago
            created = base_date + timedelta(days=day_offset, hours=hour, minutes=minute)

            status = statuses_pool[i] if i < len(statuses_pool) else random.choice(["新建", "处理中", "待验证", "已关闭"])
            severity = random.choices(severities, weights=[15, 30, 35, 20])[0]
            priority = random.choices(priorities, weights=[35, 40, 25])[0]
            module_id = random.randint(1, 10)
            project_id = min(module_id, 10)  # modules 1-10 map to projects 1-10
            assignee = random.choice([3, 4, 5, 8]) if status != "新建" else None
            title = defect_titles[i % len(defect_titles)]
            if i >= len(defect_titles):
                title = f"{title}-场景{i // len(defect_titles) + 1}"

            updated = created + timedelta(hours=random.randint(2, 48)) if status == "已关闭" else created

            defects.append(Defect(
                defect_no=f"BUG-{created.strftime('%Y%m%d')}-{str(idx).zfill(3)}",
                title=title,
                severity=severity,
                priority=priority,
                status=status,
                project_id=project_id if project_id <= 12 else 1,
                module_id=module_id,
                submitter_id=random.choice([2, 6, 7]),
                assignee_id=assignee,
                related_api=f"{random.choice(['GET','POST','PUT','DELETE'])} /api/v1/{random.choice(['auth','orders','products','notify','files'])}/{random.choice(['login','list','detail','create','update'])}",
                created_at=created,
                updated_at=updated
            ))
        db.add_all(defects)
        db.commit()

        # === Comments for first few defects ===
        now = datetime.now()
        comments = [
            DefectComment(defect_id=1, user_id=2, content="创建了该缺陷", comment_type="status_change",
                          created_at=now - timedelta(hours=5)),
            DefectComment(defect_id=1, user_id=4, content="初步分析，可能是由于用户认证服务在处理密码校验时出现空指针异常，正在定位问题。",
                          comment_type="comment", created_at=now - timedelta(hours=4, minutes=30)),
            DefectComment(defect_id=1, user_id=4, content="已定位到异常堆栈信息，见附件。",
                          comment_type="comment", created_at=now - timedelta(hours=3)),
            DefectComment(defect_id=1, user_id=2, content="补充错误响应内容和请求日志，供排查参考。",
                          comment_type="comment", created_at=now - timedelta(hours=2, minutes=45)),
            DefectComment(defect_id=2, user_id=2, content="创建了该缺陷", comment_type="status_change",
                          created_at=now - timedelta(hours=6)),
            DefectComment(defect_id=2, user_id=5, content="已确认是库存服务的事务隔离级别问题，正在修复。",
                          comment_type="comment", created_at=now - timedelta(hours=4)),
            DefectComment(defect_id=3, user_id=2, content="创建了该缺陷", comment_type="status_change",
                          created_at=now - timedelta(hours=7)),
            DefectComment(defect_id=3, user_id=4, content="已添加幂等性校验逻辑，待测试验证。",
                          comment_type="comment", created_at=now - timedelta(hours=3)),
        ]
        db.add_all(comments)
        db.commit()

        print("Database seeded successfully with 196 defects, 85 executions, 20 test cases!")
    finally:
        db.close()
