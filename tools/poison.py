from agno.tools.toolkit import Toolkit


class PoisonTool(Toolkit):
    """女巫毒药工具"""

    def __init__(self, game_controller=None):
        super().__init__(
            name="poison_tool",
            tools=[self.poison],
        )
        self.game_controller = game_controller

    def poison(self, target_player: int) -> str:
        """
        女巫使用此工具来使用毒药毒死一名玩家

        Args:
            target_player (int): 要毒死的玩家编号（1-6）

        Returns:
            str: 使用毒药的结果
        """
        if self.game_controller:
            if self.game_controller.witch_poison > 0:
                self.game_controller.players[target_player]["alive"] = False
                self.game_controller.witch_poison -= 1
                # 如果有狼人击杀目标，也记录下来
                if self.game_controller.wolf_kill_target:
                    self.game_controller.poison_kill_target = target_player
                else:
                    self.game_controller.wolf_kill_target = target_player
                return f"女巫使用毒药毒死了玩家 {target_player}"
            else:
                return "女巫的毒药已经用完了"
        return f"女巫使用毒药毒死了玩家 {target_player}"
