"""
十二人局狼人杀游戏控制器
配置：4狼人、4村民、4神职（预言家、女巫、守卫、白痴）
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
from agents.guard import create_Guard
from agents.idiot import create_Idiot

load_dotenv()


class SummaryAgent:
    """用于总结发言的代理"""

    def __init__(self):
        self.agent = Agent(
            model=OpenAILike(
                id=os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID")),
                api_key=os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY")),
                base_url=os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL")),
            ),
            instructions="""你是一个游戏助手，负责总结玩家的发言。
请简洁地总结每个玩家的主要观点和态度，不超过100字。""",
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

        return "发言总结已完成"


class TwelvePlayerGameController:
    """十二人局游戏控制器"""

    def __init__(self):
        # 创建12个玩家
        # 配置：
        # 玩家1-4: 狼人
        # 玩家5: 预言家
        # 玩家6: 女巫
        # 玩家7: 守卫
        # 玩家8: 白痴
        # 玩家9-12: 村民
        self.wolf1 = create_Wolf(self)
        self.wolf2 = create_Wolf(self)
        self.wolf3 = create_Wolf(self)
        self.wolf4 = create_Wolf(self)
        self.seer = create_Seer(self)
        self.witch = create_Witch(self)
        self.guard = create_Guard(self)
        self.idiot = create_Idiot(self)
        self.villager1 = create_Villager(self)
        self.villager2 = create_Villager(self)
        self.villager3 = create_Villager(self)
        self.villager4 = create_Villager(self)

        # 玩家列表
        self.players = {
            1: {"agent": self.wolf1, "role": "狼人", "alive": True, "can_vote": True},
            2: {"agent": self.wolf2, "role": "狼人", "alive": True, "can_vote": True},
            3: {"agent": self.wolf3, "role": "狼人", "alive": True, "can_vote": True},
            4: {"agent": self.wolf4, "role": "狼人", "alive": True, "can_vote": True},
            5: {"agent": self.seer, "role": "预言家", "alive": True, "can_vote": True},
            6: {"agent": self.witch, "role": "女巫", "alive": True, "can_vote": True},
            7: {"agent": self.guard, "role": "守卫", "alive": True, "can_vote": True},
            8: {"agent": self.idiot, "role": "白痴", "alive": True, "can_vote": True},
            9: {"agent": self.villager1, "role": "村民", "alive": True, "can_vote": True},
            10: {"agent": self.villager2, "role": "村民", "alive": True, "can_vote": True},
            11: {"agent": self.villager3, "role": "村民", "alive": True, "can_vote": True},
            12: {"agent": self.villager4, "role": "村民", "alive": True, "can_vote": True},
        }

        # 游戏状态
        self.day = 0
        self.witch_antidote = 1  # 女巫解药数量
        self.witch_poison = 1  # 女巫毒药数量
        self.wolf_kill_target = None  # 狼人当晚杀的人
        self.guard_protected_target = None  # 守卫保护的人
        self.guard_last_protected = None  # 守卫上晚保护的人（不能连续两晚保护同一人）
        self.guard_history = []  # 守卫守护历史记录，确保每个玩家只被守护一次
        self.idiot_revealed = False  # 白痴是否已揭示身份
        self.votes = {}  # 投票记录
        self.summary_agent = SummaryAgent()
        self.interrupted = False  # 中断标志

        # 设置信号处理
        signal.signal(signal.SIGINT, self._handle_interrupt)

    def _handle_interrupt(self, signum, frame):
        """处理 Ctrl+C 中断"""
        print("\n\n⚠️  收到中断信号，正在安全退出游戏...")
        self.interrupted = True
        # 强制退出所有线程
        os._exit(0)

    def get_alive_players(self) -> list:
        """获取存活玩家列表"""
        return [pid for pid, player in self.players.items() if player["alive"]]

    def get_alive_players_str(self) -> str:
        """获取存活玩家字符串"""
        alive = self.get_alive_players()
        return ", ".join([f"玩家{i}" for i in alive])

    def night_phase_guard(self):
        """夜晚阶段 - 守卫保护"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 守卫行动")
        print(f"{'='*60}")

        # 重置守卫工具的每夜使用标志
        guard_agent = self.players[7]["agent"]
        for tool in guard_agent.tools:
            if hasattr(tool, 'reset_nightly_flag'):
                tool.reset_nightly_flag()

        alive_players = self.get_alive_players_str()

        # 不能连续保护同一人的提示
        cannot_protect = ""
        if self.guard_last_protected and self.guard_last_protected in self.get_alive_players():
            cannot_protect = f"\n⚠️ 注意：你不能连续两晚保护玩家{self.guard_last_protected}"

        # 已被守护过的玩家列表（仍然存活的）
        already_guarded = [pid for pid in self.guard_history if pid in self.get_alive_players()]
        already_guarded_str = ", ".join([f"玩家{pid}" for pid in already_guarded]) if already_guarded else "无"

        prompt = f"""现在是第{self.day}晚，你是玩家7（守卫）。
存活的玩家有：{alive_players}{cannot_protect}

已在本游戏中被守护过的玩家（存活的）：{already_guarded_str}

⚠️ 重要规则：
1. 每个玩家在整个游戏中只能被守护一次
2. 不能连续两晚保护同一个玩家
3. 必须使用guard工具选择一名玩家进行保护（只能使用一次）
4. 使用完guard工具后，请等待进入下一个阶段，不要重复调用工具

请使用guard工具选择你要保护的玩家。"""

        print(f"\n🛡️  守卫正在思考...")
        try:
            guard_agent.print_response(prompt, stream=True)
        except (KeyboardInterrupt, SystemExit):
            print("\n⚠️  守卫行动被中断")
            self.interrupted = True
            return

        # 如果守卫成功保护了玩家，更新历史记录和上次保护目标
        if self.guard_protected_target:
            if self.guard_protected_target not in self.guard_history:
                self.guard_history.append(self.guard_protected_target)
            self.guard_last_protected = self.guard_protected_target

    def night_phase_wolf(self):
        """夜晚阶段 - 狼人杀人"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 狼人行动")
        print(f"{'='*60}")

        # 4个狼人依次行动，但共享同一个目标
        for wolf_id in [1, 2, 3, 4]:
            if self.interrupted:
                return

            if not self.players[wolf_id]["alive"]:
                continue

            wolf_agent = self.players[wolf_id]["agent"]
            alive_players = self.get_alive_players_str()

            prompt = f"""现在是第{self.day}晚，你是玩家{wolf_id}（狼人）。
