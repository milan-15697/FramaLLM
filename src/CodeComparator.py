import json
from pycparser import c_ast
from difflib import SequenceMatcher
import redis
from InMemoryCRUD import InMemoryCRUD

class CodeComparator(c_ast.NodeVisitor):
    in_memory_obj = InMemoryCRUD()

    def calculate_similarity(self, codeA, codeB):
        return SequenceMatcher(None, codeA, codeB).ratio()

    def similarity_lookup_and_compare(self, code_under_check_serialized, file_name):
        keys = self.in_memory_obj.fetch_all_keys()
        if len(keys) == 0:
            return

        programs_in_memory = [self.in_memory_obj.in_memory.hgetall(key) for key in keys]
        similarities = []

        for program in programs_in_memory:
            stored_ast = program['AST_INFORMATION']
            if program['FILE_REFERENCE'] == file_name:
                continue
            score = self.calculate_similarity(json.dumps(code_under_check_serialized), stored_ast)
            similarities.append((program['UUID'],program['FILE_REFERENCE'] , score))

        similarity_score = max(similarities, key=lambda x: x[2])
        print("Max Similarity", similarity_score)

        if similarity_score[2] < 0.8 :
            print("No similar program found in memory")
            return None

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