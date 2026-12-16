# -*- coding: utf-8 -*-
"""pytest 全局 fixture：Session 登录态、UI driver、失败截图与页面源码留存"""
import os
import time
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.microsoft import EdgeChromiumDriverManager

from common.http_client import HttpClient
from api.user_api import UserApi
from api.admin_api import AdminAuthApi

SOURCE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", "failure_sources")
os.makedirs(SOURCE_DIR, exist_ok=True)

# 商城端测试账号（前端登录校验手机号格式，login_name 用 11 位手机号；可用环境变量覆盖）
TEST_LOGIN_NAME = os.getenv("MALL_LOGIN_NAME", "13800000000")
TEST_PASSWORD = os.getenv("MALL_PASSWORD", "123456")
# 图形验证码（ShearCaptcha 剪切图）：MVC 版登录需校验验证码，自动化环境建议在后端关闭校验，或通过环境变量填入
TEST_VERIFY_CODE = os.getenv("MALL_VERIFY_CODE", "")

# 后台 admin 账号（库内现成：admin / 123456）
ADMIN_NAME = os.getenv("ADMIN_NAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "123456")


@pytest.fixture(scope="session")
def http_client():
    """会话级 HTTP 客户端，全程保持同一个 Session（JSESSIONID cookie）"""
    return HttpClient()


@pytest.fixture(scope="session")
def login_session(http_client):
    """session 级 fixture：商城端登录一次，靠 Session cookie 保持登录态（本系统无 token）"""
    user_api = UserApi(http_client)
    # 先访问商城验证码接口，建立 JSESSIONID 会话
    http_client.send("GET", "/common/mall/kaptcha")
    resp = user_api.login(TEST_LOGIN_NAME, TEST_PASSWORD, TEST_VERIFY_CODE)
    allure.attach(resp.text[:200], name="商城登录返回")
    return http_client


@pytest.fixture(scope="session")
def admin_client():
    """session 级 fixture：后台 admin 登录态（独立 session 与账号体系）"""
    client = HttpClient()
    admin_api = AdminAuthApi(client)
    resp = admin_api.login(ADMIN_NAME, ADMIN_PASSWORD, "")
    allure.attach(resp.text[:200], name="后台登录返回")
    return client


# ---------- UI 自动化 ----------
@pytest.fixture(scope="function")
def driver(request):
    driver = webdriver.Edge(service=EdgeService(EdgeChromiumDriverManager().install()))
    driver.maximize_window()
    driver.implicitly_wait(10)
    yield driver
    # 用例失败：自动截图 + 留存页面源码
    if request.node.rep_call.failed:
        allure.attach(
            driver.get_screenshot_as_png(),
            name="失败截图",
            attachment_type=allure.attachment_type.PNG,
        )
        page_source = driver.page_source
        source_file = os.path.join(SOURCE_DIR, f"{request.node.name}_{int(time.time())}.html")
        with open(source_file, "w", encoding="utf-8") as f:
            f.write(page_source)
        allure.attach(page_source, name="失败页面源码", attachment_type=allure.attachment_type.HTML)
    driver.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
