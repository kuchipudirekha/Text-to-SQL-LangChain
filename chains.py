from llm import llm
from prompts import (
    schema_prompt, schema_parser,
    ambiguity_prompt, ambiguity_parser,
    safety_prompt, safety_parser,
)

schema_chain = schema_prompt | llm | schema_parser
ambiguity_chain = ambiguity_prompt | llm | ambiguity_parser
safety_chain = safety_prompt | llm | safety_parser

if __name__ == "__main__":
    data = {
        "schema": "Table users(id, name, age, city)",
        "question": "Show recent users",
    }
    print(schema_chain.invoke(data))
    print(ambiguity_chain.invoke(data))
    print(safety_chain.invoke(data))