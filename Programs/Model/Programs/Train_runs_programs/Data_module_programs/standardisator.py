import torch

class Standardisator():
    def __init__(self):
        #The standardisation is identity by default
        self.node_mean = 0
        self.node_standard_deviation = 1
        self.edge_mean = 0
        self.edge_standard_deviation = 1



    #The data are centered and reduced based on the train_dataset properties
    def standardise(self, data):
        data.x = (data.x - self.node_mean)/self.node_standard_deviation
        data.edge_attr = (data.edge_attr - self.edge_mean) / self.edge_standard_deviation
        return data

    #Get the normalization properties from the train_dataset
    def assign_standardisation_properties(self, train_dataset):
        node_sum = torch.zeros(2)
        node_sum_squared = torch.zeros(2)
        node_number = torch.zeros(2)
        edge_sum = torch.zeros(2)
        edge_sum_squared = torch.zeros(2)
        edge_number = torch.zeros(2)

        for full_data in train_dataset:
            input_data = full_data.x
            ground_truth = full_data.y
            idx = full_data.pos
            
            node_sum = node_sum + input_data.x.sum(0)
            node_sum_squared = node_sum_squared + (input_data.x**2).sum(0)
            node_number = node_number + len(input_data.x)
            edge_sum = edge_sum + input_data.edge_attr.sum(0)
            edge_sum_squared = edge_sum_squared + (input_data.edge_attr**2).sum(0)
            edge_number = edge_number + len(input_data.edge_attr)
        
        node_mean = node_sum / node_number
        node_standard_deviation = ((node_sum_squared / node_number) - (node_sum / node_number)**2)**0.5
        edge_mean = edge_sum / edge_number
        edge_standard_deviation = ((edge_sum_squared / edge_number) - (edge_sum / edge_number)**2)**0.5

        self.node_mean = node_mean
        self.node_standard_deviation = node_standard_deviation
        self.edge_mean = edge_mean
        self.edge_standard_deviation = edge_standard_deviation

    def __str__(self):
        return f'Standardisator : \n node_mean :\t{self.node_mean}\nnode_standard_deviation :\t{self.node_standard_deviation}\nedge_mean :\t{self.edge_mean}\nedge_standard_deviation :\t{self.edge_standard_deviation}'