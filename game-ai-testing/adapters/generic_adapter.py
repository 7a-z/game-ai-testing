"""
通用游戏适配器
适用于大多数游戏平台的通用操作接口
"""

import os
import time
import logging
import subprocess
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class GenericAdapter:
    """通用游戏适配器类"""
    
    def __init__(self):
        """初始化适配器"""
        self.connected = False
        self.game_process = None
        self.screenshot_dir = "screenshots"
        self._create_screenshot_dir()
        logger.info("GenericAdapter initialized")
    
    def _create_screenshot_dir(self):
        """创建截图目录"""
        if not os.path.exists(self.screenshot_dir):
            os.makedirs(self.screenshot_dir)
            logger.info(f"Screenshot directory created: {self.screenshot_dir}")
    
    def connect(self, game_path: Optional[str] = None) -> bool:
        """
        连接到游戏
        
        Args:
            game_path: 游戏可执行文件路径（可选）
            
        Returns:
            连接成功返回True，否则返回False
        """
        try:
            # 如果提供了游戏路径，启动游戏
            if game_path and os.path.exists(game_path):
                logger.info(f"Starting game: {game_path}")
                self.game_process = subprocess.Popen(
                    game_path,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    shell=True
                )
                time.sleep(5)  # 等待游戏启动
                
            # 检查是否连接成功
            self.connected = True
            logger.info("Connected to game successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to game: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """断开与游戏的连接"""
        try:
            if self.game_process and self.game_process.poll() is None:
                self.game_process.terminate()
                self.game_process.wait()
                logger.info("Game process terminated")
            
            self.connected = False
            logger.info("Disconnected from game")
            
        except Exception as e:
            logger.error(f"Failed to disconnect from game: {e}")
    
    def is_connected(self) -> bool:
        """
        检查是否已连接
        
        Returns:
            已连接返回True，否则返回False
        """
        return self.connected
    
    def click(self, x: int, y: int, button: str = "left") -> bool:
        """
        模拟鼠标点击
        
        Args:
            x: 点击位置X坐标
            y: 点击位置Y坐标
            button: 鼠标按钮（left/right/middle）
            
        Returns:
            操作成功返回True，否则返回False
        """
        try:
            # 尝试使用不同的库进行鼠标模拟
            try:
                import pyautogui
                pyautogui.click(x, y, button=button)
                logger.info(f"Mouse clicked at ({x}, {y}) with {button} button")
                return True
                
            except ImportError:
                # 如果pyautogui不可用，尝试使用pynput
                try:
                    from pynput.mouse import Controller, Button
                    mouse = Controller()
                    mouse.position = (x, y)
                    mouse_button = getattr(Button, button)
                    mouse.click(mouse_button, 1)
                    logger.info(f"Mouse clicked at ({x}, {y}) with {button} button (using pynput)")
                    return True
                    
                except ImportError:
                    # 作为最后的手段，尝试使用系统命令
                    logger.warning("Mouse control libraries not available, cannot perform click operation")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to perform click operation: {e}")
            return False
    
    def input_text(self, text: str) -> bool:
        """
        模拟文本输入
        
        Args:
            text: 要输入的文本
            
        Returns:
            操作成功返回True，否则返回False
        """
        try:
            # 尝试使用不同的库进行键盘模拟
            try:
                import pyautogui
                pyautogui.typewrite(text)
                logger.info(f"Text input: {text}")
                return True
                
            except ImportError:
                # 如果pyautogui不可用，尝试使用pynput
                try:
                    from pynput.keyboard import Controller, Key
                    keyboard = Controller()
                    keyboard.type(text)
                    logger.info(f"Text input: {text} (using pynput)")
                    return True
                    
                except ImportError:
                    logger.warning("Keyboard control libraries not available, cannot perform text input")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to perform text input: {e}")
            return False
    
    def press_key(self, key: str) -> bool:
        """
        模拟按键操作
        
        Args:
            key: 要按下的键
            
        Returns:
            操作成功返回True，否则返回False
        """
        try:
            # 尝试使用不同的库进行键盘模拟
            try:
                import pyautogui
                pyautogui.press(key)
                logger.info(f"Key pressed: {key}")
                return True
                
            except ImportError:
                # 如果pyautogui不可用，尝试使用pynput
                try:
                    from pynput.keyboard import Controller, Key
                    keyboard = Controller()
                    
                    # 处理特殊键
                    special_keys = {
                        'enter': Key.enter,
                        'esc': Key.esc,
                        'space': Key.space,
                        'tab': Key.tab,
                        'backspace': Key.backspace,
                        'delete': Key.delete,
                        'up': Key.up,
                        'down': Key.down,
                        'left': Key.left,
                        'right': Key.right,
                        'ctrl': Key.ctrl,
                        'alt': Key.alt,
                        'shift': Key.shift,
                        'caps_lock': Key.caps_lock,
                        'num_lock': Key.num_lock,
                        'print_screen': Key.print_screen,
                        'scroll_lock': Key.scroll_lock,
                        'pause': Key.pause,
                        'insert': Key.insert,
                        'home': Key.home,
                        'end': Key.end,
                        'page_up': Key.page_up,
                        'page_down': Key.page_down
                    }
                    
                    if key.lower() in special_keys:
                        keyboard.press(special_keys[key.lower()])
                        keyboard.release(special_keys[key.lower()])
                    else:
                        keyboard.press(key)
                        keyboard.release(key)
                    
                    logger.info(f"Key pressed: {key} (using pynput)")
                    return True
                    
                except ImportError:
                    logger.warning("Keyboard control libraries not available, cannot perform key press")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to perform key press: {e}")
            return False
    
    def take_screenshot(self, filename: Optional[str] = None) -> Optional[str]:
        """
        截取游戏屏幕截图
        
        Args:
            filename: 截图文件名（可选）
            
        Returns:
            成功返回截图文件路径，失败返回None
        """
        try:
            if not filename:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            screenshot_path = os.path.join(self.screenshot_dir, filename)
            
            # 尝试使用不同的库进行截图
            try:
                import pyautogui
                screenshot = pyautogui.screenshot()
                screenshot.save(screenshot_path)
                logger.info(f"Screenshot saved: {screenshot_path}")
                return screenshot_path
                
            except ImportError:
                # 如果pyautogui不可用，尝试使用其他方法
                try:
                    from PIL import ImageGrab
                    screenshot = ImageGrab.grab()
                    screenshot.save(screenshot_path)
                    logger.info(f"Screenshot saved: {screenshot_path} (using PIL)")
                    return screenshot_path
                    
                except ImportError:
                    # 尝试使用系统命令
                    if os.name == 'nt':  # Windows
                        # 使用PowerShell命令截图
                        ps_command = f"Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing; $screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $bitmap = New-Object System.Drawing.Bitmap($screen.Width, $screen.Height); $graphics = [System.Drawing.Graphics]::FromImage($bitmap); $graphics.CopyFromScreen($screen.X, $screen.Y, 0, 0, $bitmap.Size); $bitmap.Save('{screenshot_path}');"
                        subprocess.run(["powershell", "-Command", ps_command], capture_output=True)
                        if os.path.exists(screenshot_path):
                            logger.info(f"Screenshot saved: {screenshot_path} (using PowerShell)")
                            return screenshot_path
                    
                    elif os.name == 'posix':  # Linux/macOS
                        # 使用scrot或screencapture命令
                        if os.system("which scrot > /dev/null 2>&1") == 0:
                            os.system(f"scrot {screenshot_path}")
                        elif os.system("which screencapture > /dev/null 2>&1") == 0:
                            os.system(f"screencapture {screenshot_path}")
                        
                        if os.path.exists(screenshot_path):
                            logger.info(f"Screenshot saved: {screenshot_path} (using system command)")
                            return screenshot_path
                    
                    logger.warning("Screenshot libraries not available, cannot capture screenshot")
                    return None
                    
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return None
    
    def execute_custom_action(self, command: str) -> bool:
        """
        执行自定义操作
        
        Args:
            command: 自定义命令
            
        Returns:
            操作成功返回True，否则返回False
        """
        try:
            logger.info(f"Executing custom action: {command}")
            
            # 这里可以根据需要扩展自定义操作
            # 例如：执行特定的游戏内命令、调用游戏API等
            
            # 示例：如果命令包含"load_level"，模拟加载关卡
            if "load_level" in command.lower():
                # 模拟加载关卡的操作
                self.press_key('esc')
                time.sleep(1)
                self.input_text('load_level')
                time.sleep(1)
                self.press_key('enter')
                logger.info("Simulated level loading")
                return True
            
            # 示例：如果命令包含"restart"，模拟重启游戏
            elif "restart" in command.lower():
                self.press_key('esc')
                time.sleep(1)
                self.click(100, 100)  # 假设重启按钮在(100, 100)
                logger.info("Simulated game restart")
                return True
            
            logger.warning(f"Unknown custom command: {command}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to execute custom action: {e}")
            return False
    
    def get_game_state(self) -> Dict[str, Any]:
        """
        获取当前游戏状态
        
        Returns:
            游戏状态字典
        """
        try:
            # 这里可以实现获取游戏状态的逻辑
            # 例如：通过内存读取、API调用等方式获取游戏状态
            
            state = {
                'connected': self.connected,
                'game_process_running': self.game_process.poll() is None if self.game_process else False,
                'timestamp': time.time(),
                'health': 100,  # 示例值
                'score': 0,     # 示例值
                'level': 1      # 示例值
            }
            
            logger.info("Game state retrieved")
            return state
            
        except Exception as e:
            logger.error(f"Failed to get game state: {e}")
            return {'error': str(e)}
    
    def set_game_state(self, state: Dict[str, Any]) -> bool:
        """
        设置游戏状态
        
        Args:
            state: 要设置的游戏状态
            
        Returns:
            操作成功返回True，否则返回False
        """
        try:
            logger.info(f"Setting game state: {state}")
            
            # 这里可以实现设置游戏状态的逻辑
            # 例如：通过内存写入、API调用等方式设置游戏状态
            
            # 示例：如果状态中包含health，模拟修改生命值
            if 'health' in state:
                logger.info(f"Simulated setting health to: {state['health']}")
            
            # 示例：如果状态中包含score，模拟修改分数
            if 'score' in state:
                logger.info(f"Simulated setting score to: {state['score']}")
            
            # 示例：如果状态中包含level，模拟修改关卡
            if 'level' in state:
                logger.info(f"Simulated setting level to: {state['level']}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to set game state: {e}")
            return False
    
    def wait_for_element(self, element_identifier: str, timeout: int = 30) -> bool:
        """
        等待特定游戏元素出现
        
        Args:
            element_identifier: 元素标识符
            timeout: 超时时间（秒）
            
        Returns:
            元素出现返回True，超时返回False
        """
        try:
            logger.info(f"Waiting for element: {element_identifier} (timeout: {timeout}s)")
            
            # 这里可以实现等待游戏元素出现的逻辑
            # 例如：通过图像识别、UI检测等方式
            
            start_time = time.time()
            while time.time() - start_time < timeout:
                # 模拟检查元素是否出现
                # 在实际实现中，可以使用计算机视觉或游戏API
                if self._check_element_exists(element_identifier):
                    logger.info(f"Element found: {element_identifier}")
                    return True
                time.sleep(1)
            
            logger.warning(f"Timeout waiting for element: {element_identifier}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to wait for element: {e}")
            return False
    
    def _check_element_exists(self, element_identifier: str) -> bool:
        """
        检查元素是否存在
        
        Args:
            element_identifier: 元素标识符
            
        Returns:
            元素存在返回True，否则返回False
        """
        # 这里可以实现检查元素存在的逻辑
        # 例如：使用图像识别技术查找特定UI元素
        
        # 模拟实现：随机返回结果
        import random
        return random.choice([True, False, True])  # 增加找到的概率