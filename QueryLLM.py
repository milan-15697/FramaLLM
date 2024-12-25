import google.generativeai as genai

class QueryLLM:
    genai.configure(api_key="AIzaSyD1xpAuq4Naer14PysNU3wwUW3mUzub9nM")
    model = genai.GenerativeModel(model_name='gemini-1.5-flash')

    def generate_invariant(self, program):
        GPT_Prompt = ("Compute one simple loop invariant for the annotated loop including [invariant] in the following C code." +
                      " Please use the format of ACSL annotations, keep response limited to updated code with loop invariant appended" +
                      " on top of loop within notation /*@ */"
                      ) + program
        return self.model.generate_content(GPT_Prompt)

if __name__ == "__main__":
    # c_program = """
    # int main(void) {
    #   int A[2048];
    #   int i;
    #
    #   for (i = 0; i < 1024; i++) {
    #     A[i] = i;
    #   }
    # }
    # """
    # #
    response = QueryLLM.generate_invariant(QueryLLM().GPT_Prompt)
    print(response)
