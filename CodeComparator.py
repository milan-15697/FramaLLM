import json
from pycparser import c_ast
from difflib import SequenceMatcher
import redis

class CodeComparator(c_ast.NodeVisitor):
    in_memory = redis.Redis(host='localhost', port=6379, decode_responses=True)

    def calculate_similarity(self, codeA, codeB):
        # print("CodeA", codeA, type(codeA), "\n CodeB", codeB, type(codeB))
        return SequenceMatcher(None, codeA, codeB).ratio()

    def similarity_lookup_and_compare(self, code_under_check_serialized):
        keys = self.in_memory.scan(match="program:*:metadata")[1]
        programs_in_memory = [self.in_memory.hgetall(key) for key in keys]

        if len(programs_in_memory) == 0 :
            return

        similarities = []
        for program in programs_in_memory:
            stored_ast = program['AST_INFORMATION']
            # print("Ast info", stored_ast[0])
            score = self.calculate_similarity(json.dumps(code_under_check_serialized), stored_ast)
            print("Score Sequence Matcher", score)
            similarities.append((program['UUID'],program['FILE_REFERENCE'] , score))

        # Sort by similarity score
        similarities.sort(key=lambda x: x[1], reverse=True)
        print("Similar Code List", similarities)
        return similarities[0]

if __name__ == "__main__":
    comp_obj = CodeComparator()
    code_under_check = """
int sum_natural_numbers(int n) {
    int sum = 0;
    int i = 1;
    while (i <= n) {
        sum = sum + i;  
        i = i + 1;      
    }
    return sum;
}

int main() {
    int n = 10;
    return 0;
}
        """

    # an_obj = CodeAnalysis()
    # code_under_check_info = an_obj.extract_loops(textwrap.dedent(code_under_check))
    # code_under_check_serialized = str(code_under_check_info[0])
    # print("code_under_check_serialized:", code_under_check_serialized)
    #
    # most_similar_program = comp_obj.similarity_lookup_and_compare(code_under_check_serialized)
    # # redis returned code final
    #
    # print("Similarity Result:", code_under_check_serialized, most_similar_program)
