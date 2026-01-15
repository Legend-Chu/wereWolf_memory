from agno.tools.toolkit import Toolkit


class VerifyTool(Toolkit):
    """预言家验人工具"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="verify_tool",
            tools=[self.verify],
        )
        self.game_controller = game_controller

    def verify(self, target_player: int) -> str:
        """
        预言家使用此工具来验证一名玩家的身份

        Args:
            target_player (int): 要验证的玩家编号（1-6）

        Returns:
            str: 验证结果（该玩家是好人或坏人）
        """
        if self.game_controller:
            player_role = self.game_controller.players[target_player]["role"]
            is_wolf = player_role == "狼人"
            result = "坏人（狼人）" if is_wolf else "好人"
            return f"玩家 {target_player} 的身份是：{result}"
        return f"预言家验证了玩家 {target_player}"
