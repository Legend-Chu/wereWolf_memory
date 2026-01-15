"""
狼人杀游戏主程序
可以选择不同的游戏模式和AI模型
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from game_controller.six_game_controller import SixPlayerGameController
from game_controller.twelve_game_controller import TwelvePlayerGameController

load_dotenv()


def select_model():
    """选择AI模型"""
    print("\n" + "="*60)
    print("🤖 请选择AI模型")
    print("="*60)
    print("  1. 通义千问 (Qwen)")
    print("  2. 智谱 GLM")
    print("="*60)

    while True:
        try:
            choice = input("\n请输入选项 (1-2): ").strip()

            if choice == "1":
                # 使用通义千问
                os.environ["AGENT_MODEL_ID"] = os.getenv("QWEN_MODEL_ID")
                os.environ["AGENT_API_KEY"] = os.getenv("QWEN_API_KEY")
                os.environ["AGENT_BASE_URL"] = os.getenv("QWEN_BASE_URL")
                print("\n✓ 已选择：通义千问 (Qwen)")
                return True

            elif choice == "2":
                # 使用智谱 GLM
                os.environ["AGENT_MODEL_ID"] = os.getenv("GLM_MODEL_ID")
                os.environ["AGENT_API_KEY"] = os.getenv("GLM_API_KEY")
                os.environ["AGENT_BASE_URL"] = os.getenv("GLM_BASE_URL")
                print("\n✓ 已选择：智谱 GLM")
                return True

            else:
                print("❌ 无效选项，请重新输入 (1-2)")

        except KeyboardInterrupt:
            print("\n\n模型选择已取消")
            return False
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            return False


def select_game_mode():
    """选择游戏模式"""
    print("\n" + "="*60)
    print("🐺 狼人杀游戏模拟器")
    print("="*60)
    print("\n请选择游戏模式：")
    print("  1. 六人局 (1狼人、1预言家、1女巫、3村民)")
    print("  2. 十二人局 (4狼人、4村民、4神职)")
    print("  3. 退出")
    print("="*60)

    while True:
        try:
            choice = input("\n请输入选项 (1-3): ").strip()

            if choice == "1":
                # 启动六人局游戏
                print("\n正在启动六人局游戏...")
                game = SixPlayerGameController()
                game.start_game(max_days=10)
                return True

            elif choice == "2":
                # 启动十二人局游戏
                print("\n正在启动十二人局游戏...")
                game = TwelvePlayerGameController()
                game.start_game(max_days=15)
                return True

            elif choice == "3":
                print("\n👋 再见！")
                return False

            else:
                print("❌ 无效选项，请重新输入 (1-3)")

        except KeyboardInterrupt:
            print("\n\n游戏已退出")
            return False
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            return False


def main():
    """主函数：选择模型和游戏模式并开始游戏"""

    # 首先选择模型
    if not select_model():
        return

    # 然后选择游戏模式
    select_game_mode()


if __name__ == "__main__":
    main()
