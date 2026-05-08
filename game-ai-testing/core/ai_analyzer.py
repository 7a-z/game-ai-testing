"""
AI测试分析模块
负责执行AI驱动的游戏自动化测试
"""

import cv2
import numpy as np
import torch
from torch import nn
import os
import time
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

class AITester:
    """AI测试器类"""
    
    def __init__(
        self,
        level_path: str,
        max_steps: int = 10000,
        engine_path: str = "https://github.com/OpenClaw/openclaw",
        adapter = None,
        headless: bool = False,
        save_states: bool = False,
        state_interval: int = 1000
    ):
        """
        初始化AI测试器
        
        Args:
            level_path: 关卡文件路径
            max_steps: 最大测试步数
            engine_path: OpenClaw引擎路径
            adapter: 游戏适配器
            headless: 是否无头模式运行
            save_states: 是否保存游戏状态
            state_interval: 保存游戏状态的间隔
        """
        self.level_path = level_path
        self.max_steps = max_steps
        self.engine_path = engine_path
        self.adapter = adapter
        self.headless = headless
        self.save_states = save_states
        self.state_interval = state_interval
        
        # 测试状态
        self.test_log = []
        self.game_states = []
        self.total_steps = 0
        self.anomalies = []
        self.performance_data = []
        
        # 初始化AI代理
        self.dqn_agent = DQNAgent(input_dim=84*84, output_dim=4)  # 4个动作方向
        
        # 初始化游戏引擎
        self.engine = None
        self._init_engine()
        
        logger.info("AITester initialized successfully")
    
    def _init_engine(self):
        """初始化游戏引擎"""
        try:
            if self.adapter and hasattr(self.adapter, 'engine'):
                self.engine = self.adapter.engine
                logger.info("Using adapter's game engine")
            else:
                # 模拟游戏引擎
                self.engine = SimulatedEngine()
                logger.info("Using simulated game engine")
                
            # 加载关卡
            self.level = self.engine.load_level(self.level_path)
            logger.info(f"Level loaded: {self.level.name}")
            
        except Exception as e:
            logger.error(f"Failed to initialize engine: {e}")
            self.engine = None
    
    def run_test(self) -> Dict[str, Any]:
        """
        执行AI自动化测试
        
        Returns:
            测试结果字典
        """
        if not self.engine:
            logger.error("Game engine not initialized, cannot run test")
            return {
                'error': 'Game engine not initialized',
                'total_steps': 0,
                'anomalies': [],
                'performance': {}
            }
        
        try:
            logger.info("Starting AI test execution")
            self.engine.start()
            
            step = 0
            start_time = time.time()
            
            while step < self.max_steps and not self.engine.game_over:
                try:
                    # 记录性能数据
                    self._record_performance()
                    
                    # 获取游戏画面并预处理
                    screen = self.engine.get_screen()
                    state = self._preprocess_screen(screen)
                    
                    # AI决策动作
                    action = self.dqn_agent.choose_action(state)
                    reward, done, info = self.engine.step(action)
                    
                    # 记录测试日志
                    self._record_test_log(step, action, reward, done, info)
                    
                    # 检测异常
                    if self._detect_anomaly(info):
                        self._record_anomaly(step, action, info)
                    
                    # 保存游戏状态（如果启用）
                    if self.save_states and step % self.state_interval == 0:
                        self._save_game_state(step)
                    
                    step += 1
                    self.total_steps += 1
                    
                    # 日志更新
                    if step % 100 == 0:
                        logger.info(f"Step: {step}/{self.max_steps}, FPS: {self._get_fps(start_time, step):.2f}")
                        
                except Exception as e:
                    logger.error(f"Error at step {step}: {e}")
                    self._record_anomaly(step, action, {'error': str(e)})
                    break
            
            # 最后保存一次游戏状态
            if self.save_states:
                self._save_game_state(step)
            
            # 停止引擎
            self.engine.stop()
            
            # 计算性能指标
            performance = self._calculate_performance(start_time, step)
            
            logger.info(f"Test completed. Total steps: {step}, Anomalies: {len(self.anomalies)}")
            
            return {
                'level': self.level.name,
                'total_steps': step,
                'anomalies': self.anomalies,
                'performance': performance,
                'test_log': self.test_log,
                'game_states': self.game_states,
                'timestamp': time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
        except Exception as e:
            logger.error(f"Test execution failed: {e}", exc_info=True)
            if self.engine:
                self.engine.stop()
            
            return {
                'error': str(e),
                'total_steps': self.total_steps,
                'anomalies': self.anomalies,
                'performance': {},
                'test_log': self.test_log
            }
    
    def _preprocess_screen(self, screen: np.ndarray) -> np.ndarray:
        """
        预处理游戏画面为模型输入
        
        Args:
            screen: 原始游戏画面
            
        Returns:
            预处理后的画面
        """
        try:
            if screen is None:
                # 模拟游戏画面
                screen = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            
            # 转换为灰度图
            gray = cv2.cvtColor(screen, cv2.COLOR_RGB2GRAY)
            
            # 调整大小
            resized = cv2.resize(gray, (84, 84))
            
            # 归一化
            normalized = resized / 255.0
            
            return normalized
            
        except Exception as e:
            logger.error(f"Failed to preprocess screen: {e}")
            # 返回一个随机的预处理画面
            return np.random.rand(84, 84)
    
    def _record_test_log(self, step: int, action: int, reward: float, done: bool, info: Dict):
        """记录测试日志"""
        log_entry = {
            'step': step,
            'action': action,
            'reward': reward,
            'done': done,
            'collision': info.get('collision', False),
            'memory_usage': info.get('memory_usage', 0),
            'fps': info.get('fps', 0),
            'timestamp': time.time()
        }
        self.test_log.append(log_entry)
    
    def _detect_anomaly(self, info: Dict) -> bool:
        """
        检测游戏异常
        
        Args:
            info: 游戏状态信息
            
        Returns:
            检测到异常返回True，否则返回False
        """
        try:
            # 检测碰撞异常
            if info.get('collision_without_response'):
                return True
            
            # 检测内存泄漏
            if info.get('memory_usage', 0) > 512 * 1024 * 1024:  # 超过512MB
                return True
            
            # 检测帧率过低
            if info.get('fps', 0) < 10:  # 帧率低于10FPS
                return True
            
            # 检测错误信息
            if info.get('error'):
                return True
            
            # 检测游戏卡死
            if info.get('game_frozen', False):
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to detect anomaly: {e}")
            return False
    
    def _record_anomaly(self, step: int, action: int, info: Dict):
        """记录异常"""
        anomaly = {
            'step': step,
            'action': action,
            'type': self._classify_anomaly(info),
            'details': info,
            'timestamp': time.time()
        }
        
        self.anomalies.append(anomaly)
        
        # 截图保存
        if self.adapter and hasattr(self.adapter, 'take_screenshot'):
            screenshot_path = self.adapter.take_screenshot(f"anomaly_step_{step}.png")
            if screenshot_path:
                anomaly['screenshot'] = screenshot_path
        
        logger.warning(f"Anomaly detected at step {step}: {anomaly['type']}")
    
    def _classify_anomaly(self, info: Dict) -> str:
        """
        分类异常类型
        
        Args:
            info: 异常信息
            
        Returns:
            异常类型
        """
        if info.get('collision_without_response'):
            return 'collision_anomaly'
        elif info.get('memory_usage', 0) > 512 * 1024 * 1024:
            return 'memory_leak'
        elif info.get('fps', 0) < 10:
            return 'performance_issue'
        elif info.get('error'):
            return 'error'
        elif info.get('game_frozen', False):
            return 'game_frozen'
        else:
            return 'unknown'
    
    def _save_game_state(self, step: int):
        """保存游戏状态"""
        try:
            if self.engine and hasattr(self.engine, 'save_state'):
                state = self.engine.save_state()
                self.game_states.append({
                    'step': step,
                    'state': state,
                    'timestamp': time.time()
                })
                logger.info(f"Game state saved at step {step}")
                
        except Exception as e:
            logger.error(f"Failed to save game state: {e}")
    
    def _record_performance(self):
        """记录性能数据"""
        try:
            performance_entry = {
                'timestamp': time.time(),
                'step': self.total_steps,
                'fps': self.engine.get_avg_fps() if hasattr(self.engine, 'get_avg_fps') else 0,
                'memory_usage': self.engine.get_memory_usage() if hasattr(self.engine, 'get_memory_usage') else 0,
                'cpu_usage': self.engine.get_cpu_usage() if hasattr(self.engine, 'get_cpu_usage') else 0
            }
            self.performance_data.append(performance_entry)
            
        except Exception as e:
            logger.error(f"Failed to record performance: {e}")
    
    def _calculate_performance(self, start_time: float, total_steps: int) -> Dict[str, float]:
        """
        计算性能指标
        
        Args:
            start_time: 测试开始时间
            total_steps: 总步数
            
        Returns:
            性能指标字典
        """
        try:
            total_time = time.time() - start_time
            avg_fps = total_steps / total_time if total_time > 0 else 0
            
            if self.performance_data:
                avg_memory = np.mean([p['memory_usage'] for p in self.performance_data])
                avg_cpu = np.mean([p['cpu_usage'] for p in self.performance_data])
                max_memory = np.max([p['memory_usage'] for p in self.performance_data])
            else:
                avg_memory = 0
                avg_cpu = 0
                max_memory = 0
            
            return {
                'avg_fps': avg_fps,
                'avg_memory': avg_memory,
                'avg_cpu': avg_cpu,
                'max_memory': max_memory,
                'total_time': total_time,
                'steps_per_second': total_steps / total_time if total_time > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to calculate performance: {e}")
            return {}
    
    def _get_fps(self, start_time: float, current_step: int) -> float:
        """
        计算当前帧率
        
        Args:
            start_time: 测试开始时间
            current_step: 当前步数
            
        Returns:
            当前帧率
        """
        elapsed_time = time.time() - start_time
        return current_step / elapsed_time if elapsed_time > 0 else 0

class DQNAgent(nn.Module):
    """深度Q网络智能体"""
    
    def __init__(self, input_dim: int, output_dim: int):
        super().__init__()
        self.input_dim = input_dim
        self.output_dim = output_dim
        
        # 定义网络结构
        self.conv = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=8, stride=4),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2),
            nn.ReLU(),
            nn.Conv2d(64, 64, kernel_size=3, stride=1),
            nn.ReLU()
        )
        
        self.fc = nn.Sequential(
            nn.Linear(64*7*7, 512),
            nn.ReLU(),
            nn.Linear(512, output_dim)
        )
        
        # 初始化优化器
        self.optimizer = torch.optim.Adam(self.parameters(), lr=0.00025)
        self.loss_fn = nn.MSELoss()
        
        logger.info(f"DQNAgent initialized with input_dim={input_dim}, output_dim={output_dim}")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """前向传播"""
        x = x.unsqueeze(0).unsqueeze(0)  # 添加批次和通道维度
        x = self.conv(x)
        x = x.view(x.size(0), -1)
        return self.fc(x)
    
    def choose_action(self, state: np.ndarray) -> int:
        """
        根据当前状态选择动作
        
        Args:
            state: 当前状态
            
        Returns:
            动作索引
        """
        try:
            state_tensor = torch.FloatTensor(state)
            with torch.no_grad():
                q_values = self.forward(state_tensor)
            
            # epsilon-greedy策略
            epsilon = 0.1  # 探索率
            if np.random.rand() < epsilon:
                # 随机选择动作
                action = np.random.randint(0, self.output_dim)
                logger.debug(f"Random action chosen: {action}")
            else:
                # 选择Q值最大的动作
                action = torch.argmax(q_values).item()
                logger.debug(f"Greedy action chosen: {action} (Q-values: {q_values.numpy()})")
            
            return action
            
        except Exception as e:
            logger.error(f"Failed to choose action: {e}")
            return np.random.randint(0, self.output_dim)
    
    def train(self, states: List[np.ndarray], actions: List[int], rewards: List[float], next_states: List[np.ndarray], dones: List[bool]):
        """
        训练DQN代理
        
        Args:
            states: 状态列表
            actions: 动作列表
            rewards: 奖励列表
            next_states: 下一个状态列表
            dones: 是否结束列表
        """
        try:
            # 转换为张量
            state_tensor = torch.FloatTensor(np.array(states))
            action_tensor = torch.LongTensor(np.array(actions))
            reward_tensor = torch.FloatTensor(np.array(rewards))
            next_state_tensor = torch.FloatTensor(np.array(next_states))
            done_tensor = torch.BoolTensor(np.array(dones))
            
            # 计算Q值
            q_values = self.forward(state_tensor).gather(1, action_tensor.unsqueeze(1)).squeeze(1)
            
            # 计算目标Q值
            next_q_values = self.forward(next_state_tensor).max(1)[0]
            target_q_values = reward_tensor + 0.99 * next_q_values * (~done_tensor)
            
            # 计算损失
            loss = self.loss_fn(q_values, target_q_values.detach())
            
            # 反向传播
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            logger.debug(f"DQN training completed. Loss: {loss.item()}")
            
            return loss.item()
            
        except Exception as e:
            logger.error(f"Failed to train DQN agent: {e}")
            return None

