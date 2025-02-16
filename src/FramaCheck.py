import os
import subprocess
import tempfile

class FramaVerify:
    shared_folder = "/usr/src/app/sv-benchmarks"
    # container_id = "framac"
    # container_file_path = "/home/opam/sample.c"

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
            with tempfile.NamedTemporaryFile(suffix=".c", dir=self.shared_folder, delete=False) as temp_file:
                temp_file.write(code.encode('utf-8'))  # Save the code in UTF-8 encoding
                temp_file_path = temp_file.name

            exec_command = ["frama-c", "-eva", temp_file_path]
            result = subprocess.run(exec_command, check=True, text=True, capture_output=True)
            return result.stdout
        except Exception as ex:
            print(f"An exception was caught while analysing via FramaC for \n\n {code} ,\n\n, {ex}")
            pass
        finally:
            try:
                os.remove(temp_file_path)
            except Exception as cleanup_error:
                print(f"Could not delete temporary file: {cleanup_error}")
