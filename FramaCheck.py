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
        print("Clean code", code)

        try:
            with tempfile.NamedTemporaryFile(suffix=".c", delete=False) as temp_file:
                temp_file.write(code.encode('utf-8'))  # Save the code in UTF-8 encoding
                temp_file_path = temp_file.name

            copy_command = ["docker", "cp", temp_file_path, f"{self.container_id}:{self.container_file_path}"]
            subprocess.run(copy_command, check=True)
            chmod_command = ["docker", "exec", "--user", "root", self.container_id, "chmod", "644", self.container_file_path]
            subprocess.run(chmod_command, check=True)

            exec_command = ["docker", "exec", "-it", self.container_id, "frama-c", "-eva", self.container_file_path]

            # exec_command = ["docker", "exec", self.container_id, "frama-c",
            #                 "-wp",
            #                 self.container_file_path,  self.container_file_path]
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
    code1 = r"""
```c

int main() {
    int n = 10, sum = 0;

    /*@
        loop invariant 0 <= i <= n;
        loop invariant sum == (i * (i - 1)) / 2;
        loop invariant sum >= 0;
        loop variant n - i;
    */
    for (int i = 0; i < n; i++) {
        sum += i;
    }

    return 0;
}
```
            """

    analysis_output = obj.execute_frama_c_analysis(code1)

    if analysis_output:
        print("Analysis Output:\n")
        print(analysis_output)
