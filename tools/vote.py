from agno.tools.toolkit import Toolkit


class VoteTool(Toolkit):
    """投票工具"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="vote_tool",
            tools=[self.vote],
        )
        self.game_controller = game_controller

    def vote(self, target_player: int) -> str:
        """
        玩家使用此工具来投票给一名玩家

        Args:
            target_player (int): 要投票给的玩家编号（1-6）

        Returns:
            str: 投票结果
        """
        # 记录投票到 game_controller
        if self.game_controller:
            # 获取当前投票的玩家ID（通过agent的会话信息）
            # 这里使用一个简化的方式：在投票前设置当前投票者
            current_voter = getattr(self.game_controller, 'current_voter', None)
            if current_voter is not None:
                self.game_controller.votes[current_voter] = target_player
                return f"玩家{current_voter}投票给玩家 {target_player}"

        return f"投票给玩家 {target_player}"
