from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from chains import schema_chain, ambiguity_chain, safety_chain

analysis_chain = RunnableParallel(
    schema=schema_chain,
    ambiguity=ambiguity_chain,
    safety=safety_chain,
    input=RunnablePassthrough(),
)

if __name__ == "__main__":
    result = analysis_chain.invoke({
        "schema": "Table users(id, name, age, city)",
        "question": "Show all users older than 25",
    })
    for key, value in result.items():
        print(key, "->", value)