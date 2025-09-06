class Mesh():
    def __init__(self, index, nodes, elements):
        self.index = index
        self.nodes = nodes
        self.elements = elements

    def __str__(self):
        return f'Mesh {self.index} :\n{len(self.elements)} elements\n{len(self.nodes)} nodes'