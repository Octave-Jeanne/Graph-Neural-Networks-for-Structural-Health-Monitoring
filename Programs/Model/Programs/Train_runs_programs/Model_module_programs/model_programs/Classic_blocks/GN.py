import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor
import os
import csv

class GN(nn.Module):
    def __init__(self, name, dirichlet_energy, edge_update = None, edge_to_node_aggregation = None, node_update = None, edge_to_global_aggregation = None, node_to_global_aggregation = None, global_update = None):
        super().__init__()
        self.name = name
        self.edge_update=edge_update
        self.edge_to_node_aggregation=edge_to_node_aggregation
        self.node_update = node_update
        self.edge_to_global_aggregation = edge_to_global_aggregation
        self.node_to_global_aggregation = node_to_global_aggregation
        self.global_update = global_update

        #Metric to monitor oversmoothing
        self.dirichlet_energy = dirichlet_energy
        
    def forward(self,x):

        #Forward pass
        if self.edge_update != None:
            x=self.edge_update(x)
        if self.edge_to_node_aggregation != None:
            x=self.edge_to_node_aggregation(x)
        if self.node_update != None:
            x=self.node_update(x)
        if self.edge_to_global_aggregation != None:
            x = self.edge_to_global_aggregation(x)
        if self.node_to_global_aggregation != None:
            x = self.node_to_global_aggregation(x)
        if self.global_update != None:
            x=self.global_update(x)

        #Oversmoothing monitoring of the forward pass
        x = self.dirichlet_energy(x)

        return x
    
    def __str__(self):
        return f'GN unit - {self.name} :\n\nedge_update :\t{self.edge_update}\n edge to node aggregation:\t{self.edge_to_node_aggregation}\n node update:\t{self.node_update}\nedge_to_global_aggregation :\t {self.edge_to_global_aggregation}\nnode_to_global_aggregation :\t{self.node_to_global_aggregation}\nglobal update:\t{self.global_update}'
            
    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        if self.edge_update != None:
            x=self.edge_update.update_gradients_recap_files(epoch)
        if self.edge_to_node_aggregation != None:
            x=self.edge_to_node_aggregation.update_gradients_recap_files(epoch)
        if self.node_update != None:
            x=self.node_update.update_gradients_recap_files(epoch)
        if self.edge_to_global_aggregation != None:
            x = self.edge_to_global_aggregation.update_gradients_recap_files(epoch)
        if self.node_to_global_aggregation != None:
            x = self.node_to_global_aggregation.update_gradients_recap_files(epoch)
        if self.global_update != None:
            x=self.global_update.update_gradients_recap_files(epoch)

    def update_parameters_recap_files(self, epoch):
        if self.edge_update != None:
            x=self.edge_update.update_parameters_recap_files(epoch)
        if self.edge_to_node_aggregation != None:
            x=self.edge_to_node_aggregation.update_parameters_recap_files(epoch)
        if self.node_update != None:
            x=self.node_update.update_parameters_recap_files(epoch)
        if self.edge_to_global_aggregation != None:
            x = self.edge_to_global_aggregation.update_parameters_recap_files(epoch)
        if self.node_to_global_aggregation != None:
            x = self.node_to_global_aggregation.update_parameters_recap_files(epoch)
        if self.global_update != None:
            x=self.global_update.update_parameters_recap_files(epoch)

    