你的同伴是：玩家1、玩家2、玩家3、玩家4
存活的玩家有：{alive_players}

⚠️ 注意：你们必须商量后统一选择一名玩家进行击杀，这是强制性的，不能跳过。

请使用kill工具选择你们要杀死的对象。"""

            print(f"\n💀 玩家{wolf_id}（狼人）正在思考...")
            try:
                wolf_agent.print_response(prompt, stream=True)
            except (KeyboardInterrupt, SystemExit):
                print("\n⚠️  狼人行动被中断")
                self.interrupted = True
                return

            # 只在第一个狼人行动时提示
            break

    def night_phase_seer(self):
        """夜晚阶段 - 预言家验人"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 预言家行动")
        print(f"{'='*60}")

        seer_agent = self.players[5]["agent"]
        alive_players = self.get_alive_players_str()

        prompt = f"""现在是第{self.day}晚，你是玩家5（预言家）。
存活的玩家有：{alive_players}

请使用verify工具选择你要验证的玩家对象。"""

        print(f"\n🔮 预言家正在思考...")
        try:
            seer_agent.print_response(prompt, stream=True)
        except (KeyboardInterrupt, SystemExit):
            print("\n⚠️  预言家行动被中断")
            self.interrupted = True
            return

    def night_phase_witch(self):
        """夜晚阶段 - 女巫行动"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 女巫行动")
        print(f"{'='*60}")

        witch_agent = self.players[6]["agent"]
        alive_players = self.get_alive_players_str()

        # 构建女巫的提示
        antidote_info = f"解药：{self.witch_antidote}瓶" if self.witch_antidote > 0 else "解药：已用完"
        poison_info = f"毒药：{self.witch_poison}瓶" if self.witch_poison > 0 else "毒药：已用完"

        # 守卫保护信息
        guard_info = ""
        if self.guard_protected_target and self.guard_protected_target == self.wolf_kill_target:
            guard_info = f"\n⚠️ 注意：玩家{self.guard_protected_target}被守卫保护，无法被救活"

        prompt = f"""现在是第{self.day}晚，你是玩家6（女巫）。
存活的玩家有：{alive_players}

你的药水状态：
- {antidote_info}
- {poison_info}

注意：解药和毒药不能在同一晚使用。{guard_info}

{f"今晚被狼人杀死的玩家是：玩家{self.wolf_kill_target}" if self.wolf_kill_target else "狼人还未行动"}

