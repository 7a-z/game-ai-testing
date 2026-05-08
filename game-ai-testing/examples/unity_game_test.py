"""
Unity游戏测试示例
演示如何使用OpenClaw AI测试工具测试Unity游戏
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ai_analyzer import AITester
from core.report_generator import ReportGenerator
from adapters.unity_adapter import UnityAdapter


def run_unity_test():
    """运行Unity游戏AI自动化测试"""
    print("=" * 60)
    print("OpenClaw AI - Unity Game Test")
    print("=" * 60)

    # 初始化Unity适配器
    adapter = UnityAdapter()

    # 连接游戏（不提供路径则使用模拟模式）
    game_path = None  # 替换为实际Unity游戏路径，例如: r"C:\Games\MyGame.exe"
    if game_path:
        if not adapter.connect(game_path):
            print("[ERROR] Failed to connect to Unity game")
            return
    else:
        print("[INFO] No game path provided, running in simulated mode")
        adapter.connected = True

    # 初始化AI测试器
    tester = AITester(
        level_path="levels/level_01.claw",
        max_steps=5000,
        adapter=adapter,
        headless=False,
        save_states=True,
        state_interval=500,
    )

    # 执行测试
    print("[INFO] Starting Unity game AI test...")
    results = tester.run_test()

    # 生成报告
    print("[INFO] Generating test report...")
    report = ReportGenerator(results)
    html_path = report.generate_html("unity_test_report.html")
    json_path = report.generate_json("unity_test_report.json")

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
    print("[INFO] Unity game test completed.")


if __name__ == "__main__":
    run_unity_test()
