"""
OpenClaw游戏AI自动化测试工具
用于自动测试OpenClaw游戏的AI行为和性能
"""

import argparse
import logging
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.ai_analyzer import AITester
from core.report_generator import ReportGenerator
from adapters.generic_adapter import GenericAdapter

def setup_logging():
    """设置日志配置"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('openclaw_ai_test.log'),
            logging.StreamHandler()
        ]
    )

def main():
    """主函数"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    parser = argparse.ArgumentParser(description="OpenClaw AI Automation Test Tool")
    parser.add_argument("--level", required=True, help="Path to OpenClaw level file (.claw)")
    parser.add_argument("--output", default="report.html", help="Test report output path")
    parser.add_argument("--max-steps", type=int, default=10000, help="Max test steps per level")
    parser.add_argument("--game-path", help="Path to OpenClaw game executable")
    parser.add_argument("--adapter", default="generic", help="Adapter type to use (generic/openclaw)")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode without GUI")
    parser.add_argument("--save-states", action="store_true", help="Save game states during testing")
    parser.add_argument("--state-interval", type=int, default=1000, help="Interval for saving game states")
    
    args = parser.parse_args()
    
    logger.info("Starting OpenClaw AI Automation Test Tool")
    logger.info(f"Test parameters: {vars(args)}")
    
    try:
        # 初始化游戏适配器
        logger.info(f"Initializing {args.adapter} adapter")
        if args.adapter.lower() == "generic":
            adapter = GenericAdapter()
            
            # 连接到游戏
            if args.game_path:
                if not adapter.connect(args.game_path):
                    logger.error("Failed to connect to game")
                    return 1
            else:
                logger.warning("Game path not provided, running in simulated mode")
                adapter.connected = True  # 模拟连接状态
                
        elif args.adapter.lower() == "openclaw":
            # 导入OpenClaw专用适配器
            try:
                from adapters.openclaw_adapter import OpenClawAdapter
                adapter = OpenClawAdapter()
                
                if args.game_path:
                    if not adapter.connect(args.game_path):
                        logger.error("Failed to connect to OpenClaw game")
                        return 1
                else:
                    logger.warning("Game path not provided, running in simulated mode")
                    adapter.connected = True  # 模拟连接状态
                    
            except ImportError:
                logger.error("OpenClaw adapter not available, falling back to generic adapter")
                adapter = GenericAdapter()
                if args.game_path:
                    adapter.connect(args.game_path)
        else:
            logger.error(f"Unknown adapter type: {args.adapter}")
            return 1
        
        # 初始化AI测试器
        logger.info("Initializing AI tester")
        ai_tester = AITester(
            level_path=args.level,
            max_steps=args.max_steps,
            engine_path="https://github.com/OpenClaw/openclaw",
            adapter=adapter,
            headless=args.headless,
            save_states=args.save_states,
            state_interval=args.state_interval
        )
        
        # 执行测试
        logger.info("Starting AI test execution")
        test_results = ai_tester.run_test()
        
        # 生成报告
        logger.info("Generating test report")
        report = ReportGenerator(test_results)
        report.generate_html(args.output)
        report.generate_json(os.path.splitext(args.output)[0] + ".json")
        
        logger.info(f"Test completed successfully. Report saved to {args.output}")
        
        # 断开游戏连接
        adapter.disconnect()
        logger.info("Disconnected from game")
        
        return 0
        
    except Exception as e:
        logger.error(f"Test failed with error: {e}", exc_info=True)
        return 1

if __name__ == "__main__":
    sys.exit(main())