# OpenClaw Game AI Testing API Reference

## Core Modules

### `core.ai_analyzer` — AI测试分析模块

#### `AITester`

AI驱动的游戏自动化测试器，使用DQN智能体自动探索游戏关卡并检测异常。

```python
from core.ai_analyzer import AITester

tester = AITester(
    level_path="levels/level_01.claw",
    max_steps=10000,
    adapter=adapter,
    headless=False,
    save_states=True,
    state_interval=1000,
)
results = tester.run_test()
```

**参数：**

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `level_path` | `str` | 必填 | 关卡文件路径 |
| `max_steps` | `int` | `10000` | 最大测试步数 |
| `engine_path` | `str` | OpenClaw仓库地址 | 游戏引擎路径 |
| `adapter` | `Adapter` | `None` | 游戏适配器实例 |
| `headless` | `bool` | `False` | 是否无头模式运行 |
| `save_states` | `bool` | `False` | 是否保存游戏状态 |
| `state_interval` | `int` | `1000` | 保存状态的步数间隔 |

**返回值（`run_test()`）：**

```python
{
    "level": str,            # 关卡名称
    "total_steps": int,      # 总测试步数
    "anomalies": list,       # 异常列表
    "performance": dict,     # 性能指标
    "test_log": list,        # 测试日志
    "game_states": list,     # 游戏状态快照
    "timestamp": str         # 时间戳
}
```

#### `DQNAgent`

深度Q网络智能体，继承自 `torch.nn.Module`，用于自动决策游戏操作。

```python
agent = DQNAgent(input_dim=84*84, output_dim=4)
action = agent.choose_action(state)
loss = agent.train(states, actions, rewards, next_states, dones)
```

---

### `core.report_generator` — 报告生成模块

#### `ReportGenerator`

生成HTML、JSON、PDF格式的测试报告。

```python
from core.report_generator import ReportGenerator

report = ReportGenerator(test_results)
report.generate_html("report.html")
report.generate_json("report.json")
report.generate_pdf("report.pdf")
```

**方法：**

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `generate_html(output_path)` | `str` | `str` (文件路径) | 生成HTML交互式报告 |
| `generate_json(output_path)` | `str` | `str` (文件路径) | 生成JSON数据文件 |
| `generate_pdf(output_path)` | `str` | `str` (文件路径) | 生成PDF报告（需安装pdfkit） |

---

## Adapters

所有适配器实现统一接口，支持以下方法：

| 方法 | 说明 |
|------|------|
| `connect(game_path)` | 连接游戏 |
| `disconnect()` | 断开连接 |
| `is_connected()` | 检查连接状态 |
| `get_screen()` | 获取游戏画面 |
| `click(x, y, button)` | 模拟鼠标点击 |
| `input_text(text)` | 模拟文本输入 |
| `press_key(key)` | 模拟按键 |
| `take_screenshot(filename)` | 截取屏幕截图 |
| `save_game_state(name)` | 保存游戏状态 |
| `load_game_state(path)` | 加载游戏状态 |
| `get_game_state()` | 获取当前状态 |
| `execute_custom_action(command, **kwargs)` | 执行自定义操作 |

### `adapters.unity_adapter.UnityAdapter`

Unity游戏适配器，支持Unity引擎游戏的连接、控制和状态管理。

### `adapters.unreal_adapter.UnrealAdapter`

Unreal Engine游戏适配器，支持UE游戏的连接、控制和状态管理。

### `adapters.generic_adapter.GenericAdapter`

通用游戏适配器，适用于大多数游戏平台，支持鼠标键盘模拟和截图。

```python
from adapters.generic_adapter import GenericAdapter

adapter = GenericAdapter()
adapter.connect("/path/to/game")
adapter.click(100, 200)
adapter.press_key("space")
screenshot = adapter.take_screenshot()
adapter.disconnect()
```
