
import networkx as nx
import pickle

def create_index(graph):
    index = {node: data['content'] for node, data in graph.nodes(data=True)}
    return index

def save_graph(graph, file_path):
    with open(file_path, 'wb') as f:
        pickle.dump(graph, f)

def load_graph(file_path):
    with open(file_path, 'rb') as f:
        return pickle.load(f)
