"""
六人局狼人杀游戏控制器
配置：1狼人、1预言家、1女巫、3村民
"""

import os
import sys
import signal
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agents.wolf import create_Wolf
from agents.seer import create_Seer
from agents.villager import create_Villager
from agents.witch import create_Witch

load_dotenv()


class SummaryAgent:
    """用于总结发言的代理"""

    def __init__(self):
        self.agent = Agent(
            model=OpenAILike(
                id=os.getenv("QWEN_MODEL_ID"),
                api_key=os.getenv("QWEN_API_KEY"),
                base_url=os.getenv("QWEN_BASE_URL"),
            ),
            instructions="""你是一个游戏助手，负责总结玩家的发言。
请简洁地总结每个玩家的主要观点和态度，不超过50字。""",
            markdown=False,
        )

    def summarize(self, speeches: dict) -> str:
        """总结所有玩家的发言

        Args:
            speeches: 字典，key为玩家编号，value为发言内容

        Returns:
            str: 总结内容
        """
        prompt = "请总结以下玩家的发言：\n"
        for player_id, speech in speeches.items():
            prompt += f"玩家{player_id}: {speech}\n"

        print("\n===== 正在总结发言 =====")
        self.agent.print_response(prompt, stream=True)
        print("===== 总结完成 =====\n")

        # 这里返回一个占位符，实际总结已经通过print_response打印
        return "发言总结已完成"


class SixPlayerGameController:
    """六人局游戏控制器"""

    def __init__(self):
        # 创建6个玩家
        # 配置：玩家1=狼人，玩家2=预言家，玩家3=女巫，玩家4-6=村民
        self.wolf = create_Wolf(self)
        self.seer = create_Seer(self)
        self.witch = create_Witch(self)
        self.villager1 = create_Villager(self)
        self.villager2 = create_Villager(self)
        self.villager3 = create_Villager(self)

        # 玩家列表
        self.players = {
            1: {"agent": self.wolf, "role": "狼人", "alive": True},
            2: {"agent": self.seer, "role": "预言家", "alive": True},
            3: {"agent": self.witch, "role": "女巫", "alive": True},
            4: {"agent": self.villager1, "role": "村民", "alive": True},
            5: {"agent": self.villager2, "role": "村民", "alive": True},
            6: {"agent": self.villager3, "role": "村民", "alive": True},
        }

        # 游戏状态
        self.day = 0
        self.witch_antidote = 1  # 女巫解药数量
        self.witch_poison = 1  # 女巫毒药数量
        self.wolf_kill_target = None  # 狼人当晚杀的人
        self.poison_kill_target = None  # 女巫毒死的人
        self.votes = {}  # 投票记录
        self.summary_agent = SummaryAgent()
        self.interrupted = False  # 中断标志

        # 设置信号处理
        signal.signal(signal.SIGINT, self._handle_interrupt)

    def _handle_interrupt(self, signum, frame):
        """处理 Ctrl+C 中断"""
        print("\n\n收到中断信号，正在安全退出游戏...")
        self.interrupted = True

    def get_alive_players(self) -> list:
        """获取存活玩家列表"""
        return [pid for pid, player in self.players.items() if player["alive"]]

    def get_alive_players_str(self) -> str:
        """获取存活玩家字符串"""
        alive = self.get_alive_players()
        return ", ".join([f"玩家{i}" for i in alive])

    def night_phase_wolf(self):
        """夜晚阶段 - 狼人杀人"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 狼人行动")
        print(f"{'='*60}")

        wolf_agent = self.players[1]["agent"]
        alive_players = self.get_alive_players_str()

        prompt = f"""现在是第{self.day}晚，你是玩家1（狼人）。
存活的玩家有：{alive_players}

⚠️ 注意：你必须使用kill工具选择一名玩家进行击杀，这是强制性的，不能跳过。

