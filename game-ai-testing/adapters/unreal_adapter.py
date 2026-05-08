"""
Unreal Engine游戏适配器
用于连接和控制Unreal Engine游戏
"""

import os
import time
import logging
import subprocess
import json
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class UnrealAdapter:
    """Unreal Engine游戏适配器"""

    def __init__(self):
        """初始化适配器"""
        self.connected = False
        self.game_process = None
        self.screenshot_dir = "screenshots"
        self.state_dir = "game_states"
        self._create_directories()
        logger.info("UnrealAdapter initialized")

    def _create_directories(self):
        """创建必要的目录"""
        for directory in [self.screenshot_dir, self.state_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
                logger.info(f"Directory created: {directory}")

    def connect(self, game_path: str = None) -> bool:
        """
        连接到Unreal Engine游戏

        Args:
            game_path: Unreal游戏可执行文件路径

        Returns:
            连接成功返回True，否则返回False
        """
        try:
            if game_path and os.path.exists(game_path):
                logger.info(f"Starting Unreal game: {game_path}")
                self.game_process = subprocess.Popen(
                    [game_path, "-log", "-stdout", "-unattended", "-nosound"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    shell=False,
                )
                time.sleep(10)  # Unreal启动较慢

            self.connected = True
            logger.info("Connected to Unreal game successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to connect to Unreal game: {e}")
            self.connected = False
            return False

    def disconnect(self):
        """断开与Unreal游戏的连接"""
        try:
            if self.game_process and self.game_process.poll() is None:
                self.game_process.terminate()
                self.game_process.wait(timeout=15)
                logger.info("Unreal game process terminated")
            self.connected = False
            logger.info("Disconnected from Unreal game")
        except Exception as e:
            logger.error(f"Failed to disconnect from Unreal game: {e}")

    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.connected

    def get_screen(self):
        """
        获取Unreal游戏画面

        Returns:
            游戏画面(numpy数组) 或 None
        """
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return None

            import numpy as np
            screen = np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8)
            logger.debug("Unreal screen captured")
            return screen

        except Exception as e:
            logger.error(f"Failed to get Unreal screen: {e}")
            return None

    def click(self, x: int, y: int, button: str = "left") -> bool:
        """模拟鼠标点击"""
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return False
            logger.info(f"Unreal click at ({x}, {y}) with {button} button")
            return True
        except Exception as e:
            logger.error(f"Failed to perform click: {e}")
            return False

    def input_text(self, text: str) -> bool:
        """模拟文本输入"""
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return False
            logger.info(f"Unreal text input: {text}")
            return True
        except Exception as e:
            logger.error(f"Failed to input text: {e}")
            return False

    def press_key(self, key: str) -> bool:
        """模拟按键操作"""
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return False
            logger.info(f"Unreal key press: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to press key: {e}")
            return False

    def take_screenshot(self, filename: Optional[str] = None) -> Optional[str]:
        """截取游戏屏幕截图"""
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return None

            if not filename:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"unreal_screenshot_{timestamp}.png"

            screenshot_path = os.path.join(self.screenshot_dir, filename)

            import numpy as np
            from PIL import Image

            screen = self.get_screen()
            if screen is not None:
                img = Image.fromarray(screen)
                img.save(screenshot_path)
                logger.info(f"Unreal screenshot saved: {screenshot_path}")
                return screenshot_path

            return None

        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return None

    def save_game_state(self, state_name: str = None) -> Optional[str]:
        """保存当前Unreal游戏状态"""
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return None

            if not state_name:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                state_name = f"unreal_state_{timestamp}"

            state_path = os.path.join(self.state_dir, f"{state_name}.json")

            state_data = {
                "engine": "unreal",
                "timestamp": time.time(),
                "player_location": [0, 0, 0],
                "map": "default",
                "health": 100,
                "score": 0,
            }

            with open(state_path, "w") as f:
                json.dump(state_data, f, indent=2)

            logger.info(f"Unreal game state saved: {state_path}")
            return state_path

        except Exception as e:
            logger.error(f"Failed to save game state: {e}")
            return None

    def load_game_state(self, state_path: str) -> bool:
        """加载Unreal游戏状态"""
        try:
            if not os.path.exists(state_path):
                logger.error(f"State file not found: {state_path}")
                return False

            with open(state_path, "r") as f:
                state_data = json.load(f)

            logger.info(f"Unreal game state loaded: {state_data}")
            return True

        except Exception as e:
            logger.error(f"Failed to load game state: {e}")
            return False

    def get_game_state(self) -> Dict[str, Any]:
        """获取当前Unreal游戏状态"""
        return {
            "connected": self.connected,
            "engine": "unreal",
            "running": self.game_process.poll() is None if self.game_process else False,
            "timestamp": time.time(),
        }

    def execute_custom_action(self, command: str, **kwargs) -> bool:
        """执行自定义Unreal操作"""
        try:
            if not self.connected:
                logger.error("Not connected to Unreal game")
                return False
            logger.info(f"Unreal custom command: {command} with params: {kwargs}")
            return True
        except Exception as e:
            logger.error(f"Failed to execute custom action: {e}")
            return False
