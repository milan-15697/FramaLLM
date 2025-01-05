import redis
import json
from datetime import datetime

class InMemoryCRUD():
    in_memory = redis.Redis(host='localhost', port=6379, decode_responses=True)

    def store_code_data_in_memory(self, program_id, loop_id, file_name, code_info_serialized, metadata):
        key = f"loop:{program_id}:{loop_id}"
        print("Setting KEY while storing", key)

        # Prepare data to store
        data = {
            "FILE_REFERENCE": file_name,
            "AST_INFORMATION": json.dumps(code_info_serialized),
            "METADATA": json.dumps(metadata),  # Store invariants as a JSON string
        }

        # Save to Redis
        self.in_memory.hmset(key, data)

    def get_code_data_in_memory(self, program_id, loop_id):
        key = f"loop:{program_id}:{loop_id}"
        data = self.in_memory.hgetall(key)

        # Parse JSON fields back into Python objects
        data["variable_roles"] = json.loads(data["variable_roles"])
        data["bounds"] = json.loads(data["bounds"])
        data["invariants"] = json.loads(data["invariants"])
        return data

if __name__ == "__main__":

    metadata = {
        "file_name": "main.c",
        "function_name": "computeSum",
        "ast_hash": "abc123xyz",
        "variable_roles": {"i": "iterator", "sum": "accumulator"},
        "bounds": {"start": 0, "end": 10},
    }

    invariants = [
        {"invariant": "0 <= i <= 10", "status": "valid", "feedback": "None", "last_updated": datetime.now().isoformat()},
        {"invariant": "i < 0", "status": "invalid", "feedback": "Fails for i=0", "last_updated": datetime.now().isoformat()},
    ]

    db_obj = InMemoryCRUD()
    # Store data in Redis
    db_obj.store_code_data_in_memory("program1", "loop1", metadata, invariants)

    # Retrieve data from Redis
    loop_data = db_obj.get_code_data_in_memory("program1", "loop1")
    print("Retrieved Loop Data:")
    print(json.dumps(loop_data, indent=4))
