from agno.tools.toolkit import Toolkit


class SaveTool(Toolkit):
    """女巫解药工具"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="save_tool",
            tools=[self.save],
        )
        self.game_controller = game_controller

    def save(self, target_player: int) -> str:
        """
        女巫使用此工具来使用解药救活一名玩家

        Args:
            target_player (int): 要救活的玩家编号（1-6）

        Returns:
            str: 使用解药的结果
        """
        if self.game_controller:
            if self.game_controller.witch_antidote > 0:
                # 检查是否救对了被杀的人
                if target_player == self.game_controller.wolf_kill_target:
                    self.game_controller.wolf_kill_target = None  # 救活，取消狼人的击杀
                    self.game_controller.witch_antidote -= 1
                    return f"女巫使用解药救活了玩家 {target_player}，今晚无人死亡"
                else:
                    return f"女巫对玩家 {target_player} 使用了解药，但今晚被杀的是玩家 {self.game_controller.wolf_kill_target}，解药无效"
            else:
                return "女巫的解药已经用完了"
        return f"女巫使用解药救活了玩家 {target_player}"
