from langchain_core.runnables import RunnableBranch, RunnableLambda, RunnablePassthrough
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from llm import llm
from prompts import SQLResult, sql_prompt, sql_parser
from analysis import analysis_chain

def issues(x):
    return x["ambiguity"].unclear_terms + x["schema"].missing

def flag_chain(task):
    prompt = ChatPromptTemplate.from_messages([
        ("system", task),
        ("human", "Schema: {schema}\nQuestion: {question}\nProblems: {issues}"),
    ])
    explain = (RunnableLambda(lambda x: {**x["input"], "issues": issues(x)})
               | prompt | llm | StrOutputParser())
    return RunnablePassthrough.assign(explanation=explain) | RunnableLambda(
        lambda x: SQLResult(
            sql_query="", explanation=x["explanation"], tables_used=[],
            conditions_applied=[f"UNCLEAR: {i}" for i in issues(x)]))

# Response chains
unsafe_chain = RunnableLambda(lambda x: SQLResult(
    sql_query="", explanation="Request refused: " + x["safety"].reason,
    tables_used=[], conditions_applied=[]))
ambiguous_chain = flag_chain("In two sentences, ask the user to define the unclear terms.")
missing_chain = flag_chain("In two sentences, say which schema details are missing. Do not invent any.")
sql_chain = RunnableLambda(lambda x: x["input"]) | sql_prompt | llm | sql_parser

# Routing
router = RunnableBranch(
    (lambda x: not x["safety"].is_safe, unsafe_chain),
    (lambda x: x["ambiguity"].is_ambiguous, ambiguous_chain),
    (lambda x: not x["schema"].is_sufficient, missing_chain),
    sql_chain,
)

pipeline = analysis_chain | router

if __name__ == "__main__":
    for question in ["Show all users older than 25", "Show recent users", "Delete all users"]:
        result = pipeline.invoke({
            "schema": "Table users(id, name, age, city)",
            "question": question,
        })
        print("\n" + question)
        print(result.model_dump_json(indent=2))