# -*- coding: utf-8 -*-
"""环境配置：被测服务地址、超时时间、数据库连接"""

# newbee-mall 本地 MVC 版（application.properties: server.port=28089，无 context-path）
BASE_URL = "http://127.0.0.1:28089"
TIMEOUT = 10

# 数据库配置（对应 application.properties）
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "123456",
    "database": "newbee_mall_db",
    "charset": "utf8mb4",
}
