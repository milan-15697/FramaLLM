import ast
import os
import io, sys
import json
import textwrap
import re
import time
import uuid
from datetime import datetime
import argparse
import redis
from pycparser import c_parser, c_ast
from InMemoryCRUD import InMemoryCRUD
from QueryLLM import QueryLLM
from FramaCheck import FramaVerify
from CodeComparator import CodeComparator

FRAMA_PROVEN_RESPONSE = "100% of the logical properties reached have been proven"

class CodeAnalysis(c_ast.NodeVisitor):
    llm_response = None
    comparator_obj = CodeComparator()
    llm_obj = QueryLLM()
    db_obj = InMemoryCRUD()
    start_time = None
    end_time = None
    llm_start_time = None
    llm_end_time = None
    code_info_ast = None
    LLM_QUERY_COUNT = 0
    LLM_QUERY_MAX_LIMIT = 8

    def __init__(self):
        self.loops = []

    def visit_For(self, node):
        self.loops.append({
            "type": "for",
            "init": self._extract_code(node.init),
            "cond": self._extract_code(node.cond),
            "next": self._extract_code(node.next),
            "body": self._extract_code(node.stmt),
        })
        self.generic_visit(node)

    def visit_While(self, node):
        self.loops.append({
            "type": "while",
            "cond": self._extract_code(node.cond),
            "body": self._extract_code(node.stmt),
        })
        self.generic_visit(node)

    def _extract_code(self, node):
        if node is None:
            return "<None>"

        buf = io.StringIO()
        if isinstance(node, c_ast.Node):
            node.show(buf=buf)
            buf_contents = buf.getvalue().strip()
            return buf_contents
        return str(node)

    def clean_code(self, code):
        code = re.sub(r'//@\s*assert.*;', '', code, flags=re.MULTILINE)
        code = re.sub(r'^#.*$', '', code, flags=re.MULTILINE)
        code = re.sub(r'//.*$', '', code, flags=re.MULTILINE)
        return code

    def construct_ast_info(self, c_code):
        c_code = self.clean_code(c_code)
        self.loops.clear()
        parser = c_parser.CParser()
        try:
            ast = parser.parse(c_code)
        except Exception as ex:
            print("Not a valid C Program, please check syntax", ex)
            sys.exit()
        self.visit(ast)
        return self.loops

    def find_single_loop(self, code):
        patterns = {
            "for": r"(for\s*\(.*?\)\s*{)",
            "while": r"(while\s*\(.*?\)\s*{)",
            "do-while": r"(do\s*{.*?}\s*while\s*\(.*?\)\s*;)"
        }

        for loop_type, pattern in patterns.items():
            match = re.search(pattern, code, re.DOTALL)
            if match:
                return loop_type, match.group(), match.start(), match.end()

        raise ValueError("No loop found in the input code.")

    def modify_code_with_invariants(self, code, invariant_comment):
        loop_type, loop, start, end = self.find_single_loop(code)

        if "loop invariant" not in invariant_comment :
            invariant_comment = f"/*@ loop invariant {invariant_comment}; */\n"

        if loop_type == "do-while":
            modified_code = code[:start] + invariant_comment + code[start:]
        else:
            modified_code = code[:start] + invariant_comment + code[start:]

        return modified_code

    def invoke_storage(self, filename, code, frama_result):
<<<<<<< Updated upstream
        self.db_obj.store_code_data_in_memory(uuid.uuid4(), filename,
                                         code, self.code_info_ast, frama_result)
