import os
import subprocess
import tempfile

class FramaVerify:
    container_id = "858eb241b21d"
    container_file_path = "/home/opam/sample.c"

    def clean_code(self, code):
        lines = code.strip().splitlines()

        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines[-1].startswith("```"):
            lines = lines[:-1]

        return "\n".join(lines)

    def execute_frama_c_analysis(self, code):
        code = self.clean_code(code)

        try:
            with tempfile.NamedTemporaryFile(suffix=".c", delete=False) as temp_file:
                temp_file.write(code.encode('utf-8'))  # Save the code in UTF-8 encoding
                temp_file_path = temp_file.name

            copy_command = ["docker", "cp", temp_file_path, f"{self.container_id}:{self.container_file_path}"]
            subprocess.run(copy_command, check=True)
            chmod_command = ["docker", "exec", "--user", "root", self.container_id, "chmod", "644", self.container_file_path]
            subprocess.run(chmod_command, check=True)

            exec_command = ["docker", "exec", "-it", self.container_id, "frama-c", "-eva", self.container_file_path]
            return subprocess.run(exec_command, check=True, text=True, capture_output=True).stdout
        except Exception as e:
            print(f"An error occurred: {e}")
        finally:
            try:
                os.remove(temp_file_path)
            except Exception as cleanup_error:
                print(f"Could not delete temporary file: {cleanup_error}")

if __name__ == "__main__":
    obj = FramaVerify()
    code = r"""
```c
int sum_natural_numbers(int n) {
    int sum = 0;
    int i = 1;
    /*@ 
      loop invariant 1 <= i <= n + 1;
      loop variant n - i;
    */
    while (i <= n) {
        sum = sum + i;  // Add i to sum
        i = i + 1;      // Increment i
    }
    return sum;
}

int main() {
    int n = 10;
    printf("Sum of first %d natural numbers: %d\n", n, sum_natural_numbers(n));
    return 0;
}

```
            """

    analysis_output = obj.execute_frama_c_analysis(code)

    if analysis_output:
        print("Analysis Output:\n")
        print(analysis_output)
