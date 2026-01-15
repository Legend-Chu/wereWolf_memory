import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agno.db.sqlite import SqliteDb

from tools.verify import VerifyTool
from tools.vote import VoteTool

load_dotenv()


def get_model_config():
    """从环境变量获取模型配置，如果未设置则使用默认值"""
    model_id = os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID"))
    api_key = os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY"))
    base_url = os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL"))
    return model_id, api_key, base_url


def create_Seer(game_controller=None):
    model_id, api_key, base_url = get_model_config()

    tools = [VerifyTool(game_controller), VoteTool(game_controller)]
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
        instructions="""你是预言家，每晚可以验证一名玩家的身份（好人或坏人）。
你的目标是通过验证找出狼人，并在白天引导村民投票处决狼人。
在发言阶段，你可以选择性地透露你的验证结果，但要注意保护自己不被狼人发现。
使用verify工具来验证玩家身份，使用vote工具参与投票。""",
    )
    return agent


seer = create_Seer()

if __name__ == "__main__":
    seer.cli_app(stream=True)

