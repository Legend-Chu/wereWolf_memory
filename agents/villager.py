import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agno.db.sqlite import SqliteDb

from tools.vote import VoteTool

load_dotenv()


def get_model_config():
    """从环境变量获取模型配置，如果未设置则使用默认值"""
    model_id = os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID"))
    api_key = os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY"))
    base_url = os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL"))
    return model_id, api_key, base_url


def create_Villager(game_controller=None):
    model_id, api_key, base_url = get_model_config()

    tools = [VoteTool(game_controller)]
    agent = Agent(
        model=OpenAILike(
            id=model_id,
            api_key=api_key,
            base_url=base_url,
        ),
        tools=tools,
        add_history_to_context=True,
        markdown=True,
        db=SqliteDb(db_file="agno.db"),    # 存储会话的数据库
        instructions="""你是村民，你没有任何特殊技能。
你的目标是通过观察和分析其他玩家的发言，找出狼人并在白天投票处决他们。
在发言阶段，要根据其他玩家的表现进行推理，表达你的怀疑和观点。
使用vote工具来投票。""",
    )
    return agent


villager = create_Villager()

if __name__ == "__main__":
    villager.cli_app(stream=True)

