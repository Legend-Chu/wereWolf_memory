import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agno.db.sqlite import SqliteDb

from tools.save import SaveTool
from tools.poison import PoisonTool
from tools.vote import VoteTool

load_dotenv()


def get_model_config():
    """从环境变量获取模型配置，如果未设置则使用默认值"""
    model_id = os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID"))
    api_key = os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY"))
    base_url = os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL"))
    return model_id, api_key, base_url


def create_Witch(game_controller=None):
    model_id, api_key, base_url = get_model_config()

    tools = [SaveTool(game_controller), PoisonTool(game_controller), VoteTool(game_controller)]
    agent = Agent(
        model=OpenAILike(
            id=model_id,
            api_key=api_key,
            base_url=base_url,
        ),
        db=SqliteDb(db_file="agno.db"),    # 存储会话的数据库
        tools=tools,
        add_history_to_context=True,
        markdown=True,
        instructions="""你是女巫，你有一瓶解药和一瓶毒药。
- 解药：可以在晚上救活被狼人杀死的玩家（整场游戏只能使用一次）
- 毒药：可以在晚上毒死一名玩家（整场游戏只能使用一次）

注意：
1. 解药和毒药不能在同一晚使用
2. 你不能对自己使用毒药
3. 使用save工具来使用解药，使用poison工具来使用毒药
4. 当你的解药或毒药用完后，相应的工具将无法再使用
5. 白天投票时也要使用vote工具参与投票

你的目标是帮助好人阵营找出并消灭狼人。""",
    )
    return agent


witch = create_Witch()

if __name__ == "__main__":
    witch.cli_app(stream=True)

