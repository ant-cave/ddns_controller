import socket


def get_current_ipv4() -> str | None:
    """
    获取本机内网IPv4地址，增强兼容性与稳定性
    :return: 内网IPv4地址 或 None
    """
    try:
        # 方法1：尝试通过UDP连接公网获取默认出口IP（适用于有默认路由的情况）
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(3)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        return ip
    except (OSError, socket.error):
        pass
    finally:
        s.close()

    try:
        # 方法2：从本机接口获取IPv4地址（适用于无公网连接时）
        hostname = socket.gethostname()
        info = socket.gethostbyname_ex(hostname)
        ip_list = info[2]

        for ip in ip_list:
            if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.16.'):
                return ip
        # 如果只剩回环地址
        if '127.0.0.1' in ip_list:
            return '127.0.0.1'
        return None
    except Exception:
        return None

def get_current_ipv6() -> str | None:
    """
    获取本机的公网IPv6地址。
    :return: 公网IPv6地址 或 None（若无法获取）
    """
    try:
        # 创建一个UDP IPv6 套接字
        s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
        # 连接到一个公网IPv6地址（例如 Google 的 DNS 服务器）
        s.connect(('2001:4860:4860::8888', 80))
        # 获取本地IPv6地址
        public_ipv6 = s.getsockname()[0]
        # 判断是否为公网地址（排除链路本地和唯一本地地址）
        if not public_ipv6.startswith(('fe80:', 'fc00:')):
            return public_ipv6
        return None
    except (OSError, socket.error):
        # 出现错误说明可能不支持IPv6或无公网IPv6
        return None
    finally:
        s.close()
    
def get_ipv6_by_name(name: str) -> str | None:
    """
    获取指定域名的IPv6地址。
    :param name: 域名
    :return: IPv6地址 或 None（若无法获取）
    """
    try:
        # 使用getaddrinfo获取域名的IPv6地址
        addr_info = socket.getaddrinfo(name, None, socket.AF_INET6)
        if addr_info:
            # 返回第一个IPv6地址
            return addr_info[0][4][0]
        return None
    except (socket.gaierror, socket.error):
        return None

def get_ipv4_by_name(name: str) -> str | None:
    """
    获取指定域名的IPv4地址。
    :param name: 域名
    :return: IPv4地址 或 None（若无法获取）
    """
    try:
        # 使用getaddrinfo获取域名的IPv4地址
        addr_info = socket.getaddrinfo(name, None, socket.AF_INET)
        if addr_info:
            # 返回第一个IPv4地址
            return addr_info[0][4][0]
        return None
    except (socket.gaierror, socket.error):
        return None