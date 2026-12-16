# -*- coding: utf-8 -*-
"""一键运行入口：执行用例并生成 Allure 报告"""
import os
import pytest

if __name__ == "__main__":
    pytest.main([
        "-v",
        "./testcases/",
        "--alluredir", "./reports/allure-result",
        "--clean-alluredir",
    ])
    # 生成可视化报告（本地查看）
    os.system("allure generate ./reports/allure-result --output ./reports/allure-report --clean")
