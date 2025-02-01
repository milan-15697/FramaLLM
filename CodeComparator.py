import json
from pycparser import c_ast
from difflib import SequenceMatcher
import redis
from InMemoryCRUD import InMemoryCRUD

class CodeComparator(c_ast.NodeVisitor):
    # in_memory = redis.Redis(host='localhost', port=6379, decode_responses=True)
    in_memory_obj = InMemoryCRUD()

    def calculate_similarity(self, codeA, codeB):
        return SequenceMatcher(None, codeA, codeB).ratio()

    def similarity_lookup_and_compare(self, code_under_check_serialized):
        keys = self.in_memory_obj.fetch_all_keys()
        if len(keys) == 0:
            return

        programs_in_memory = [self.in_memory_obj.in_memory.hgetall(key) for key in keys]
        # print("Programs in Memory", programs_in_memory)
        similarities = []
        for program in programs_in_memory:
            stored_ast = program['AST_INFORMATION']
            score = self.calculate_similarity(json.dumps(code_under_check_serialized), stored_ast)
            similarities.append((program['UUID'],program['FILE_REFERENCE'] , score))

        print("Max Similarity", max(similarities, key=lambda x: x[2]))

        k_md = "program:"+ max(similarities, key=lambda x: x[2])[0] + ":metadata"
        k_inv = "program:"+ max(similarities, key=lambda x: x[2])[0] + ":invariants"

        invariants = self.in_memory_obj.in_memory.lrange(k_inv, 0, -1)
        metadata = self.in_memory_obj.in_memory.hgetall(k_md)
        return (max(similarities, key=lambda x: x[2]), invariants, metadata)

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
