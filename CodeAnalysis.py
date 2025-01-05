import io, sys
import json
import textwrap
import re
from datetime import datetime

from pycparser import c_parser, c_ast
from InMemoryCRUD import InMemoryCRUD
from QueryLLM import QueryLLM
from FramaCheck import FramaVerify

FRAMA_PROVEN_RESPONSE = "100% of the logical properties reached have been proven"

class CodeAnalysis(c_ast.NodeVisitor):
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

    def invoke_storage(self, code_info, metadata):
        db_obj = InMemoryCRUD()
        db_obj.store_code_data_in_memory("program1", "loop1", "example.c",
                                         code_info, metadata)

    def parse_multiple_programs_invoke_verifier(self, response, input_code):
        results = []

        for invariant in json.loads(response.text.replace("'", '"')):
            modified_program = self.modify_code_with_invariants(input_code, invariant)
            print("Modified program ", modified_program)

            analysis_output = FramaVerify().execute_frama_c_analysis(modified_program)

            if FRAMA_PROVEN_RESPONSE in analysis_output:
                results.append({"invariant": invariant, "result": analysis_output, "validated": True})
            else:
                results.append({"invariant": invariant, "result": analysis_output, "validated": False})

        return results

if __name__ == "__main__":
    code = """
int main() {
    int x = 0;
    while (rand() % 2) { 
        x++;
    }
    assert(x >= 0); 
    return 0;
}

            """

    an_obj = CodeAnalysis()
    code_info = an_obj.extract_loops(textwrap.dedent(code))
    # code_info_serialized = str(code_info[0])
    print("code_info_serialized", code_info, "\n",code_info)
    response = QueryLLM().generate_invariant(code)
    print("LLM Response \n", response.text, type(response.text))

    result = an_obj.parse_multiple_programs_invoke_verifier(response, code)
    # print("Verification Response \n", result)

    if any(not res["validated"] for res in result):
        print("Some invariants failed; conjunction invalid, printing the results")
        for res in result:
            print("Invariant ",res["invariant"], "Validated ", res["validated"])
    else:
        print("All invariants together form a valid conjunction.")

    # invoke feedback with all information

    # parse frama output and if all good, then invoke storage, else sort in valid and invalid categories
    # first, only implement valid

    # Save to Redis
    # Code AST Metrics?
    an_obj.invoke_storage(code_info, result)