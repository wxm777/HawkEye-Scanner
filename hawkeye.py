import argparse
import sys
from network.scanner import run_pipeline
from concurrent.futures import ThreadPoolExecutor


def print_banner():
    banner = r"""
    __  __               __    ______                
   / / / /____ _ _      / /__ / ____/__  __ ___   
  / /_/ // __ `/| | /| / // // __/  / / / // _ \  
 / __  // /_/ / | |/ |/ // // /___ / /_/ //  __/   
/_/ /_/ \__,_/  |__/|__//_//_____/ \__, / \___/  
                                  /____/   
                        [ 现代微服务 API 鉴权并发审计引擎 V3.0 ]
    """
    print(banner)


if __name__ == '__main__':
    print_banner()

    # 初始化命令行参数解析器
    parser = argparse.ArgumentParser(
        description="HawkEye: 一款专注于 JWT 弱密钥与业务逻辑漏洞的高并发审计工具。",
        formatter_class=argparse.RawTextHelpFormatter
    )

    # 配置我们需要的参数开关
    parser.add_argument("-u", "--url", required=True, help="[必填] 目标的 API 登录接口地址")
    parser.add_argument("-user", "--username", required=True, help="[必填] 用于抓取 Token 的合法测试账号")
    parser.add_argument("-pwd", "--password", required=True, help="[必填] 测试账号的密码")
    parser.add_argument("-t", "--threads", type=int, default=50, help="[选填] 并发线程数 (默认: 50)")

    # 拦截没有输入参数的裸奔启动
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)

    # 捕获用户在终端输入的参数
    args = parser.parse_args()

    print(f"[*] 锁定目标: {args.url}")
    print(f"[*] 启动线程: {args.threads}")
    print("[*] 引擎点火，开始抓取与离线审计...\n")

    # 将终端捕获的参数，组装成网络层需要的格式
    api_targets = [
        {"url": args.url, "user": args.username, "pwd": args.password}
    ]

    # 将并发数 (max_workers) 也交由用户在终端控制
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        executor.map(run_pipeline, api_targets)

    print("\n[*] 审计任务结束，进程安全退出。")