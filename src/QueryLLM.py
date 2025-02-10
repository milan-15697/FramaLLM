import json

import google.generativeai as genai
from dotenv import load_dotenv
import os

BASE_PROMPT = ("Provide maximum upoto 3 loop invariants for the loop (discard forall type invariants) which are strong enough to verify the following C code."
               "Please use the format of ACSL annotations, your answer should be only in the form of python list of strings of invariants ['X'] \n\n")
REITER_PROMPT = (
    "Invalid invariants were provided by you in previous run. Please parse the below metadata for the program,"
    " it has information about original C code, its valid, invalid invariants provided by you & optional Abstract Syntax Tree (AST) information.\n\n" \
    "Your task is to fix and give a new set of invariants maximum upto 3."
    "Rule: Do not repeat previous invalid invariants again in your response, parse the list of invalid_invariants to check that info." \
    " Please use the format of ACSL annotations, your answer should be only in the form of python list" \
    " of strings of invariants, ['X'] ")

REITER_PROMPT_2 = (
    "Invalid invariants were provided by you in previous run. Please parse the below metadata for the program,"
    " it has information about original C code, its valid, invalid invariants provided by you.\n\n" \
    "Your task is to fix and give a new set of invariants maximum upto 3."
    "Rule: Do not repeat previous invalid invariants again in your response, parse the list of invalid_invariants to check that info." \
    " Please use the format of ACSL annotations, your answer should be only in the form of python list" \
    " of strings of invariants, ['X'] ")

load_dotenv()

class QueryLLM:
    genai.configure(api_key=os.getenv("API_KEY"))
    model = genai.GenerativeModel('gemini-2.0-flash-exp')

    def generate_invariant(self, program, code_info_ast=None, max_similarity_score_inv=None):
        if code_info_ast and max_similarity_score_inv :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                                + " \nAlso take the below Abstract Syntax Tree (AST) information of the code in account for better invariants calculation\n"
                                + json.dumps(code_info_ast)
                                + " \nAlso take the below invariant information in account for better invariants calculation. "
                                  "The invariant belongs to a different C program which has the highest matching similarity"
                                  " with the current program in terms of Abstract Syntax Tree (AST) information & Sequence Matching approach.\n"
                                + " other invariants " + json.dumps(max_similarity_score_inv[1])
                                + " and other C program " + json.dumps(max_similarity_score_inv[2])
                                )
        elif code_info_ast :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                          + " \n\n Also consider the below Abstract Syntax Tree (AST) information of the code in consideration for better invariants calculation\n"
                          + json.dumps(code_info_ast))

        elif max_similarity_score_inv :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                          + " \nAlso take the below invariant information in account for better invariants calculation. "
                              "The invariant belongs to a different C program which has the highest matching similarity"
                              " with the current program in terms of Abstract Syntax Tree (AST) information & Sequence Matching approach."
                            "You will find second program and its AST information along with invariants.\n"
                          + json.dumps(max_similarity_score_inv))
        else :
            FINAL_GPT_PROMPT = BASE_PROMPT + program

        # print("FINAL_GPT_PROMPT", FINAL_GPT_PROMPT)
        return self.model.generate_content(FINAL_GPT_PROMPT).text

    def generate_prompt_second(self, payload):
        if "ast_information" in payload.keys() :
            GPT_Prompt = REITER_PROMPT + "Payload:\n" + json.dumps(payload)
        else :
            GPT_Prompt = REITER_PROMPT_2 + "Payload:\n" + json.dumps(payload)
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
