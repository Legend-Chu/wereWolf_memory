from agno.tools.toolkit import Toolkit


class IdiotTool(Toolkit):
    """白痴身份工具（被动技能，用于揭示身份）"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="idiot_tool",
            tools=[self.reveal_identity],
        )
        self.game_controller = game_controller

    def reveal_identity(self) -> str:
        """
        白痴被投票时揭示自己的身份（被动技能，不会被淘汰）

        Returns:
            str: 揭示身份结果
        """
        if self.game_controller:
            return "✓ 你是白痴，揭示身份后本场游戏不会被投票淘汰，但失去投票权"
        return "你是白痴，揭示身份后不会被投票淘汰"
