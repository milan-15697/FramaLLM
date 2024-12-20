import google.generativeai as genai

genai.configure(api_key="AIzaSyD1xpAuq4Naer14PysNU3wwUW3mUzub9nM")
model = genai.GenerativeModel(model_name='gemini-1.5-flash')

# Example C program
c_program = """
#include <stdio.h>
int main() {
    int x = 0;
    for (int i = 0; i < 10; i++) {
        x += i;
    }
    printf("Sum: %d\\n", x);
    return 0;
}
"""

if __name__ == "__main__":
    response = model.generate_content("Generate loop invariants for the below C Program \n\n"
                    + c_program + "\n keep response limited to updated C program with ACSL invariants")
    print(response.text)