请立即使用kill工具选择你要杀死的对象。"""

        print(f"\n💀 狼人正在思考...")
        wolf_agent.print_response(prompt, stream=True)

    def night_phase_seer(self):
        """夜晚阶段 - 预言家验人"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 预言家行动")
        print(f"{'='*60}")

        seer_agent = self.players[2]["agent"]
        alive_players = self.get_alive_players_str()

        prompt = f"""现在是第{self.day}晚，你是玩家2（预言家）。
存活的玩家有：{alive_players}

请使用verify工具选择你要验证的玩家对象。"""

        print(f"\n🔮 预言家正在思考...")
        seer_agent.print_response(prompt, stream=True)

    def night_phase_witch(self):
        """夜晚阶段 - 女巫行动"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 女巫行动")
        print(f"{'='*60}")

        witch_agent = self.players[3]["agent"]
        alive_players = self.get_alive_players_str()

        # 构建女巫的提示
        antidote_info = f"解药：{self.witch_antidote}瓶" if self.witch_antidote > 0 else "解药：已用完"
        poison_info = f"毒药：{self.witch_poison}瓶" if self.witch_poison > 0 else "毒药：已用完"

        prompt = f"""现在是第{self.day}晚，你是玩家3（女巫）。
存活的玩家有：{alive_players}

你的药水状态：
- {antidote_info}
- {poison_info}

注意：解药和毒药不能在同一晚使用。

{f"今晚被狼人杀死的玩家是：玩家{self.wolf_kill_target}" if self.wolf_kill_target else "狼人还未行动"}

请决定是否使用save或poison工具。如果不使用，请说明原因。"""

        print(f"\n🧪 女巫正在思考...")
        witch_agent.print_response(prompt, stream=True)

    def day_phase_speak(self):
        """白天阶段 - 玩家依次发言"""
        if self.interrupted:
            return {}

        print(f"\n{'='*60}")
        print(f"第 {self.day} 天 - 发言阶段")
        print(f"{'='*60}")

        speeches = {}
        alive_players = self.get_alive_players()

        for player_id in alive_players:
            if self.interrupted:
                break

            role = self.players[player_id]["role"]
            agent = self.players[player_id]["agent"]

            prompt = f"""现在是第{self.day}天白天，你是玩家{player_id}（{role}）。
存活的玩家有：{self.get_alive_players_str()}

请根据你的角色和当前局势进行发言（简短，1-2句话）。"""

            print(f"\n{'─'*60}")
            print(f"💬 玩家{player_id}（{role}）发言：")
            print(f"{'─'*60}")

            # 使用print_response并捕获输出
            import io
            from contextlib import redirect_stdout

            captured_output = io.StringIO()
            with redirect_stdout(captured_output):
                agent.print_response(prompt, stream=True)

            speech_content = captured_output.getvalue()
            print(speech_content, end='')

            speeches[player_id] = speech_content

        return speeches

    def day_phase_vote(self, speeches_summary: str):
        """白天阶段 - 投票"""
        if self.interrupted:
            return {}

        print(f"\n{'='*60}")
        print(f"第 {self.day} 天 - 投票阶段")
        print(f"{'='*60}")

        alive_players = self.get_alive_players()
        self.votes = {}

        for player_id in alive_players:
            if self.interrupted:
                break

            role = self.players[player_id]["role"]
            agent = self.players[player_id]["agent"]

            # 设置当前投票者，让工具可以记录
            self.current_voter = player_id

            prompt = f"""现在是第{self.day}天投票阶段，你是玩家{player_id}（{role}）。

其他玩家的发言总结：
{speeches_summary}

存活的玩家有：{self.get_alive_players_str()}

