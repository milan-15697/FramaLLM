import io, sys
import textwrap
from pycparser import c_parser, c_ast
from datetime import datetime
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
    print("code_info", code_info)
    code_info_serialized = str(code_info[0])
    print("code_info_serialized:", code_info_serialized)

    # call to LLM for inv generation
    llm_obj = QueryLLM()
    response = llm_obj.generate_invariant(code)
    print(response.text)

    code_with_invariant = """
            int main() {
                int i=0,n;
                assume(0 <= n);
                /*@ loop invariant i <= n; */
                while(i < n) {
                    i++;
                }
                assert(i == n);
            }
            """

    code_with_invariant = response.text
    
    # # save to buffer and invoke FramaC check
    # frama_obj = FramaVerify()
    # frama_obj.execute_frama_c_analysis(code_with_invariant)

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