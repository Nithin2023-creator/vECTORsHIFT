from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI()

# Enable CORS for local frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PipelinePayload(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(payload: PipelinePayload):
    nodes_list = payload.nodes
    edges_list = payload.edges

    num_nodes = len(nodes_list)
    num_edges = len(edges_list)

  
    adj = {node["id"]: [] for node in nodes_list}
    for edge in edges_list:
        source = edge.get("source")
        target = edge.get("target")
        if source and target:
            
            if source not in adj:
                adj[source] = []
            if target not in adj:
                adj[target] = []
            adj[source].append(target)

    
    state = {node_id: 0 for node_id in adj}

    def has_cycle(u: str) -> bool:
        state[u] = 1  
        for v in adj[u]:
            if state.get(v, 0) == 1:
                return True
            if state.get(v, 0) == 0:
                if has_cycle(v):
                    return True
        state[u] = 2  
        return False

    is_dag = True
    for node_id in adj:
        if state[node_id] == 0:
            if has_cycle(node_id):
                is_dag = False
                break

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": is_dag
    }