请根据其他玩家的发言，使用vote工具选择你要投票的玩家。"""

            print(f"\n{'─'*60}")
            print(f"🗳️  玩家{player_id}（{role}）投票：")
            print(f"{'─'*60}")

            agent.print_response(prompt, stream=True)

        # 统计投票并淘汰玩家
        self._eliminate_player()

        return self.votes

    def _eliminate_player(self):
        """根据投票结果淘汰玩家"""
        if not self.votes:
            return

        # 统计每个玩家的得票数
        vote_count = {}
        for voter, target in self.votes.items():
            if isinstance(target, int):
                vote_count[target] = vote_count.get(target, 0) + 1

        if not vote_count:
            print(f"\n{'─'*60}")
            print("📊 投票统计完成，但未获取到有效投票")
            print(f"{'─'*60}")
            return

        # 找出得票最多的玩家
        max_votes = max(vote_count.values())
        candidates = [pid for pid, count in vote_count.items() if count == max_votes]

        # 显示投票统计
        print(f"\n{'─'*60}")
        print("📊 投票统计：")
        for pid, count in sorted(vote_count.items()):
            role = self.players[pid]["role"]
            status = "存活" if self.players[pid]["alive"] else "已死亡"
            print(f"   玩家{pid}（{role}, {status}）: {count}票")
        print(f"{'─'*60}")

        # 淘汰得票最多的玩家（如果有多个，随机选一个）
        if len(candidates) == 1:
            eliminated = candidates[0]
            self.players[eliminated]["alive"] = False
            role = self.players[eliminated]["role"]
            print(f"\n☠️  玩家{eliminated}（{role}）被投票处决")
        else:
            print(f"\n⚖️  多名玩家得票相同（{', '.join([f'玩家{pid}' for pid in candidates])}），平票无人出局")
        print(f"{'─'*60}")

    def check_game_over(self) -> tuple:
        """检查游戏是否结束

        Returns:
            tuple: (game_over: bool, winner: str)
        """
        alive_players = self.get_alive_players()
        alive_wolves = [pid for pid in alive_players if self.players[pid]["role"] == "狼人"]
        alive_villagers = [pid for pid in alive_players if self.players[pid]["role"] in ["村民", "预言家", "女巫"]]

        if not alive_wolves:
            return True, "好人阵营"
        if len(alive_wolves) >= len(alive_villagers):
            return True, "狼人阵营"

        return False, None

    def run_night(self):
        """运行整个夜晚阶段"""
        if self.interrupted:
            return

        self.day += 1

        # 狼人行动
        self.night_phase_wolf()

        # 预言家行动
        self.night_phase_seer()

        # 女巫行动
        self.night_phase_witch()

        # 处理夜晚死亡
        self._process_night_deaths()

    def _process_night_deaths(self):
        """处理夜晚的死亡情况"""
        deaths = []

        # 处理狼人击杀
        if self.wolf_kill_target and self.wolf_kill_target != "poison":
            if self.players[self.wolf_kill_target]["alive"]:
                self.players[self.wolf_kill_target]["alive"] = False
                deaths.append(self.wolf_kill_target)

        # 处理女巫毒杀
        if hasattr(self, 'poison_kill_target') and self.poison_kill_target:
            if self.players[self.poison_kill_target]["alive"]:
                self.players[self.poison_kill_target]["alive"] = False
                if self.poison_kill_target not in deaths:
                    deaths.append(self.poison_kill_target)

        # 显示死亡信息
        if deaths:
            print(f"\n{'='*60}")
            print(f"☠️  天亮了，昨晚死亡的玩家：")
            for player_id in deaths:
                role = self.players[player_id]["role"]
                print(f"   玩家{player_id}（{role}）")
            print(f"{'='*60}")
        else:
            print(f"\n{'='*60}")
            print("🌅 天亮了，昨晚是平安夜，无人死亡")
            print(f"{'='*60}")

        # 重置夜晚目标
        self.wolf_kill_target = None
        if hasattr(self, 'poison_kill_target'):
            self.poison_kill_target = None

    def run_day(self):
        """运行整个白天阶段"""
        if self.interrupted:
            return

        # 发言阶段
        speeches = self.day_phase_speak()

        if not speeches or self.interrupted:
            return

        # 总结发言
        summary = self.summary_agent.summarize(speeches)

        if self.interrupted:
            return

        # 投票阶段
        votes = self.day_phase_vote(summary)

    def start_game(self, max_days=10):
        """开始游戏

        Args:
            max_days: 最大游戏天数，防止无限循环
        """
        print("\n")
        print("="*60)
        print("🐺 六人局狼人杀游戏开始！")
        print("="*60)
        print("🎭 玩家配置：")
        for pid, player in self.players.items():
            print(f"   玩家{pid}: {player['role']}")
        print("="*60)
        print("💡 提示：按 Ctrl+C 可随时中断游戏")
        print("="*60)

        while self.day < max_days and not self.interrupted:
            # 夜晚阶段
            self.run_night()

            # 检查游戏是否结束
            game_over, winner = self.check_game_over()
            if game_over or self.interrupted:
                break

            # 白天阶段
            self.run_day()

            # 检查游戏是否结束
            game_over, winner = self.check_game_over()
            if game_over or self.interrupted:
                break

        if self.interrupted:
            print("\n\n" + "="*60)
            print("⚠️  游戏已被中断")
            print("="*60)
        elif game_over:
            print("\n\n" + "="*60)
            print(f"🎉 游戏结束！{winner}获胜！")
            print("="*60)
        elif self.day >= max_days:
            print("\n\n" + "="*60)
            print("⏰ 游戏达到最大天数限制，平局！")
            print("="*60)


if __name__ == "__main__":
    game = SixPlayerGameController()
    game.start_game()
