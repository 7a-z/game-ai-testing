"""
手游测试示例
演示如何使用OpenClaw AI测试工具测试手游（通过模拟器或ADB连接）
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ai_analyzer import AITester
from core.report_generator import ReportGenerator
from adapters.generic_adapter import GenericAdapter


def run_mobile_test():
    """运行手游AI自动化测试"""
    print("=" * 60)
    print("OpenClaw AI - Mobile Game Test")
    print("=" * 60)

    # 初始化通用适配器（手游通常通过ADB或模拟器连接）
    adapter = GenericAdapter()

    # 连接游戏（不提供路径则使用模拟模式）
    game_path = None  # 替换为实际模拟器或手游路径
    if game_path:
        if not adapter.connect(game_path):
            print("[ERROR] Failed to connect to mobile game")
            return
    else:
        print("[INFO] No game path provided, running in simulated mode")
        adapter.connected = True

    # 初始化AI测试器
    tester = AITester(
        level_path="levels/mobile_level_01.claw",
        max_steps=3000,
        adapter=adapter,
        headless=True,  # 手游测试通常使用无头模式
        save_states=True,
        state_interval=300,
    )

    # 执行测试
    print("[INFO] Starting mobile game AI test...")
    results = tester.run_test()

    # 生成报告
    print("[INFO] Generating test report...")
    report = ReportGenerator(results)
    html_path = report.generate_html("mobile_test_report.html")
    json_path = report.generate_json("mobile_test_report.json")

    # 打印摘要
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"  Total Steps:  {results.get('total_steps', 0)}")
    print(f"  Anomalies:    {len(results.get('anomalies', []))}")
    print(f"  HTML Report:  {html_path}")
    print(f"  JSON Report:  {json_path}")
    print("=" * 60)

    # 断开连接
    adapter.disconnect()
    print("[INFO] Mobile game test completed.")


if __name__ == "__main__":
    run_mobile_test()
