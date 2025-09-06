import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor
import os
import importlib

###################################
#Custom objects and function import
###################################

#These lines ensure that the import is robust to changes in the files
#where the code is run 
current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('decoder_objects')

FCNN = importlib.import_module(current_directory+'Classic_blocks.FCNN')
GN = importlib.import_module(current_directory+'Classic_blocks.GN')

##########################
#Decoder GN unit functions
##########################

class Decoder_node_update(nn.Module):
    def __init__(self, fcnn):
        super().__init__()
        self.fcnn = fcnn
    
    def forward(self,x):
        x.x = self.fcnn(x.x)
        return x
    
    def __str__(self):
        return f"Decoder node update : \n\n{self.fcnn}"

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.fcnn.update_gradients_recap_files(epoch)

    def update_parameters_recap_files(self, epoch):
        self.fcnn.update_parameters_recap_files(epoch)

##########################
#Decoder creation function
##########################

def create_decoder(decoder_config, dirichlet_energy):
    node_latent_space_size = decoder_config['node_latent_space_size']
    number_edge_features_output_graph = decoder_config['number_edge_features_output_graph']
    fcnn_depth = decoder_config['fcnn_depth']
    activation = decoder_config['activation']
    
    track_parameters = decoder_config['track_parameters']
    track_gradients = decoder_config['track_gradients']
    
    decoder_saving_folder_path = os.path.join(decoder_config['model_saving_folder_path'], 'Decoder')
    os.makedirs(decoder_saving_folder_path, exist_ok = True)

    #node_update creation
    decoder_node_update_layer_structure = [node_latent_space_size +i*(number_edge_features_output_graph - node_latent_space_size)/(fcnn_depth - 1) for i in range(fcnn_depth)]
    decoder_node_update_fcnn = FCNN.FCNN(decoder_node_update_layer_structure, activation, decoder_saving_folder_path, 'Node_update_FCNN', track_parameters, track_gradients)
    decoder_node_update = Decoder_node_update(decoder_node_update_fcnn)

    #full_decoder creation
    return GN.GN(name = 'Decoder', dirichlet_energy = dirichlet_energy, node_update = decoder_node_update)


