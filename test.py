import json

def convert_resp1_to_list(resp1):
    try:
        # Debugging: Print the original input
        print("Original resp1:", repr(resp1))

        # Ensure proper JSON format
        # Replace single quotes with double quotes for JSON compatibility
        sanitized_resp1 = resp1.replace("'", '"')
        sanitized_resp1 = resp1.replace("\\forall", "\\\\forall")

        # Parse the sanitized string into a list
        parsed_list = json.loads(sanitized_resp1)

        # Debugging: Print the parsed list

        return parsed_list

    except json.JSONDecodeError as e:
        print(f"JSON Decode Error: {e}")
        print(f"Failed Text: {resp1}")
        return []

# Example Input
resp1 = '["\\forall integer k; 0 <= k < i ==> arr[k] == k + 1", "\\forall integer k; 0 <= k < i ==> arr[k] > 0", "i >= 0 && i <= n"]'

# Convert resp1 to list
resp_list = convert_resp1_to_list(resp1)
print("Final List:", resp_list)
