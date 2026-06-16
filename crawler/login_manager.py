# -*- coding: utf-8 -*-
"""
拉勾网登录态管理
基于浏览器手动登录 → 导出 cookies → pickle 持久化 → requests.Session 加载
"""
import pickle
import requests
import logging
from config import COOKIES_FILE

logger = logging.getLogger(__name__)


class LoginManager:
    """
    管理拉勾网登录态 cookies。

    工作流程:
    1. 人工在浏览器中登录 lagou.com
    2. 通过 manual_input_cookies() 交互式导入 cookies
    3. 爬虫启动时 load_cookies_to_session() 加载到 requests.Session
    """

    def __init__(self):
        self.cookies_file = COOKIES_FILE

    def load_cookies_to_session(self, session: requests.Session) -> bool:
        """
        从 pickle 文件加载 cookies 到 session。
        返回 True 表示 cookies 有效, False 表示需要重新登录。
        """
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)

            for cookie in cookies:
                session.cookies.set(
                    cookie.get('name', ''),
                    cookie.get('value', ''),
                    domain=cookie.get('domain', ''),
                    path=cookie.get('path', '/'),
                )

            logger.info("Cookies 加载成功，共 %d 条", len(cookies))
            return self.verify_cookies(session)

        except FileNotFoundError:
            logger.warning("Cookies 文件不存在: %s，需要先登录", self.cookies_file)
            return False
        except Exception as e:
            logger.error("Cookies 加载失败: %s", e)
            return False

    def save_cookies_from_dict(self, cookies_list: list):
        """将 cookies 字典列表保存到 pickle 文件"""
        with open(self.cookies_file, 'wb') as f:
            pickle.dump(cookies_list, f)
        logger.info("Cookies 已保存到 %s，共 %d 条", self.cookies_file, len(cookies_list))

    def verify_cookies(self, session: requests.Session) -> bool:
        """
        验证 cookies 是否仍然有效。
        策略: 访问拉勾搜索页，检查是否被重定向到登录页。
        """
        try:
            test_url = "https://www.lagou.com/jobs/list_Java?city=全国"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9",
            }
            resp = session.get(test_url, headers=headers, timeout=15, allow_redirects=True)

            # 检查最终 URL 是否包含 login
            if 'login' in resp.url.lower() or 'passport' in resp.url.lower():
                logger.warning("Cookies 已过期 (被重定向到登录页)")
                return False

            logger.info("Cookies 验证通过 (status=%d)", resp.status_code)
            return True
        except Exception as e:
            logger.error("Cookies 验证请求失败: %s", e)
            return False


def manual_input_cookies():
    """
    交互式输入 cookies，用于手动从浏览器开发者工具复制 cookies。
    使用方法: python -c "from crawler.login_manager import manual_input_cookies; manual_input_cookies()"
    """
    cookies = []
    print("=" * 60)
    print("请在浏览器登录 lagou.com 后，从开发者工具逐条输入 cookies")
    print("格式: name=value (每条一行，输入空行结束)")
    print("")
    print("推荐获取方式:")
    print("  F12 → Application → Cookies → www.lagou.com")
    print("  复制所有 Name 和 Value")
    print("=" * 60)

    while True:
        line = input("Cookie (name=value): ").strip()
        if not line:
            break
        if '=' not in line:
            print("  [!] 格式错误，需要 name=value")
            continue
        name, value = line.split('=', 1)
        cookies.append({
            'name': name.strip(),
            'value': value.strip(),
            'domain': '.lagou.com',
            'path': '/',
        })
        print(f"  [+] 已记录: {name.strip()}")

    if not cookies:
        print("[!] 未输入任何 cookie，退出")
        return

    mgr = LoginManager()
    mgr.save_cookies_from_dict(cookies)
    print(f"\n[+] 已保存 {len(cookies)} 条 cookies 到 {COOKIES_FILE}")


if __name__ == "__main__":
    manual_input_cookies()