=======
        try:
            if self.llm_response is None:
                llm_response = SimpleNamespace(
                    usage_metadata=SimpleNamespace(
                        prompt_token_count=0,
                        candidates_token_count=0,
                        total_token_count=0
                    )
                )

                self.db_obj.store_code_data_in_memory(uuid.uuid4(), filename,
                                                      code, self.code_info_ast, frama_result,
                                                      llm_response.usage_metadata)
            else :
                if os.getenv("USE_OPEN_ROUTER") == "True":
                    llm_response = SimpleNamespace(
                        usage_metadata=SimpleNamespace(
                            prompt_token_count = self.llm_response.usage.prompt_tokens,
                            candidates_token_count = self.llm_response.usage.completion_tokens,
                            total_token_count = self.llm_response.usage.total_tokens
                        )
                    )
                    self.db_obj.store_code_data_in_memory(uuid.uuid4(), filename,
                                  code, self.code_info_ast, frama_result, llm_response.usage_metadata)

        except Except as ex:
            print("Exception while invoking memory storage", ex)
            pass
>>>>>>> Stashed changes

    def parse_invariants(self, response_text):
        try:
            response_text = response_text.strip()
            if response_text.startswith("```") and response_text.endswith("```"):
                response_text = response_text[10:-3].strip()

            sanitized_text = response_text.replace("'", '"').strip()

            if not (sanitized_text.startswith("[") and sanitized_text.endswith("]")):
                sanitized_text = f"[{sanitized_text}]"

            # print("SANITIZED: ", sanitized_text, type(sanitized_text))
            resp = ast.literal_eval(sanitized_text)

            if not isinstance(resp, list):
                raise ValueError("Parsed LLM response is not a list.")

            return resp
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")
            print(f"Original Response: {response_text}")
            return []

    def parse_multiple_programs_invoke_verifier(self, response, input_code):
        results = []
        frama_obj = FramaVerify()
        response = self.parse_invariants(response)

        print("0000 RESPONSE 00000 ", type(response))

<<<<<<< Updated upstream
        if (len(response)) == 0 :
=======
        if response is None or len(response) == 0 :
>>>>>>> Stashed changes
            print("No response from LLM, returning...")
            results.append({"invariant": "", "result": "", "validated": False})
            return results

        for invariant in response:
            try:
                modified_program = self.modify_code_with_invariants(input_code, invariant)
                # print("Modified program ", modified_program)
                analysis_output = frama_obj.execute_frama_c_analysis(modified_program)

                if analysis_output :
                    if FRAMA_PROVEN_RESPONSE in analysis_output:
                        results.append({"invariant": invariant, "result": analysis_output, "validated": True})
                    else:
                        results.append({"invariant": invariant, "result": analysis_output, "validated": False})
            except Exception as ex:
                print(f"An exception was caught while analysing via FramaC: {ex}")
                pass
        return results

    def call_LLM(self, code, comparator_response=None) :
        # print("Calling LLM ", self.code_info_ast, comparator_response)
        if args.bench :
            self.llm_start_time = time.time()

        if self.code_info_ast and comparator_response :
            response = self.llm_obj.generate_invariant(code, self.code_info_ast, comparator_response)
        elif self.code_info_ast :
            response = self.llm_obj.generate_invariant(code, self.code_info_ast)
        elif comparator_response :
            response = self.llm_obj.generate_invariant(code, None, comparator_response)
        else :
            response = self.llm_obj.generate_invariant(code)

        self.llm_response = response

        if args.bench:
            self.llm_end_time = time.time()
            print("Time taken by LLM ", self.llm_end_time - self.llm_start_time)

    def process_file(self, filename):
        if args.bench :
            self.start_time = time.time()

        with open(filename, "r") as f:
            code = f.read()
            print(f"File: {filename}")

            if args.ast or args.cache :
                self.code_info_ast = self.construct_ast_info(textwrap.dedent(code))
                print("code_info_serialized", self.code_info_ast)

            if args.ast and args.cache:
                if self.db_obj.is_file_processed(filename):
                    print(f"Skipping {filename} as it is already processed.")
                    return
                print(":::BASE + AST + CACHE MODE:::")
                comparator_response = self.comparator_obj.similarity_lookup_and_compare(self.code_info_ast, filename)
                print("comparator_response MAX SCORE \n", comparator_response)
                self.call_LLM(code, comparator_response)
            elif args.ast:
                print(":::BASE + AST MODE:::")
                self.call_LLM(code)
            elif args.cache:
                if self.db_obj.is_file_processed(filename):
                    print(f"Skipping {filename} as it is already processed.")
                    return
                print(":::BASE+ CACHE MODE:::")
                comparator_response = self.comparator_obj.similarity_lookup_and_compare(self.code_info_ast, filename)

                if comparator_response:
                    print("comparator_response \n", comparator_response)
                    self.call_LLM(code, None, comparator_response)
                else:
                    print("comparator_response is less than 0.8, initiating normal call \n", comparator_response)
                    self.call_LLM(code)
            else:
                print(":::BASE MODE:::")
                self.call_LLM(code)

            print("LLM Response ", self.llm_response)
            frama_result = self.parse_multiple_programs_invoke_verifier(self.llm_response, code)

