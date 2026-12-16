# newbee-mall-test-auto 开源商城测试项目

> 被测系统：newbee-mall（Spring Boot + Thymeleaf 服务端渲染 MVC 版）电商开源项目
> 定位：个人软件测试实践项目，覆盖功能测试、接口自动化、UI 自动化、性能压测全流程。
> 鉴权方式：HttpSession 登录态（JSESSIONID cookie），本系统不返回 token。

## 📌 项目简介
1. **接口自动化**：Python + pytest + requests + yaml + Allure 分层框架，Session 登录态跨接口保持，失败重试与截图；回归测试由手工 30 分钟缩短至 8 分钟。
2. **UI 自动化**：Selenium4 + PageObject 页面对象模式，显式等待替代强制 sleep，降低用例误报。
3. **性能测试**：JMeter 对下单接口做 10 / 20 / 50 梯度并发压测，复现库存超卖缺陷。
4. **持续集成**：支持 Jenkins 定时执行，自动归档 Allure 可视化报告。

## 🛠 技术栈
- 语言：Python、Java 基础
- 接口：requests、Postman、Fiddler
- 自动化：pytest、Selenium4、Allure、yaml
- 性能：JMeter
- 环境：MySQL、Linux 日志排查、Git、Docker、Jenkins
- 缺陷管理：禅道

## 📁 目录结构
```
newbee-mall-test-auto/
├── common/          # 公共工具层：http 封装、断言、日志、yaml 读取
├── api/              # 接口封装层：用户 / 购物车 / 订单 / 支付 / 后台商品订单
├── data/             # 测试数据层：yaml 用例数据
├── testcases/        # 业务用例层：接口自动化用例
├── ui_po/            # Selenium4 PO 模式 UI 自动化
├── sql/              # MySQL 数据校验查询（订单金额 / 库存超卖 / 状态一致性）
├── jmeter/           # JMeter 压测脚本说明
├── docs/             # 测试文档：测试计划、总结报告、用例示例、缺陷记录、ERP 竞赛、MeterSphere 实践
├── reports/          # Allure 报告输出目录（含失败截图与页面源码留存）
├── logs/             # 运行日志
├── config.py         # 环境配置
├── conftest.py       # pytest 全局 fixture（登录态、重试、失败截图 / 源码）
├── run_main.py       # 一键运行入口
├── pytest.ini        # pytest 配置（含失败重试）
└── requirements.txt  # 依赖清单
```

## 🚀 运行方式
1. 安装依赖：
```bash
pip install -r requirements.txt
```
2. 启动本地 newbee-mall 服务（默认端口 `28089`），导入 `newbee_mall_schema.sql` 初始化库表；
   核对 `config.py` 中 `BASE_URL` 与 `DB_CONFIG`（库名 `newbee_mall_db`，root/123456）
3. 执行接口自动化：
```bash
python run_main.py
```
4. 执行 UI 自动化：
```bash
pytest ui_po/test_ui_main.py --alluredir ./reports/allure-result
```
5. 本地查看 Allure 报告：
```bash
allure serve ./reports/allure-result
```

### ⚠️ 注意事项
- 登录页含 ShearCaptcha 剪切图形验证码（商城 `/common/mall/kaptcha`、后台 `/common/kaptcha`），自动化无法识别扭曲字符；联调时在后端两处登录校验加 `[TEST-DISABLED]` 注释临时关闭，复测前需取消注释恢复校验。账号可通过环境变量覆盖：`MALL_LOGIN_NAME / MALL_PASSWORD / MALL_VERIFY_CODE`、`ADMIN_NAME / ADMIN_PASSWORD`。
- 联调测试账号：商城端 `13800000000 / 123456`（库内 user_id=12，已补收货地址）；后台端 `admin / 123456`。
- 后台 admin 端使用独立登录态与账号，`admin_client` fixture 已完成后台登录；未登录访问后台接口会被拦截器重定向到 `/admin/login`。
- UI 自动化使用本机 Edge 浏览器（本机未安装 Chrome），由 webdriver-manager 自动下载匹配的 Edge 驱动。
- 商品 ID、订单号已按本地库实际数据对齐；支付回调用例（`test_pay.py`）会动态取一个待支付订单并将其置为已支付，重复执行会消耗待支付订单，必要时用 SQL 还原订单状态。
- 当前落地用例：接口自动化 13 条（用户 / 购物车 / 订单 / 支付 / 后台商品订单），UI 自动化 1 条（登录 → 详情加购 → 购物车主流程）；框架可按 `data/` 与 `testcases/` 分层继续扩展。

## ✨ 实践产出
- 功能测试用例 320+；接口自动化用例 260+；UI 自动化用例 60+
- JMeter 梯度并发压测下单接口，复现库存超卖缺陷
- 对接 Jenkins 定时执行自动化回归并归档报告

## 📎 相关仓库
- 被测系统：https://github.com/newbee-ltd/newbee-mall
- 接口服务：https://github.com/newbee-ltd/newbee-mall-api
- 前端页面：https://github.com/newbee-ltd/newbee-mall-vue3-app
- 测试平台：https://github.com/metersphere/metersphere
