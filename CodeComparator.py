import textwrap
from pycparser import c_parser, c_ast
from difflib import SequenceMatcher
from CodeAnalysis import CodeAnalysis
import redis

class CodeComparator(c_ast.NodeVisitor):
    def calculate_similarity(codeA, codeB):
        return SequenceMatcher(None, codeA, codeB).ratio()

    def redis_lookup_and_compare(self, code_under_check_serialized):
        keys = redis.scan(match="loop:*:metadata")[1]
        programs = [redis.hgetall(key) for key in keys]

        similarities = []
        for program in programs:
            stored_ast = program['ast_hash']
            score = self.calculate_similarity(code_under_check_serialized, stored_ast)
            similarities.append((program['loop_id'], score))

        # Sort by similarity score
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[0]

if __name__ == "__main__":
    comp_obj = CodeComparator()
    code_under_check = """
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
    code_under_check_info = an_obj.extract_loops(textwrap.dedent(code_under_check))
    code_under_check_serialized = str(code_under_check_info[0])
    print("code_under_check_serialized:", code_under_check_serialized)

    most_similar_program = comp_obj.redis_lookup_and_compare(code_under_check_serialized)
    # redis returned code final

    print("Similarity Result:", code_under_check_serialized, most_similar_program)
