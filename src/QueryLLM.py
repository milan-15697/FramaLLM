import json

import google.generativeai as genai
from dotenv import load_dotenv
import os

RULES = """\n\nRules:
• **Do not use variables or functions that are not declared in the program.**
• **Do not make any assumptions about functions whose definitions are not given.**
• **All undefined variables contain garbage values. Do not use variables that have garbage
values.**
• **Do not use keywords that are not supported in ACSL annotations for loops.**
• **Variables that are not explicitly initialized, could have garbage values. Do not make
any assumptions about such values.**
• **Do not use the \at(x, Pre) notation for any variable x.**
• **Do not use __VERIFIER_loop_bound notation for any variable x.**
• **Do not use non-deterministic function calls.**"""


BASE_PROMPT = ("Provide loop invariant which is strong enough to verify the following C code. "
               "You can provide multiple invariants that together verifies the program but max upto 3.\n\n"
               "Please use the format of ACSL annotations, discard forall type invariants & your answer should be limited to only"
               " in the form of python list of strings of invariants ['X'], no other text. \n\n")
REITER_PROMPT = (
    "Invalid invariants were provided by you in previous run. Please parse the below metadata for the program,"
    " it has information about original C code, its valid, invalid invariants provided by you & optional Abstract Syntax Tree (AST) information.\n\n" \
    "Your task is to fix and give a new set of invariants maximum upto 3.\n\n"
    "Rule: Do not repeat previous invalid invariants again in your response, parse the list of invalid_invariants to check that info.\n\n" \
    " Please use the format of ACSL annotations, your answer should be only in the form of python list" \
    " of strings of invariants, ['X'], no other text. ")

REITER_PROMPT_2 = (
    "Invalid invariants were provided by you in previous run. Please parse the below metadata for the program,"
    " it has information about original C code, its valid, invalid invariants provided by you.\n\n" \
    "Your task is to fix and give a new set of invariants maximum upto 3.\n\n"
    "Rule: \n\nDo not repeat previous invalid invariants again in your response, parse the list of invalid_invariants to check that info. \n\n" \
    "Please use the format of ACSL annotations, your answer should be only in the form of python list" \
    " of strings of invariants, ['X'], no other text. ")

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
                                + "Similar program's invariants:" + json.dumps(max_similarity_score_inv[1])
                                + "\n\nSimilar C program's AST information \n" + json.dumps(max_similarity_score_inv[2]["AST_INFORMATION"])
                                + "\n\nSimilar C program's code \n" + json.dumps(max_similarity_score_inv[2]["SOURCE_CODE"])
                                )

            # {"VALID_COUNT": "3",
            #  "AST_INFORMATION": "[{\"type\": \"while\", \"cond\": \"BinaryOp: <\\n  ID: x\\n  "
            #                     "Constant: int, 20\", \"body\": \"Compound: \\n  Assignment: +=\\n    ID: x\\n    Constant: int, 2\"}]",
            #  "FILE_REFERENCE": "sv-benchmarks-cleaned/loop-invariants/odd-mut-1.c",
            #  "UUID": "b3131388-af9e-4881-89d0-960d796526b3", "TOTAL_INVARIANTS": "3", "INVALID_COUNT": "0",
            #  "SOURCE_CODE": "#include <stdlib.h>\n#define assume(e) if(!(e)) exit(-1);\nextern int"
            #                 " unknown_int(void);\n\nint main(void) {\n  unsigned int x = 0;\n  while (x < 20) {\n    "
            #                 "x += 2;\n  }\n  {;\n//@ assert(!(x % 2));\n}\n\n  return 0;\n}\n"}

        elif code_info_ast :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                          + " \n\n Also consider the below Abstract Syntax Tree (AST) information of the code in "
                            "consideration for better invariants calculation\n\n"
                          + json.dumps(code_info_ast))

        elif max_similarity_score_inv :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                          + " \nAlso take the below invariant information in account for better invariants calculation. "
                              "The invariant belongs to a different C program which has the highest matching similarity"
                              " with the current program in terms of Abstract Syntax Tree (AST) information & Sequence Matching approach."
                            "You will find second program and its AST information along with invariants.\n\n"
                          + json.dumps(max_similarity_score_inv))
        else :
            FINAL_GPT_PROMPT = BASE_PROMPT + program

        print("FINAL_GPT_PROMPT", FINAL_GPT_PROMPT + RULES)
        FINAL_GPT_PROMPT = FINAL_GPT_PROMPT + RULES

        try:
            return self.model.generate_content(FINAL_GPT_PROMPT)
        except Exception as ex:
            print("Exception in LLM call", ex)
            return None

    def generate_iterative_response(self, payload):
        if "ast_information" in payload.keys() :
            GPT_Prompt = REITER_PROMPT + "Payload:\n" + json.dumps(payload)
        else :
            GPT_Prompt = REITER_PROMPT_2 + "Payload:\n" + json.dumps(payload)

        # print("GPT 2nd Prompt", GPT_Prompt)
        return self.model.generate_content(GPT_Prompt).text
