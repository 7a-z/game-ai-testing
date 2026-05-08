# OpenClaw AI自动化测试工具

一个基于AI的OpenClaw游戏自动化测试工具，能够自动遍历游戏关卡、检测异常行为并生成详细测试报告。

## 功能特性

### 🔍 智能测试功能
- **AI驱动测试**：使用深度强化学习(DQN)智能体自动探索游戏关卡
- **多维度异常检测**：检测碰撞异常、内存泄漏、性能问题等多种异常类型
- **实时性能监控**：监控FPS、内存占用、CPU使用率等关键指标
- **游戏状态管理**：支持保存和加载游戏状态，便于快速定位问题

### 📊 可视化报告
- **HTML交互式报告**：包含测试统计、性能图表、异常详情
- **JSON数据导出**：便于与CI/CD系统集成
- **PDF报告生成**：支持生成专业的PDF测试报告
- **截图取证**：自动为异常情况截取屏幕截图

### 🔧 扩展性
- **适配器架构**：支持 Unity、Unreal 及通用游戏适配器
- **无头模式**：支持在无GUI环境下运行测试
- **可配置参数**：灵活调整测试步数、异常检测阈值等参数
- **模块化设计**：易于添加新的测试功能和异常检测规则

## 系统要求

- Python 3.8+
- Windows 10/11 或 Linux/macOS
- 至少8GB内存
- 支持OpenGL 3.2+的显卡（可选）

## 安装步骤

### 1. 克隆仓库
```bash
git clone https://github.com/7a-z/game-ai-testing.git
cd game-ai-testing
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
# 运行 Unity 游戏测试示例
python examples/unity_game_test.py

# 运行手游测试示例
python examples/mobile_game_test.py
```

## 项目结构

```
game-ai-testing/
├── core/
│   ├── __init__.py
│   ├── test_engine.py      # 测试引擎核心
│   ├── ai_analyzer.py       # AI分析模块
│   └── report_generator.py  # 报告生成
├── adapters/
│   ├── __init__.py
│   ├── unity_adapter.py     # Unity游戏适配
│   ├── unreal_adapter.py    # Unreal游戏适配
│   └── generic_adapter.py   # 通用游戏适配
├── examples/
│   ├── __init__.py
│   ├── unity_game_test.py    # Unity游戏测试示例
│   └── mobile_game_test.py  # 手游测试示例
├── docs/
│   ├── API.md
│   └── USER_GUIDE.md
├── requirements.txt
├── setup.py
└── LICENSE
```

## 许可证

MIT License - 详见LICENSE文件

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue: [https://github.com/7a-z/game-ai-testing](https://github.com/7a-z/game-ai-testing)
- 访问项目主页：[https://github.com/7a-z](https://github.com/7a-z)

---

**注意**：本项目仅用于测试目的，请确保你拥有所测试游戏的合法授权。
