from agno.tools.toolkit import Toolkit


class GuardTool(Toolkit):
    """守卫保护工具"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="guard_tool",
            tools=[self.guard],
        )
        self.game_controller = game_controller
        self.guard_used_this_night = False  # 标记今晚是否已使用过守卫工具

    def guard(self, target_player: int) -> str:
        """
        守卫使用此工具来保护一名玩家（每晚只能使用一次）

        Args:
            target_player (int): 要保护的玩家编号（1-12）

        Returns:
            str: 保护结果
        """
        # 检查今晚是否已经使用过工具
        if self.guard_used_this_night:
            return "⚠️ 你今晚已经使用过guard工具了，每个夜晚只能守护一名玩家。请等待下一个阶段。"

        if self.game_controller:
            # 检查目标玩家是否存活
            if not self.game_controller.players[target_player]["alive"]:
                return f"⚠️ 玩家{target_player}已经死亡，请选择存活的玩家"

            # 检查是否已经保护过该玩家
            if hasattr(self.game_controller, 'guard_history'):
                if target_player in self.game_controller.guard_history:
                    return f"⚠️ 玩家{target_player}在本游戏中已经被守护过，每个玩家只能被守护一次，请选择其他玩家"

            # 检查是否连续保护同一人
            if hasattr(self.game_controller, 'guard_last_protected'):
                if target_player == self.game_controller.guard_last_protected:
                    return f"⚠️ 不能连续两晚保护玩家{target_player}，请选择其他玩家"

            # 先标记工具已使用
            self.guard_used_this_night = True

            # 记录守卫的保护目标（所有验证通过后才设置）
            self.game_controller.guard_protected_target = target_player

            result = f"✅ 守卫工具已使用：今晚选择保护玩家 {target_player}，该玩家免疫狼人击杀。\n\n" \
                     f"⏹️ 守卫阶段已完成，请等待进入下一个游戏阶段。"

            return result
        return f"守卫选择保护玩家 {target_player}"

    def reset_nightly_flag(self):
        """重置每晚的使用标志（在新的一晚开始时调用）"""
        self.guard_used_this_night = False
