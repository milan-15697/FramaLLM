import io, sys
import json
import textwrap
import re

from pycparser import c_parser, c_ast
from InMemoryCRUD import InMemoryCRUD
from QueryLLM import QueryLLM
from FramaCheck import FramaVerify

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

    def parse_multiple_programs_invoke_verifier(self, response, input_code):
        results = []

        for invariant in json.loads(response.text.replace("'", '"')):
            modified_program = self.modify_code_with_invariants(input_code, invariant)
            print("Modified program ", modified_program)

            analysis_output = FramaVerify().execute_frama_c_analysis(modified_program)
            if "100% of the logical properties reached have been proven" in analysis_output:
                bool = True
            else:
                bool = False

            results.append({"invariant": invariant, "result": analysis_output, "validated": bool})

        return results
        # return all("100% of the logical properties reached have been proven" in res["result"]
        #            for res in results if res["result"])

if __name__ == "__main__":
    code = """
int main() {
    int n = 10, sum = 0;

    for (int i = 0; i < n; i++) {
        sum += i;
    }
    
    return 0;
}  
            """

    an_obj = CodeAnalysis()
    code_info = an_obj.extract_loops(textwrap.dedent(code))
    code_info_serialized = str(code_info[0])

    response = QueryLLM().generate_invariant(code)
    print("LLM Response \n", response.text, type(response.text))

    result = an_obj.parse_multiple_programs_invoke_verifier(response, code)

    if any(not res["validated"] for res in result):
        print("Some invariants failed; conjunction invalid, printing the results")
        for res in result:
            print(res["invariant"], res["validated"])
    else:
        print("All invariants together form a valid conjunction.")

    # invoke feedback with all information

    # parse frama output and if all good, then invoke storage, else sort in valid and invalid categories
    # first, only implement valid

    # Save to Redis
    # metadata = {
    #     "file_name": "main.c",
    #     "function_name": "computeSum",
    #     "ast_hash": "abc123xyz",
    #     "variable_roles": {"i": "iterator", "sum": "accumulator"},
    #     "bounds": {"start": 0, "end": 10},
    # }
    #
    # invariants = [
    #     {"invariant": "0 <= i <= 10", "status": "valid", "feedback": "None", "last_updated": datetime.now().isoformat()},
    #     {"invariant": "i < 0", "status": "invalid", "feedback": "Fails for i=0", "last_updated": datetime.now().isoformat()},
    # ]
    #
    # db_obj = InMemoryCRUD()
    # # Store data in Redis
    # db_obj.store_code_data_in_memory("program1", "loop1", metadata, invariants)
    # # Log Saved Input