<<<<<<< Updated upstream
            if frama_result and len(frama_result) > 0:
                if any(not res["validated"] for res in frama_result):
                    print("Some invariants failed; conjunction invalid, printing the results")
=======
            if os.getenv("USE_OPEN_ROUTER") == "True" :
                frama_result = self.parse_multiple_programs_invoke_verifier(self.llm_response.choices[0].message.content, code)
>>>>>>> Stashed changes

                    valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                    invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]

                    print("Valid Invariants: ", valid_invariants)
                    print("Invalid Invariants: ", invalid_invariants)


                    if args.reiter:
                        frama_result = self.inv_reiter(code, frama_result)
                else:
                    print("All invariants together form a valid conjunction.")
                    valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                    print("Valid Invariants: ", valid_invariants)

                if args.cache :
                    self.invoke_storage(filename, code, frama_result)
            else:
                print("Frama C could not analyse the program or no result generated", len(frama_result))

        if args.bench :
            self.end_time = time.time()
            print("Execution Time for file", filename, self.end_time - self.start_time)

<<<<<<< Updated upstream
=======
    def comparator_result(self, code, comparator_response, filename):
        print("Comparator_Response:\n", comparator_response)
        if comparator_response :
            invariants = [json.loads(item)["INVARIANT"] for item in comparator_response[1]]
            frama_result = self.parse_multiple_programs_invoke_verifier(invariants, code)
            # print("\nFramaResult:\n", frama_result, "\n\n")

            (res_code, res_inv) = self.frama_result_parse_cache(code, filename, frama_result)

            if res_code == 404:
                self.call_LLM(code, comparator_response)
            else:
                print(f":::Filename {filename} verified without LLM call with invariants {json.dumps(res_inv)}:::")

                # optional storage impl here...
                if args.cache:
                    self.invoke_storage(filename, code, frama_result)

                if args.bench:
                    self.end_time = time.time()
                    print("Execution Time for file", filename, self.end_time - self.start_time)
                sys.exit()
        else:
            print("Sequence Matcher is less than 0.8, initiating normal call \n", comparator_response)
            self.call_LLM(code)

    def frama_result_parse_cache(self, code, filename, frama_result):
        if frama_result and len(frama_result) > 0:
            if any(res["validated"] for res in frama_result):

                valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]

                print("Valid Invariants: ", valid_invariants)
                print("Invalid Invariants: ", invalid_invariants)
                print(f":::Filename {filename} verified with at least one invariant {json.dumps(valid_invariants)}:::")

                return (200, valid_invariants)
            else:
                invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]
                print(f":::Filename {filename} with invariants {invalid_invariants} could not be verified:::")
        else:
            print("Frama C could not analyse the program or no result generated", len(frama_result))

        return (404, invalid_invariants)

    def frama_result_parse(self, code, filename, frama_result):
        # print("\nFramaResult:\n", frama_result, "\n\n")
        if frama_result and len(frama_result) > 0:
            if any(res["validated"] for res in frama_result):
                print("At least one invariant verified the program with assertion")

                valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]

                print("Valid Invariants: ", valid_invariants)
                print("Invalid Invariants: ", invalid_invariants)
                print(f":::Filename {filename} with invariant {json.dumps(valid_invariants)} verified:::")

                if args.cache:
                    self.invoke_storage(filename, code, frama_result)
                return
            else:
                invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]
                print(f":::Filename {filename} with invariants {invalid_invariants} could not be verified:::")

                if args.reiter:
                    frama_result = self.inv_reiter(code, frama_result)

                if args.cache:
                    self.invoke_storage(filename, code, frama_result)
        else:
            print("Frama C could not analyse the program or no result generated", len(frama_result))

