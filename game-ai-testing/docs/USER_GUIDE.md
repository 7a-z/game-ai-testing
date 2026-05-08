# OpenClaw Game AI Testing User Guide

## 简介

OpenClaw Game AI Testing 是一个AI驱动的游戏自动化测试工具，能够自动遍历游戏关卡、检测异常行为并生成详细测试报告。支持Unity、Unreal Engine及通用游戏平台。

## 系统要求

- Python 3.8+
- Windows 10/11 或 Linux/macOS
- 至少 8GB 内存
- 支持 OpenGL 3.2+ 的显卡（可选）

## 安装

### 1. 克隆仓库

```bash
git clone https://github.com/7a-z/game-ai-testing.git
cd game-ai-testing
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 验证安装

```bash
python -c "from core.ai_analyzer import AITester; print('Installation OK')"
```

## 快速开始

### 运行 Unity 游戏测试

```bash
python examples/unity_game_test.py
```

### 运行手游测试

```bash
python examples/mobile_game_test.py
```

## 使用指南

### 1. 选择适配器

根据你的游戏引擎选择合适的适配器：

| 游戏引擎 | 适配器 | 导入方式 |
|----------|--------|----------|
| Unity | `UnityAdapter` | `from adapters.unity_adapter import UnityAdapter` |
| Unreal Engine | `UnrealAdapter` | `from adapters.unreal_adapter import UnrealAdapter` |
| 其他/手游 | `GenericAdapter` | `from adapters.generic_adapter import GenericAdapter` |

### 2. 配置测试参数

```python
from core.ai_analyzer import AITester
from adapters.unity_adapter import UnityAdapter

adapter = UnityAdapter()
adapter.connect("/path/to/your/game")

tester = AITester(
    level_path="levels/level_01.claw",  # 关卡文件
    max_steps=10000,                     # 最大测试步数
    adapter=adapter,                     # 适配器实例
    headless=False,                      # 是否无头模式
    save_states=True,                    # 是否保存状态快照
    state_interval=1000,                 # 状态保存间隔
)
```

### 3. 执行测试

```python
results = tester.run_test()
```

### 4. 查看报告

```python
from core.report_generator import ReportGenerator

report = ReportGenerator(results)
report.generate_html("my_report.html")   # HTML交互式报告
report.generate_json("my_report.json")   # JSON数据导出
report.generate_pdf("my_report.pdf")     # PDF报告（需安装pdfkit）
```

## 异常检测

工具会自动检测以下类型的异常：

| 异常类型 | 说明 | 触发条件 |
|----------|------|----------|
| `collision_anomaly` | 碰撞异常 | 碰撞发生但无响应 |
| `memory_leak` | 内存泄漏 | 内存占用超过 512MB |
| `performance_issue` | 性能问题 | 帧率低于 10 FPS |
| `error` | 运行时错误 | 游戏返回错误信息 |
| `game_frozen` | 游戏卡死 | 游戏无响应 |

## 自定义适配器

你可以通过继承基础接口创建自定义适配器：

```python
class MyCustomAdapter:
    def __init__(self):
        self.connected = False

    def connect(self, game_path=None):
        # 实现连接逻辑
        self.connected = True
        return True

    def disconnect(self):
        self.connected = False

    def get_screen(self):
        # 返回 numpy 数组格式的游戏画面
        import numpy as np
        return np.zeros((720, 1280, 3), dtype=np.uint8)

    def take_screenshot(self, filename=None):
        # 实现截图逻辑
        return None
```

## 常见问题

### Q: 测试时提示 "Game engine not initialized"
A: 确保已正确调用 `adapter.connect()` 并传入有效的游戏路径，或设置 `adapter.connected = True` 使用模拟模式。

### Q: 如何在CI/CD中使用？
A: 使用 `headless=True` 参数启用无头模式，配合JSON报告输出集成到CI/CD流程中。

### Q: PDF报告生成失败？
A: 需要安装 `pdfkit` 和 `wkhtmltopdf`：
```bash
pip install pdfkit
# macOS: brew install wkhtmltopdf
# Ubuntu: sudo apt install wkhtmltopdf
# Windows: 从 https://wkhtmltopdf.org/downloads.html 下载安装
```

## 许可证

MIT License - 详见 [LICENSE](../LICENSE) 文件
