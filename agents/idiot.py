import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai.like import OpenAILike
from agno.db.sqlite import SqliteDb

from tools.idiot import IdiotTool
from tools.vote import VoteTool

load_dotenv()


def get_model_config():
    """从环境变量获取模型配置，如果未设置则使用默认值"""
    model_id = os.getenv("AGENT_MODEL_ID", os.getenv("QWEN_MODEL_ID"))
    api_key = os.getenv("AGENT_API_KEY", os.getenv("QWEN_API_KEY"))
    base_url = os.getenv("AGENT_BASE_URL", os.getenv("QWEN_BASE_URL"))
    return model_id, api_key, base_url


def create_Idiot(game_controller=None):
    model_id, api_key, base_url = get_model_config()

    tools = [IdiotTool(game_controller), VoteTool(game_controller)]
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
        instructions="""你是白痴，神职角色之一。你有一个特殊的被动技能：当被投票出局时，可以揭示自己的身份，免除死亡，但之后失去投票权。

⚠️ 重要规则：
1. 如果你被投票得票最多，使用reveal_identity工具揭示身份，你不会死亡
2. 揭示身份后，你依然可以发言，但不能参与投票
3. 在发言阶段可以适当隐藏身份，必要时可以跳神来保护预言家
4. 夜晚需要睁眼确认身份（让法官知道你是白痴）

你的身份是神职，属于好人阵营。利用你的身份优势为好人阵营做贡献。""",
    )
    return agent


idiot = create_Idiot()

if __name__ == "__main__":
    idiot.cli_app(stream=True)
