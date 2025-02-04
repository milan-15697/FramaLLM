import json

import google.generativeai as genai
from dotenv import load_dotenv
import os

BASE_PROMPT = ("Compute advanced loop invariants for the annotated loop (discard forall type invariants) including in the following C code."
               "Please use the format of ACSL annotations, keep response limited to a python "
               "list of strings of invariants, ['X'] \n\n")

PROMPT_2 = (
    "Invalid invariants were provided by you in previous run. Please parse the below payload detail of a program,"
    " it has information about C code, its valid, invalid invariants provided by you & AST information.\n\n" \
    "Your task is to fix the invalid invariant and give a new simple valid invariant. "
    "Do not strictly repeat invalid invariants again, parse the list of invalid_invariants to check that info." \
    " Please use the format of ACSL annotations, keep response limited to a python list" \
    " of strings of invariants, ['X'] ")

load_dotenv()

class QueryLLM:
    genai.configure(api_key=os.getenv("API_KEY"))
    model = genai.GenerativeModel(model_name='gemini-2.0-flash-exp')

    def generate_invariant(self, program, code_info_ast=None, max_similarity_score_inv=None):
        if code_info_ast and max_similarity_score_inv :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                                + " \nAlso take the below AST information of the code in account for better invariants calculation\n"
                                + json.dumps(code_info_ast)
                                + " \nAlso take the below invariant information in account for better invariants calculation. "
                                  "The invariant belongs to a different C program which has the highest matching similarity"
                                  " with the current program in terms of AST information & Sequence Matching approach.\n"
                                + " other invariants " + json.dumps(max_similarity_score_inv[1])
                                + " and other C program " + json.dumps(max_similarity_score_inv[2])
                                )
        elif code_info_ast :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                          + " \n\n Also take the below AST information of the code in account for better invariants calculation\n"
                          + json.dumps(code_info_ast))

        elif max_similarity_score_inv :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                          + " \nAlso take the below invariant information in account for better invariants calculation. "
                              "The invariant belongs to a different C program which has the highest matching similarity"
                              " with the current program in terms of AST information & Sequence Matching approach."
                            "You will find second program and its AST information along with invariants.\n"
                          + json.dumps(max_similarity_score_inv))
        else :
            FINAL_GPT_PROMPT = BASE_PROMPT + program

        print("FINAL_GPT_PROMPT", FINAL_GPT_PROMPT)
        return self.model.generate_content(FINAL_GPT_PROMPT).text

    def generate_prompt_second(self, payload):
        GPT_Prompt = PROMPT_2 + "Payload:\n" + json.dumps(payload)
        print("GPT_Prompt", GPT_Prompt)
        return self.model.generate_content(GPT_Prompt).text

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
