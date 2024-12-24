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

if __name__ == "__main__":
    code = """
            int main() {
                int i=0,n;
                assume(0 <= n);
                while(i < n) {
                    i++;
                }
                assert(i == n);
            }
            """

    an_obj = CodeAnalysis()
    code_info = an_obj.extract_loops(textwrap.dedent(code))
    code_info_serialized = str(code_info[0])
    print("code_info_serialized:", code_info_serialized)

    llm_obj = QueryLLM()
    response = llm_obj.generate_invariant(code)
    print(response.text)

    code_with_invariant = response.text
    invariant_pattern = r"/\*@ loop invariant (.+?); \*/"
    match = re.search(invariant_pattern, code_with_invariant)

    if match:
        loop_invariant = match.group(1)
    else:
        loop_invariant = None

    invariants = [
        {
            "loop_invariant": loop_invariant
        }
    ]

    print("JSON Dump of Invariant:", json.dumps(invariants, indent=4))
    analysis_output = FramaVerify().execute_frama_c_analysis(code)

    if analysis_output:
        print("Analysis Output:\n")
        print(analysis_output)

        if "[eva:alarm]" in analysis_output:
            print("\nDetected Alarms:")
            for line in analysis_output.splitlines():
                if "[eva:alarm]" in line:
                    print(line)

    # parse frama output and if all good, then invoke storage, else sort in valid and invalid categories
    # first, only implememnt valid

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