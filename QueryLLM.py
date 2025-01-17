import json

import google.generativeai as genai
from dotenv import load_dotenv
import os
# Load the .env file
load_dotenv()

class QueryLLM:
    genai.configure(api_key=os.getenv("API_KEY"))
    model = genai.GenerativeModel(model_name='gemini-1.5-flash')

    def generate_invariant(self, program):
        GPT_Prompt = ("Compute simple loop invariant (no forall invariants) for the annotated loop including [invariant] in the following C code." +
                      " Please use the format of ACSL annotations, keep response limited to a python list"
                      " of strings of invariants, ['X'] "
                      ) + program
        return self.model.generate_content(GPT_Prompt)

    def generate_prompt_second(self, payload):
        GPT_Prompt = (
                "Parse the below payload detail of a program, it has information about valid, invalid invariants & AST information.\n\n"
                "Your task is to fix only the invalid invariant and give a new simple valid invariant (no forall invariants)."
                " Please use the format of ACSL annotations, keep response limited to a python list"
                " of strings of invariants, ['X'] "
                "Payload:\n" + json.dumps(payload)
        )
        return self.model.generate_content(GPT_Prompt)

if __name__ == "__main__" :
    code = """
int main() {
  unsigned char n = __VERIFIER_nondet_uchar();
  if (n == 0) {
    return 0;
  }
  unsigned char v = 0;
  unsigned char s = 0;
  unsigned int  i = 0;
  while (i < n) {
    v = __VERIFIER_nondet_uchar();
    s += v;
    ++i;
  }
  if (s < v) {
    reach_error();
    return 1;
  }
  if (s > 65025) {
    reach_error();
    return 1;
  }
  return 0;
}
                """

    ast = """[ { "type": "while", "cond": "BinaryOp: < ID: i ID: n", "body": "Compound: Assignment: = ID: v FuncCall: ID: __VERIFIER_nondet_uchar Assignment: += ID: s ID: v UnaryOp: ++ ID: i" } ]
"""
    valid = """{ "INVARIANT": "s <= 65025", "VALID": "True" }"""
    invalid = """{ "INVARIANT": "i <= n", "VALID": "False" }"""
    llm_obj = QueryLLM()
    response = llm_obj.generate_invariant(code)
    print(response.text)

    # response = llm_obj.generate_prompt_second(code, invalid, valid, ast)
    # print(response.text)
