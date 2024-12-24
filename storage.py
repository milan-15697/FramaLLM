import redis
from datetime import datetime
import json

r = redis.Redis(host='localhost', port=6379, db=0)

def store_loop_invariant(loop_id, invariant, validation_status, assigns_clause, loop_variant, ast):
    """
    Store loop invariant and its metadata in Redis.
    """
    key = f"loop_invariant:{loop_id}"
    invariant_data = {
        "invariant": invariant,
        "validation_status": validation_status,
        "assigns_clause": assigns_clause,
        "loop_variant": loop_variant,
        "ast_representation": json.dumps(ast),  # Serialized AST for the loop
        "last_validated": datetime.utcnow().isoformat(),
    }
    r.set(key, invariant_data)

print(r.get('foo'))
print(r.keys())
