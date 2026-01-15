from agno.tools.toolkit import Toolkit


class KillTool(Toolkit):
    """狼人杀人工具"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="kill_tool",
            tools=[self.kill],
        )
        self.game_controller = game_controller

    def kill(self, target_player: int) -> str:
        """
        狼人使用此工具来杀死一名玩家（必须使用，不可跳过）

        Args:
            target_player (int): 要杀死的玩家编号（1-6）

        Returns:
            str: 杀人结果
        """
        if self.game_controller:
            # 验证目标是否为存活的玩家
            if not self.game_controller.players[target_player]["alive"]:
                return f"玩家{target_player}已经死亡，请选择存活的玩家"

            # 记录狼人的杀人目标，但暂时不执行淘汰
            # 需要等到女巫行动后才能确定是否被救
            self.game_controller.wolf_kill_target = target_player
            return f"✓ 狼人今晚选择杀死玩家 {target_player}"
        return f"狼人选择杀死玩家 {target_player}"
