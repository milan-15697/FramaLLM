import subprocess

def execute_frama_c_analysis(container_id, local_file_path, container_file_path):
    try:
        copy_command = ["docker", "cp", local_file_path, f"{container_id}:{container_file_path}"]
        subprocess.run(copy_command, check=True)
        print(f"Copied {local_file_path} to container {container_id}:{container_file_path}")

        # exec_command = ["docker", "exec", "-it", container_id, "frama-c", "-eva", container_file_path]
        exec_command = ["docker", "exec", container_id, "frama-c",
                        "-wp", container_file_path]
        result = subprocess.run(exec_command, check=True, text=True, capture_output=True)
        print("Frama-C analysis completed.")

        output = result.stdout
        return output
    except subprocess.CalledProcessError as e:
        print(f"Error occurred: {e}")
        print(f"Command output: {e.output}")
        return None

if __name__ == "__main__":
    container_id = "858eb241b21d"
    local_file_path = "sample.c"
    container_file_path = "/home/opam/sample.c"

    analysis_output = execute_frama_c_analysis(container_id, local_file_path, container_file_path)

    if analysis_output:
        print("Analysis Output:\n")
        print(analysis_output)

        if "[eva:alarm]" in analysis_output:
            print("\nDetected Alarms:")
            for line in analysis_output.splitlines():
                if "[eva:alarm]" in line:
                    print(line)