class SimulatedEngine:
    """模拟游戏引擎"""
    
    def __init__(self):
        self.game_over = False
        self.current_step = 0
        self.fps = 60
        self.memory_usage = 100 * 1024 * 1024  # 100MB
        
    def load_level(self, level_path: str) -> Any:
        """加载关卡"""
        class SimulatedLevel:
            def __init__(self, name):
                self.name = name
                self.width = 1024
                self.height = 768
                self.objects = []
        
        return SimulatedLevel(os.path.basename(level_path))
    
    def start(self):
        """启动引擎"""
        logger.info("Simulated engine started")
        self.game_over = False
        self.current_step = 0
        
    def step(self, action: int) -> tuple:
        """执行一步游戏"""
        self.current_step += 1
        
        # 模拟奖励
        reward = np.random.uniform(-0.1, 0.1)
        if action % 4 == 0:  # 偶尔给予正奖励
            reward += 1.0
            
        # 模拟游戏结束
        if self.current_step > 10000:
            self.game_over = True
            
        # 模拟异常
        info = {}
        if np.random.rand() < 0.001:  # 0.1%的概率出现异常
            info['collision_without_response'] = True
        
        info['fps'] = self.fps
        info['memory_usage'] = self.memory_usage + self.current_step * 100  # 模拟内存增长
        info['collision'] = np.random.rand() < 0.01  # 1%的概率发生碰撞
        
        return reward, self.game_over, info
    
    def get_screen(self) -> np.ndarray:
        """获取游戏画面"""
        # 模拟游戏画面
        screen = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # 添加一些模拟的游戏元素
        cv2.rectangle(screen, (100, 100), (200, 200), (255, 0, 0), -1)  # 玩家角色
        cv2.circle(screen, (300, 300), 20, (0, 255, 0), -1)  # 敌人
        
        return screen
    
    def get_avg_fps(self) -> float:
        """获取平均帧率"""
        return self.fps + np.random.normal(0, 5)  # 加入一些噪声
    
    def get_memory_usage(self) -> int:
        """获取内存使用情况"""
        return self.memory_usage + self.current_step * 100
    
    def get_cpu_usage(self) -> float:
        """获取CPU使用率"""
        return np.random.uniform(0, 50)  # 模拟CPU使用率
    
    def save_state(self) -> Any:
        """保存游戏状态"""
        return {
            'step': self.current_step,
            'game_over': self.game_over,
            'memory_usage': self.get_memory_usage(),
            'fps': self.get_avg_fps()
        }
    
    def load_state(self, state):
        """加载游戏状态"""
        self.current_step = state['step']
        self.game_over = state['game_over']
        logger.info(f"Game state loaded at step {self.current_step}")
    
    def stop(self):
        """停止引擎"""
        logger.info("Simulated engine stopped")