>>>>>>> Stashed changes
    def inv_reiter(self, code, frama_result):
        valid_inv_list = []
        invalid_inv_list = []

        while (any(not res["validated"] for res in frama_result)):
            valid_invariants = [valid_inv_list.append(res["invariant"]) for res in frama_result if res["validated"]]
            invalid_invariants = [invalid_inv_list.append(res["invariant"]) for res in frama_result if not res["validated"]]

            print("Valid Invariants: ", valid_invariants)
            print("Invalid Invariants: ", invalid_invariants)

            if self.code_info_ast :
                payload = {
                    "code": code,
                    "valid_invariants": list(set(valid_inv_list)),
                    "invalid_invariants": list(set(invalid_inv_list)),
                    "ast_information": self.code_info_ast
                }
            else :
                payload = {
                    "code": code,
                    "valid_invariants": list(set(valid_inv_list)),
                    "invalid_invariants": list(set(invalid_inv_list))
                }

            print("Querying LLM again ", payload)
            if self.LLM_QUERY_COUNT == self.LLM_QUERY_MAX_LIMIT :
                raise ValueError("LLM Query limit reached.")
            else:
                print("LLM Iteration: ", self.LLM_QUERY_COUNT + 1)
                self.LLM_QUERY_COUNT += 1

            response = self.llm_obj.generate_iterative_response(payload)
            print("Iterative Response from LLM: ", response)
<<<<<<< Updated upstream
            frama_result = self.parse_multiple_programs_invoke_verifier(response, code)
            time.sleep(0.5)
        print("All invariants together form a valid conjunction.")
        valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
        print("Valid Invariants: ", valid_invariants)
=======

            frama_result = self.parse_multiple_programs_invoke_verifier(response.choices[0].message.content, code)

            print("Reiter Frama Result:", frama_result)
            if any(res["validated"] for res in frama_result):
                print("At least one invariant has been validated.")
                break

>>>>>>> Stashed changes
        return frama_result

    def process_folder(self, folder_path):
        for filename in os.listdir(folder_path):
            if filename.endswith(".c"):
                file_path = os.path.join(folder_path, filename)
                self.process_file(file_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LLM-Based Invariant Generation with Optional Caching")

    parser.add_argument('-p','--path', type=str, help="Path to the C program file", required=True)

    parser.add_argument(
        "--cache",
        action="store_true",
        help="Enable caching for faster invariant retrieval."
    )

    parser.add_argument(
        "--ast",
        action="store_true",
        help="Enable storing invariants in in-memory cache."
    )

    parser.add_argument(
        "--reiter",
        action="store_true",
        help="Allow further iteration to LLM"
    )

    parser.add_argument(
        "--bench",
        action="store_true",
        help="Start benchmarking"
    )

    an_obj = CodeAnalysis()

    args = parser.parse_args()
    path = args.path

    try:
        if os.path.isfile(path):
            an_obj.process_file(path)
        elif os.path.isdir(path):
            an_obj.process_folder(path)
        else:
            print(f"Error: The provided path '{args.path}' is neither a file nor a directory.")
    except Exception as ex:
        print(f"An exception was caught: {ex}")
        sys.exit(1)
