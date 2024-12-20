import ast
import sys
from difflib import SequenceMatcher
import inspect
import textwrap
from pycparser import c_parser



class LoopComparator:
    """
    A class for comparing loops in C programs based on their structure and semantics.
    """

    def __init__(self):
        pass

    def calculate_similarity(self, code1, code2):
        """
        Calculate structural similarity between two loops using SequenceMatcher.
        
        Args:
            code1 (str): Code snippet of the first loop.
            code2 (str): Code snippet of the second loop.

        Returns:
            float: A similarity score between 0 and 1.
        """
        return SequenceMatcher(None, code1, code2).ratio()

    def parse_to_ast(self, code):
        """
        Parse a Python-like code snippet to its AST representation.
        
        Args:
            code (str): Python-like code snippet.

        Returns:
            ast.AST: Abstract Syntax Tree of the input code.
        """
        print(code)
        try:
            return ast.parse(code)
        except (Exception, SyntaxError) as e:
            print(f"Error parsing code: {e}")
            return None

    def extract_loop_details(self, ast_tree):
        """
        Extract loop-related details from an AST tree.

        Args:
            ast_tree (ast.AST): Abstract Syntax Tree.

        Returns:
            list[dict]: A list of loop details including type, variables, and conditions.
        """
        loops = []

        class LoopVisitor(ast.NodeVisitor):
            def visit_For(self, node):
                loops.append({
                    "type": "for",
                    "target": ast.dump(node.target),
                    "iter": ast.dump(node.iter),
                    "body": [ast.dump(stmt) for stmt in node.body]
                })
                self.generic_visit(node)

            def visit_While(self, node):
                loops.append({
                    "type": "while",
                    "test": ast.dump(node.test),
                    "body": [ast.dump(stmt) for stmt in node.body]
                })
                self.generic_visit(node)

        LoopVisitor().visit(ast_tree)
        return loops

    # def compare_loops(self, code1, code2):


if __name__ == "__main__":
    # Example loop snippets
    code_snippet_1 = r"""
    void func(void)
    {
      x = 1;
    }
    """

    code_snippet_2 = """
    for (int i = 1; i <= n; i++)
    {
        printf(a);
    }
    """
    comparator = LoopComparator()
    parser = c_parser.CParser()

    # Parse the code snippets into ASTs
    # ast1 = comparator.parse_to_ast(textwrap.dedent(code_snippet_1))
    # ast2 = comparator.parse_to_ast(textwrap.dedent(code_snippet_2))
    ast = parser.parse(code_snippet_2)
    print(ast)
    # if not ast1 or not ast2:
    #     print("Failed to parse code snippets")
    #     sys.exit()
    #     # return {"error": "Failed to parse code snippets"}
    #
    # # Extract loop details
    # loops1 = comparator.extract_loop_details(ast1)
    # loops2 = comparator.extract_loop_details(ast2)
    # print(loops1, loops2)
    # #
    # # # Calculate similarity based on raw code
    # raw_similarity = comparator.calculate_similarity(code_snippet_1, code_snippet_2)
    # print(raw_similarity)