请决定是否使用save或poison工具。如果不使用，请说明原因。"""

        print(f"\n🧪 女巫正在思考...")
        try:
            witch_agent.print_response(prompt, stream=True)
        except (KeyboardInterrupt, SystemExit):
            print("\n⚠️  女巫行动被中断")
            self.interrupted = True
            return

    def night_phase_idiot(self):
        """夜晚阶段 - 白痴确认身份"""
        if self.interrupted:
            return

        print(f"\n{'='*60}")
        print(f"第 {self.day} 晚 - 白痴确认身份")
        print(f"{'='*60}")
        print("🃏 白痴睁眼确认身份...\n")

    def _process_night_deaths(self):
        """处理夜晚的死亡情况"""
        deaths = []

        # 处理狼人击杀（考虑守卫保护）
        if self.wolf_kill_target:
            if self.wolf_kill_target != self.guard_protected_target:
                # 没有被守卫保护
                if self.players[self.wolf_kill_target]["alive"]:
                    self.players[self.wolf_kill_target]["alive"] = False
                    deaths.append(self.wolf_kill_target)
            else:
                # 被守卫保护
                print(f"\n{'='*60}")
                print(f"🛡️  玩家{self.wolf_kill_target}被守卫保护，免于死亡！")
                print(f"{'='*60}")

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
        self.guard_protected_target = None

    def run_night(self):
        """运行整个夜晚阶段"""
        if self.interrupted:
            return

        self.day += 1

        # 按照标准12人局顺序：守卫 → 狼人 → 预言家 → 女巫 → 白痴
        self.night_phase_guard()
        self.night_phase_wolf()
        self.night_phase_seer()
        self.night_phase_witch()
        self.night_phase_idiot()

        # 处理夜晚死亡
        self._process_night_deaths()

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

请根据你的角色和当前局势进行发言（简短，2-3句话）。"""

            print(f"\n{'─'*60}")
            print(f"💬 玩家{player_id}（{role}）发言：")
            print(f"{'─'*60}")

            import io
            from contextlib import redirect_stdout

            captured_output = io.StringIO()
            try:
                with redirect_stdout(captured_output):
                    agent.print_response(prompt, stream=True)
            except (KeyboardInterrupt, SystemExit):
                print("\n⚠️  发言阶段被中断")
                self.interrupted = True
                break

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

            if not self.players[player_id]["can_vote"]:
                # 白痴揭示身份后不能投票
                continue

            role = self.players[player_id]["role"]
            agent = self.players[player_id]["agent"]

            # 设置当前投票者
            self.current_voter = player_id

            prompt = f"""现在是第{self.day}天投票阶段，你是玩家{player_id}（{role}）。

其他玩家的发言总结：
{speeches_summary}

存活的玩家有：{self.get_alive_players_str()}

请根据其他玩家的发言，使用vote工具选择你要投票的玩家。"""

            print(f"\n{'─'*60}")
            print(f"🗳️  玩家{player_id}（{role}）投票：")
            print(f"{'─'*60}")

            try:
                agent.print_response(prompt, stream=True)
            except (KeyboardInterrupt, SystemExit):
                print("\n⚠️  投票阶段被中断")
                self.interrupted = True
                break

        # 统计投票并淘汰玩家
        if not self.interrupted:
            self._eliminate_player()

        return self.votes

    def _eliminate_player(self):
        """根据投票结果淘汰玩家（处理白痴技能）"""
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

        # 处理淘汰（考虑白痴技能）
        if len(candidates) == 1:
            eliminated = candidates[0]
            role = self.players[eliminated]["role"]

            if role == "白痴" and not self.idiot_revealed:
                # 白痴首次被投票，揭示身份
                print(f"\n🃏 玩家{eliminated}是白痴！揭示身份后免于死亡，但失去投票权")
                self.players[eliminated]["can_vote"] = False
                self.idiot_revealed = True
                print(f"{'─'*60}")
            else:
                # 正常淘汰
                self.players[eliminated]["alive"] = False
                print(f"\n☠️  玩家{eliminated}（{role}）被投票处决")
                print(f"{'─'*60}")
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
        alive_villagers = [pid for pid in alive_players if self.players[pid]["role"] in ["村民", "预言家", "女巫", "守卫", "白痴"]]

        if not alive_wolves:
            return True, "好人阵营"
        if len(alive_wolves) >= len(alive_villagers):
            return True, "狼人阵营"

        return False, None

    def start_game(self, max_days=15):
        """开始游戏

        Args:
            max_days: 最大游戏天数，防止无限循环
        """
        print("\n")
        print("="*60)
        print("🐺 十二人局狼人杀游戏开始！")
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
    game = TwelvePlayerGameController()
    game.start_game()
