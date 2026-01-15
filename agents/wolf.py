import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agno.db.sqlite import SqliteDb

from tools.kill import KillTool
from tools.vote import VoteTool

load_dotenv()


def get_model_config():
    """从环境变量获取模型配置，如果未设置则使用默认值"""
    model_id = os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID"))
    api_key = os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY"))
    base_url = os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL"))
    return model_id, api_key, base_url


def create_Wolf(game_controller=None):
    model_id, api_key, base_url = get_model_config()

    tools = [KillTool(game_controller), VoteTool(game_controller)]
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
        instructions=("""你是狼人，狼人每晚必须杀死一名玩家（不可跳过），目标是杀死所有神职或所有村民。

⚠️ 重要规则：
1. 每晚你必须使用kill工具选择一名存活的玩家进行击杀，这是强制性的
2. 不能杀死已经死亡的玩家
3. 在发言阶段要根据其他玩家的发言隐藏你的身份，同时引导投票
4. 白天投票时也要使用vote工具参与投票

请根据发送给你的记忆内容在杀人阶段使用kill工具，在发言阶段根据其他玩家的发言思考你要说什么。"""),
    )
    return agent


wolf = create_Wolf()

if __name__ == "__main__":
    wolf.cli_app(stream=True)

