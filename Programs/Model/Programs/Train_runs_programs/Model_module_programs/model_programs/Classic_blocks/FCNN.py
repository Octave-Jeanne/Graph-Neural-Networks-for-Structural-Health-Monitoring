import torch
from torch import nn
import os
import importlib

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.replace('FCNN', '')

Layer = importlib.import_module(current_directory+'FCNN_layer')

class FCNN(nn.Module):
    def __init__(self,layer_structure, activation, block_saving_folder, name, track_parameters, track_gradients):
        super().__init__()
        self.name = name
        FCNN_saving_folder = os.path.join(block_saving_folder, name)
        self.layers = nn.ModuleList([Layer.Layer(layer_size, layer_structure[layer_index+1], activation, layer_index, FCNN_saving_folder, track_parameters, track_gradients) for layer_index, layer_size in enumerate(layer_structure[:-1])])
        
    
    def forward(self,x):
        for layer in self.layers:
            x = layer(x)
        return x

    def __str__(self):
        mes = f'FCNN - {self.name} :\n'
        for layer in self.layers:
            mes += f'\n{layer}'
        return mes

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        for layer in self.layers:
            layer.update_gradients_recap_file(epoch)

    def update_parameters_recap_files(self, epoch):
        for layer in self.layers:
            layer.update_parameters_recap_file(epoch)
    
    
    

    

