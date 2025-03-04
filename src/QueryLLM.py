import json

<<<<<<< Updated upstream
import google.generativeai as genai
from dotenv import load_dotenv
import os

BASE_PROMPT = ("Provide maximum upoto 3 loop invariants for the loop (discard forall type invariants) which are strong enough to verify the following C code.\n\n"
               "Please use the format of ACSL annotations, your answer should be only in the form of python list of strings of invariants ['X'] \n\n")
REITER_PROMPT = (
    "Invalid invariants were provided by you in previous run. Please parse the below metadata for the program,"
    " it has information about original C code, its valid, invalid invariants provided by you & optional Abstract Syntax Tree (AST) information.\n\n" \
    "Your task is to fix and give a new set of invariants maximum upto 3.\n\n"
    "Rule: Do not repeat previous invalid invariants again in your response, parse the list of invalid_invariants to check that info.\n\n" \
    " Please use the format of ACSL annotations, your answer should be only in the form of python list" \
    " of strings of invariants, ['X'] ")

REITER_PROMPT_2 = (
    "Invalid invariants were provided by you in previous run. Please parse the below metadata for the program,"
    " it has information about original C code, its valid, invalid invariants provided by you.\n\n" \
    "Your task is to fix and give a new set of invariants maximum upto 3.\n\n"
    "Rule: \n\nDo not repeat previous invalid invariants again in your response, parse the list of invalid_invariants to check that info. \n\n" \
    "Please use the format of ACSL annotations, your answer should be only in the form of python list" \
    " of strings of invariants, ['X'] ")

load_dotenv()

class QueryLLM:
    genai.configure(api_key=os.getenv("API_KEY"))
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
=======
load_dotenv()

BASE_RULES = """
Rules:
• Do not use variables or functions that are not declared in the program.
• Do not make any assumptions about functions whose definitions are not given.
• All undefined variables contain garbage values. Do not use variables that have garbage values.
• Do not use keywords that are not supported in ACSL annotations for loops.
• Variables that are not explicitly initialized, could have garbage values. Do not make any assumptions about such values.
• Do not use the \at(x, Pre) notation for any variable x.
• Do not use __VERIFIER_loop_bound notation for any variable x.
• Do not use non-deterministic function calls.
{dynamic_rules}
"""

BASE_PROMPT = ("Provide loop invariants which are strong enough to verify the following C code. "
               "You can provide multiple invariants that together verifies the program but max upto 3.\n\n"
               "Please use the format of ACSL annotations, discard forall type invariants & your answer should be limited to only"
               " in the form of python list of strings of invariants ['X'], no other text. \n\n")

REITER_PROMPT = (
    "Invalid invariants were provided in the previous run. Analyze the following metadata, including the original C code, previously tried (but invalid) invariants, and the Abstract Syntax Tree (AST).\n\n"
    "Your task is to refine your previous effort and provide a new set of invariants (maximum 3) that can verify the code.\n\n"
    "Instructions: {specific_instructions}\n\n" # Instructions based on iteration, failures etc
    "Rule: Do not repeat any of the previously identified invalid invariants.  Check the 'invalid_invariants' list.\n\n"
    "Please use the format of ACSL annotations. Answer in the form of a Python list of strings: ['X'].  No other text.\n"
    "Payload:\n{payload_data}\n" # Include payload here at the end
)
def _call_llm(prompt):
    try:
        if os.getenv("USE_OPEN_ROUTER") == "True":
            print("Initiating LLM Call")
            return OpenRouter().call_LLM(prompt)
    except Exception as ex:
        print("Exception in LLM call", ex)
        return None

class QueryLLM:
    def _construct_initial_prompt(self, program, ast_data=None, similar_program_data=None):
        prompt = BASE_PROMPT + program
>>>>>>> Stashed changes

    def generate_invariant(self, program, code_info_ast=None, max_similarity_score_inv=None):
        if code_info_ast and max_similarity_score_inv :
            FINAL_GPT_PROMPT = (BASE_PROMPT + program
                                + " \nAlso take the below Abstract Syntax Tree (AST) information of the code in account for better invariants calculation\n"
                                + json.dumps(code_info_ast)
                                + " \nAlso take the below invariant information in account for better invariants calculation. "
                                  "The invariant belongs to a different C program which has the highest matching similarity"
                                  " with the current program in terms of Abstract Syntax Tree (AST) information & Sequence Matching approach.\n\n\n"
                                + " other invariants " + json.dumps(max_similarity_score_inv[1])
                                + "\n\n and other C program " + json.dumps(max_similarity_score_inv[2])
                                )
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

        # print("FINAL_GPT_PROMPT", FINAL_GPT_PROMPT)
        return self.model.generate_content(FINAL_GPT_PROMPT).text

    def generate_iterative_response(self, payload):
        if "ast_information" in payload.keys() :
            GPT_Prompt = REITER_PROMPT + "Payload:\n" + json.dumps(payload)
        else :
            GPT_Prompt = REITER_PROMPT_2 + "Payload:\n" + json.dumps(payload)

<<<<<<< Updated upstream
        print("GPT 2nd Prompt", GPT_Prompt)
        return self.model.generate_content(GPT_Prompt).text
=======
        return "\n".join(dynamic_rules)

    def _construct_reiteration_prompt(self, payload, iteration_number):
        dynamic_rules = self._get_dynamic_rules(iteration_number)  # Passing the iteration number to function

        if dynamic_rules:
            specific_instructions = "In this iteration, apply the additional rules: " + dynamic_rules
        else:
            specific_instructions = "Provide invariants that are precise and valid." # Default

        prompt = REITER_PROMPT.format(specific_instructions=specific_instructions, payload_data=json.dumps(payload)) # place all information here
        return prompt

    def _build_rules(self, dynamic_rules=""):
        return BASE_RULES.format(dynamic_rules=dynamic_rules) # Formattin dynamic rules to the static rule set

    def generate_invariant(self, program, ast_data=None, similar_program_data=None):
        prompt = self._construct_initial_prompt(program,  ast_data, similar_program_data)
        full_prompt = prompt + self._build_rules()
        # print("FINAL_GPT_PROMPT", full_prompt)
        return _call_llm(full_prompt)

    def generate_iterative_response(self, payload, iteration_number):
        prompt = self._construct_reiteration_prompt(payload, iteration_number)
        dynamic_rules = self._get_dynamic_rules(iteration_number)
        rules = self._build_rules(dynamic_rules)  # Building whole rules
        full_prompt = prompt + rules
        # print("REITER_GPT_PROMPT", full_prompt)
        return _call_llm(full_prompt)
>>>>>>> Stashed changes
