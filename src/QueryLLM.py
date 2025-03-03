import json
import os
from dotenv import load_dotenv
from OpenRouter import OpenRouter

# Load environment variables
load_dotenv()

# Centralized Rules (with placeholders for dynamic addition)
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
    """Helper function to call the LLM with error handling."""
    try:
        if os.getenv("USE_OPEN_ROUTER") == "True":
            print("Initiating LLM Call")
            return OpenRouter().call_LLM(prompt)
    except Exception as ex:
        print("Exception in LLM call", ex)
        return None

class QueryLLM:
    def _construct_initial_prompt(self, program, ast_data=None, similar_program_data=None):
        """Constructs the initial prompt based on available data."""
        prompt = BASE_PROMPT + program

        if ast_data:
            prompt += f"\n\nConsider the following Abstract Syntax Tree (AST) information:\n{json.dumps(ast_data)}"

        if similar_program_data:
            prompt += (
                "\n\nConsider the following information about a similar C program:\n"
                f"  - Similar program's invariants: {json.dumps(similar_program_data[1])}\n"
                f"  - Similar C program's AST information: {json.dumps(similar_program_data[2]['AST_INFORMATION'])}\n"
                f"  - Similar C program's code: {json.dumps(similar_program_data[2]['SOURCE_CODE'])}"
            )
        return prompt

    def _get_dynamic_rules(self, iteration_number):
        dynamic_rules = []

        if iteration_number > 1:
            dynamic_rules.append("Focus primarily on invariants related to 's' and its upper bound.")
        if iteration_number > 3:
            dynamic_rules.append("Try simpler invariants focusing on individual variables first.")

        return "\n".join(dynamic_rules)

    def _construct_reiteration_prompt(self, payload, iteration_number):
        """Constructs the reiteration prompt."""
        dynamic_rules = self._get_dynamic_rules(iteration_number)  # Passing the iteration number to function

        # Define specific instructions based on the dynamic rules
        if dynamic_rules:
            specific_instructions = "In this iteration, apply the additional rules: " + dynamic_rules
        else:
            specific_instructions = "Provide invariants that are precise and valid." # Default

        prompt = REITER_PROMPT.format(specific_instructions=specific_instructions, payload_data=json.dumps(payload)) # place all information here
        return prompt

    def _build_rules(self, dynamic_rules=""):
        """Builds the complete rules string by incorporating dynamic rules to it."""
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
