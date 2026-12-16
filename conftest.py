# -*- coding: utf-8 -*-
"""pytest 全局 fixture：登录态、token 共享、UI driver、失败截图与页面源码留存"""
import os
import time
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from common.http_client import HttpClient
from api.user_api import UserApi

SOURCE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", "failure_sources")
os.makedirs(SOURCE_DIR, exist_ok=True)


@pytest.fixture(scope="session")
def http_client():
    """会话级 HTTP 客户端，全程保持同一个 Session"""
    return HttpClient()


@pytest.fixture(scope="session")
def login_token(http_client):
    """session 级 fixture：登录一次，全用例复用 token"""
    user_api = UserApi(http_client)
    resp = user_api.login(username="test123", password="123456")
    token = resp.json().get("data", {}).get("token")
    if token:
        http_client.session.headers.update({"token": token})
        allure.attach(str(token), name="登录token")
    return token


# ---------- UI 自动化 ----------
@pytest.fixture(scope="function")
def driver(request):
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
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
