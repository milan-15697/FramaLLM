import json
import re
from pycparser import c_parser, c_ast
import textwrap
import io
from difflib import SequenceMatcher

class AstProcessNormalize(c_ast.NodeVisitor):
    def __init__(self):
        pass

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
            return buf.getvalue().strip()
        return str(node)

    def clean_code(self, code):
        code = re.sub(r'//@\s*assert.*;', '', code, flags=re.MULTILINE)
        code = re.sub(r'^#.*$', '', code, flags=re.MULTILINE)
        code = re.sub(r'//.*$', '', code, flags=re.MULTILINE)
        return code

    def construct_ast_info(self, c_code):
        c_code = self.clean_code(c_code)
        self.loops = []
        parser = c_parser.CParser()

        try:
            ast = parser.parse(c_code)
        except Exception as ex:
            print("Not a valid C Program, please check syntax", ex)
            return None

        self.visit(ast)
        return self.loops

    def normalize_ast(self,ast_data):
        def normalize_value(value, key):
            if isinstance(value, str) and key in ["cond", "body"]:
                value = re.sub(r'ID: (\w+)', 'ID: VAR_LOOP', value)
                value = re.sub(r'Constant: (int|float), (\d+(\.\d+)?)', 'Constant: \\1, NUM_VALUE', value)
            return value

        def recursive_normalize(data):
            if isinstance(data, list):
                return [recursive_normalize(item) for item in data]
            elif isinstance(data, dict):
                return {key: recursive_normalize(normalize_value(value, key)) for key, value in data.items()}
            else:
                return data

        return recursive_normalize(ast_data)

if __name__ == "__main__" :
    c_code = """
    int main(void) {
      unsigned int x = 0;
      while (x < 20) {
        x += 2;
      }
      return 0;
    }
    """

    c_code2 = """
    int main(void) {
      unsigned int x = 5000;
      while (x > 1002) {
        x -= 2;
      }
      return 0;
    }
    """

    normalizer = AstProcessNormalize()

    ast1 = normalizer.construct_ast_info(textwrap.dedent(c_code))
    ast2 = normalizer.construct_ast_info(textwrap.dedent(c_code2))

    print(json.dumps(ast1, indent=4))
    print(json.dumps(ast2, indent=4))

    try:
        print(SequenceMatcher(None,
                              json.dumps(ast1),
                              json.dumps(ast2)).ratio())
    except Exception as ex:
        print(ex)


    # normalized_ast = normalizer.normalize_ast(
    #     [{"type": "while", "cond": "BinaryOp: <\n  ID: x\n  Constant: int, 20", "body": "Compound: \n  Assignment: +=\n    ID: x\n    Constant: int, 2"}]
    # )
    # normalized_ast2 = normalizer.normalize_ast(
    #     [{"type": "while", "cond": "FuncCall: \n  ID: unknown_int", "body": "Compound: \n  Assignment: +=\n    ID: x\n    Constant: int, 2"}]
    # )

    ast1 = normalizer.normalize_ast(ast1)
    ast2 = normalizer.normalize_ast(ast2)

    print(json.dumps(ast1, indent=4))
    print(json.dumps(ast2, indent=4))

    try:
        print(SequenceMatcher(None,
                              json.dumps(ast1),
                              json.dumps(ast2)).ratio())
    except Exception as ex:
        print(ex)
