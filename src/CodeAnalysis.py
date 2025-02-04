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
in_memory = redis.Redis(host='localhost', port=6379, decode_responses=True)

class CodeAnalysis(c_ast.NodeVisitor):
    llm_response = None
    comparator_obj = CodeComparator()
    llm_obj = QueryLLM()
    db_obj = InMemoryCRUD()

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

    def extract_loops(self, c_code):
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

    def modify_code_with_invariants(self, code, invariant):
        loop_type, loop, start, end = self.find_single_loop(code)

        invariant_comment = f"/*@ loop invariant {invariant}; */\n"

        if loop_type == "do-while":
            modified_code = code[:start] + invariant_comment + code[start:]
        else:
            modified_code = code[:start] + invariant_comment + code[start:]

        return modified_code

    def invoke_storage(self, filename, code, code_info_ast, frama_result):
        self.db_obj.store_code_data_in_memory(uuid.uuid4(), filename,
                                         code, code_info_ast, frama_result)

    def parse_invariants(self, response_text):
        try:
            response_text = response_text.strip()
            if response_text.startswith("```") and response_text.endswith("```"):
                response_text = response_text[10:-3].strip()

            sanitized_text = response_text.replace("'", '"').strip()

            if not (sanitized_text.startswith("[") and sanitized_text.endswith("]")):
                sanitized_text = f"[{sanitized_text}]"

            print("SANITIZED: ", sanitized_text, type(sanitized_text))
            resp = ast.literal_eval(sanitized_text)

            return resp
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")
            print(f"Original Response: {response_text}")
            return []  # Return an empty list on failure

    def parse_multiple_programs_invoke_verifier(self, response, input_code):
        results = []
        frama_obj = FramaVerify()
        response = self.parse_invariants(response)

        for invariant in response:
            try:
                modified_program = self.modify_code_with_invariants(input_code, invariant)
                print("Modified program ", modified_program)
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

    def call_LLM(self, code, code_info_ast=None, comparator_response=None) :
        print("Calling LLM ", code_info_ast, comparator_response)
        if code_info_ast and comparator_response :
            response = self.llm_obj.generate_invariant(code, code_info_ast, comparator_response)
        elif code_info_ast :
            response = self.llm_obj.generate_invariant(code, code_info_ast)
        elif comparator_response :
            response = self.llm_obj.generate_invariant(code, None, comparator_response)
        else :
            response = self.llm_obj.generate_invariant(code)

        self.llm_response = response

    def process_file(self, filename):
        with open(filename, "r") as f:
            code = f.read()
            print(f"File: {filename}")

            if self.db_obj.is_file_processed(filename):
                print(f"Skipping {filename} as it is already processed.")
                return

            if args.use_ast_info and args.use_cache:
                print(":::BASE + AST + CACHE MODE:::")
                code_info_ast = self.extract_loops(textwrap.dedent(code))
                print("code_info_serialized", code_info_ast)
                comparator_response = self.comparator_obj.similarity_lookup_and_compare(code_info_ast, filename)
                print("comparator_response MAX SCORE \n", comparator_response)
                self.call_LLM(code, code_info_ast, comparator_response)
            elif args.use_ast_info:
                print(":::BASE + AST MODE:::")
                code_info_ast = self.extract_loops(textwrap.dedent(code))
                print("code_info_serialized", code_info_ast)
                self.call_LLM(code, code_info_ast)
            elif args.use_cache:
                print(":::BASE+ CACHE MODE:::")
                code_info_ast = self.extract_loops(textwrap.dedent(code))
                print("code_info_serialized", code_info_ast)
                comparator_response = self.comparator_obj.similarity_lookup_and_compare(code_info_ast, filename)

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

            if frama_result and len(frama_result) > 0:
                # print("Verification Response \n", frama_result)

                if any(not res["validated"] for res in frama_result):
                    print("Some invariants failed; conjunction invalid, printing the results")

                    valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                    invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]

                    print("Valid Invariants: ", valid_invariants)
                    print("Invalid Invariants: ", invalid_invariants)


                    if args.allow_query_again:
                        valid_inv_list = []
                        invalid_inv_list = []

                        while(any(not res["validated"] for res in frama_result)):
                            valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                            invalid_invariants = [res["invariant"] for res in frama_result if not res["validated"]]

                            print("Valid Invariants: ", valid_invariants)
                            print("Invalid Invariants: ", invalid_invariants)

                            invalid_inv_list.append(invalid_invariants)
                            valid_inv_list.append(valid_invariants)

                            payload = {
                                "code": code,
                                "valid_invariants": valid_inv_list,
                                "invalid_invariants": invalid_inv_list,
                                "ast_information": code_info_ast
                            }

                            print("Querying LLM again ", payload)
                            response = self.llm_obj.generate_prompt_second(payload)
                            print("Iterative Response von LLM: ", response)
                            frama_result = self.parse_multiple_programs_invoke_verifier(response, code)
                            # print("Verification Response \n", frama_result)
                            time.sleep(5)

                        print("All invariants together form a valid conjunction.")
                        valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                        print("Valid Invariants: ", valid_invariants)
                else:
                    print("All invariants together form a valid conjunction.")
                    valid_invariants = [res["invariant"] for res in frama_result if res["validated"]]
                    print("Valid Invariants: ", valid_invariants)

                # if args.use_cache or args.use_ast_info :
                #     self.invoke_storage(filename, code, code_info_ast, frama_result)
            else:
                print("Frama C could not analyse the program or no result generated", len(frama_result))

            print("=" * 50)

    def process_folder(self, folder_path):
        for filename in os.listdir(folder_path):
            if filename.endswith(".c"):
                file_path = os.path.join(folder_path, filename)
                self.process_file(file_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LLM-Based Invariant Generation with Optional Caching")

    parser.add_argument('-p','--path', type=str, help="Path to the C program file", required=True)

    parser.add_argument(
        "--use-cache",
        action="store_true",
        help="Enable caching for faster invariant retrieval."
    )

    parser.add_argument(
        "--use-ast-info",
        action="store_true",
        help="Enable storing invariants in in-memory cache."
    )

    parser.add_argument(
        "--allow-query-again",
        action="store_true",
        help="Allow further iteration to LLM"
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
