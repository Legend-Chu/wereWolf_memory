import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agno.db.sqlite import SqliteDb

from tools.guard import GuardTool
from tools.vote import VoteTool

load_dotenv()


def get_model_config():
    """从环境变量获取模型配置，如果未设置则使用默认值"""
    model_id = os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID"))
    api_key = os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY"))
    base_url = os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL"))
    return model_id, api_key, base_url


def create_Guard(game_controller=None):
    model_id, api_key, base_url = get_model_config()

    tools = [GuardTool(game_controller), VoteTool(game_controller)]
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
        instructions="""你是守卫，每晚可以保护一名玩家免受狼人击杀。

⚠️ 重要规则：
1. 每晚你必须且只能使用一次guard工具选择一名玩家进行保护
2. 每个玩家在整个游戏中只能被守护一次，已被守护的玩家不能再次被守护
3. 不能连续两晚保护同一个人
4. 可以保护自己
5. 被保护的玩家如果当晚被狼人击杀，则不会死亡
6. 在发言阶段要谨慎隐藏你的身份，不要过早暴露
7. 白天投票时也要使用vote工具参与投票

你的目标是保护好人阵营，特别是预言家等重要角色。""",
    )
    return agent


guard = create_Guard()

if __name__ == "__main__":
    guard.cli_app(stream=True)
