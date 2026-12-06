from run_agent import AIAgent
from dotenv import load_dotenv
load_dotenv()

agent = AIAgent(
    model="deepseek/deepseek-v4.1-flash-1017",
    quiet_mode=True,
)
response = agent.chat("Generate me a comprehensive guide about how to use hermes agent inside python script, also i need it to edit some files?")
print(response)