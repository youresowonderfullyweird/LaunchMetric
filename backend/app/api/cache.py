from collections import OrderedDict
from threading import RLock
from hashlib import sha256
import json
from app.schemas import SimulationRequest, SimulationResult
from app.engine import simulate

class SimulationCache:
    def __init__(self, capacity: int = 128):
        self.capacity = capacity
        self.entries: OrderedDict[str, SimulationResult] = OrderedDict()
        self.lock = RLock()

    def get(self, request: SimulationRequest) -> SimulationResult:
        key = sha256(json.dumps(request.model_dump(mode='json'),sort_keys=True,separators=(',',':')).encode()).hexdigest()
        with self.lock:
            if key in self.entries:
                self.entries.move_to_end(key)
                return self.entries[key].model_copy(deep=True)
        result = simulate(request)
        with self.lock:
            self.entries[key] = result.model_copy(deep=True)
            self.entries.move_to_end(key)
            while len(self.entries)>self.capacity:
                self.entries.popitem(last=False)
        return result

cache = SimulationCache()
