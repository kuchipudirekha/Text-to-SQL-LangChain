from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

llm = init_chat_model("gemini-3.5-flash-lite", model_provider="google_genai")

if __name__ == "__main__":
    print(llm.invoke("Reply with only the word: ready").text)