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
        except Exception as ex:
            print(f"An exception was caught while analysing via FramaC for \n\n {code} ,\n\n, {ex}")
            pass
        finally:
            try:
                os.remove(temp_file_path)
            except Exception as cleanup_error:
                print(f"Could not delete temporary file: {cleanup_error}")

if __name__ == "__main__":
    obj = FramaVerify()
    code = r"""
extern void abort(void);
void reach_error() { __assert_fail("0", "eq1.c", 3, "reach_error"); }
extern unsigned int __VERIFIER_nondet_uint(void);

int main(void) {
  unsigned int w = __VERIFIER_nondet_uint();
  unsigned int x = w;
  unsigned int y = __VERIFIER_nondet_uint();
  unsigned int z = y;

  /*@ loop invariant y == z && w == x; */
while (__VERIFIER_nondet_uint()) {
    if (__VERIFIER_nondet_uint()) {
      ++w; ++x;
    } else {
      --y; --z;
    }
  }

  return 0;
}

            """

    analysis_output = obj.execute_frama_c_analysis(code)

    if analysis_output:
        print("Analysis Output:\n")
        print(analysis_output)
