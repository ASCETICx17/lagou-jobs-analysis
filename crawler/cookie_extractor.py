# -*- coding: utf-8 -*-
"""
从 Chrome 浏览器直接读取 lagou.com 的 cookies
无需手动复制粘贴，自动从 Chrome 本地数据库提取
"""
import pickle
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from crawler.config import COOKIES_FILE


def extract_cookies_from_chrome():
    """
    使用 browser_cookie3 从 Chrome 读取 lagou.com 的 cookies
    Chrome 不需要关闭（browser_cookie3 会复制数据库后读取）
    """
    try:
        import browser_cookie3
    except ImportError:
        print("[X] browser_cookie3 未安装")
        print("    运行: python -m pip install browser-cookie3")
        return False

    cookie_jar = None
    errors = []

    # 尝试多种浏览器
    browsers = [
        ("Chrome", lambda: browser_cookie3.chrome(domain_name='lagou.com')),
        ("Edge", lambda: browser_cookie3.edge(domain_name='lagou.com')),
        ("Chromium", lambda: browser_cookie3.chromium(domain_name='lagou.com')),
        ("Brave", lambda: browser_cookie3.brave(domain_name='lagou.com')),
        ("Chrome (all)", lambda: browser_cookie3.chrome()),
    ]

    for name, func in browsers:
        try:
            jar = func()
            count = len(jar) if hasattr(jar, '__len__') else sum(1 for _ in jar)
            if count > 0:
                print(f"[+] {name}: 找到 {count} 条 cookies")
                cookie_jar = jar
                break
            else:
                print(f"[-] {name}: 0 条 cookies")
        except Exception as e:
            errors.append(f"{name}: {type(e).__name__} - {str(e)[:80]}")
            continue

    if cookie_jar is None:
        print("\n[X] 未能从任何浏览器读取 lagou.com cookies")
        print("可能原因:")
        print("  1. 你尚未在浏览器中登录 lagou.com")
        print("  2. Chrome 浏览器正在运行且锁定了数据库")
        print("")
        for err in errors:
            print(f"  {err}")
        return False

    # 转换为 pickle 格式
    cookies_list = []
    for cookie in cookie_jar:
        d = {
            'name': cookie.name,
            'value': cookie.value,
            'domain': cookie.domain if cookie.domain else '.lagou.com',
            'path': cookie.path if cookie.path else '/',
        }
        # 过滤，确保只看 lagou.com
        if 'lagou.com' in str(cookie.domain).lower() or cookie.name in [
            'user_trace_token', 'X_HTTP_TOKEN', 'lg_stoken',
            '__lg_stoken__', 'LGRID', 'LGSID', 'JSESSIONID',
            'index_location_city', 'RECOMMEND_TIP',
        ]:
            cookies_list.append(d)
        elif 'lagou' in str(cookie.domain).lower():
            cookies_list.append(d)

    print(f"\n[+] 提取到 {len(cookies_list)} 条 lagou.com cookies:")

    # 显示关键 cookie
    key_cookies = ['user_trace_token', 'X_HTTP_TOKEN', '__lg_stoken__', 'LGRID', 'JSESSIONID']
    for kc in key_cookies:
        found = [c for c in cookies_list if c['name'] == kc]
        if found:
            print(f"    {kc}: {found[0]['value'][:40]}...")

    # 保存
    with open(COOKIES_FILE, 'wb') as f:
        pickle.dump(cookies_list, f)
    print(f"\n[SAVED] {len(cookies_list)} 条 cookies -> {COOKIES_FILE}")
    return True


def manual_fallback():
    """备用：手动输入 cookies"""
    print("\n" + "=" * 60)
    print("自动提取失败。请手动输入 cookies:")
    print("=" * 60)
    print("1. 在 Chrome 打开 https://www.lagou.com 并登录")
    print("2. 按 F12 → Application → Cookies → www.lagou.com")
    print("3. 逐条复制 Name 和 Value，格式: name=value")
    print("4. 输入空行结束")
    print("=" * 60)

    cookies = []
    while True:
        line = input("Cookie: ").strip()
        if not line:
            break
        if '=' not in line:
            print("  [!] 格式应为 name=value")
            continue
        name, value = line.split('=', 1)
        cookies.append({
            'name': name.strip(),
            'value': value.strip(),
            'domain': '.lagou.com',
            'path': '/',
        })

    if cookies:
        with open(COOKIES_FILE, 'wb') as f:
            pickle.dump(cookies, f)
        print(f"[SAVED] {len(cookies)} 条 cookies -> {COOKIES_FILE}")
        return True
    else:
        print("[X] 未输入任何 cookie")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("拉勾网 Cookies 提取工具")
    print("=" * 60)
    print()

    success = extract_cookies_from_chrome()

    if not success:
        manual_fallback()
