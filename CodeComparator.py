import io, sys
import textwrap
from pycparser import c_parser, c_ast
from difflib import SequenceMatcher

class CodeComparator(c_ast.NodeVisitor):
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

def calculate_similarity(loop1, loop2):
    return SequenceMatcher(None, loop1, loop2).ratio()

if __name__ == "__main__":
    code1 = """
int main() {
    int i=0,n;
    assume(0 <= n);
    while(i < n) {
        i++;
    }
    assert(i == n);
}
    """

    code2 = """
int main() {
    int i=0,n;
    assume(0 <= n);
    while(i < n) i++;
    assert(i == n);
}
    """

    comp_obj = CodeComparator()
    loops1 = comp_obj.extract_loops(textwrap.dedent(code1))
    loop1_serialized = str(loops1[0])

    loops2 = comp_obj.extract_loops(textwrap.dedent(code2))
    loop2_serialized = str(loops2[0])

    similarity = calculate_similarity(loop1_serialized, loop2_serialized)

    print("Loop 1:", loop1_serialized)
    print("Loop 2:", loop2_serialized)
    print("Similarity Score:", similarity)
