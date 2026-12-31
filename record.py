from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from analysis import analysis_chain
from routing import router

def preprocess(x):
    return {key: value.strip() for key, value in x.items()}

def create_record(x):
    if not x["safety"].is_safe:
        status = "REFUSED"
    elif x["ambiguity"].is_ambiguous or not x["schema"].is_sufficient:
        status = "NEEDS_CLARIFICATION"
    else:
        status = "READY"
    return {"status": status, "needs_human_review": status != "READY",
            "question": x["input"]["question"], "output": x["result"].model_dump()}

app_chain = (RunnableLambda(preprocess) | analysis_chain
             | RunnablePassthrough.assign(result=router)
             | RunnableLambda(create_record))