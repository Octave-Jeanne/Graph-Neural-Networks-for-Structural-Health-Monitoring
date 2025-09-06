import torch
from torch import nn
from torchvision.transforms import ToTensor
import importlib
import os

###################################
#Custom objects and function import
###################################

#These lines ensure that the import is robust to changes in the files
#where the code is run 
current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('encoder_objects')

FCNN = importlib.import_module(current_directory+'Classic_blocks.FCNN')
GN = importlib.import_module(current_directory+'Classic_blocks.GN')

##########################
#Encoder GN unit functions
##########################

class Encoder_edge_update(nn.Module):
    def __init__(self, node_latent_space_size):
        super().__init__()
        self.node_latent_space_size = node_latent_space_size
        
    def forward(self,x):
        device = x.x.device
        x.edge_attr = torch.zeros((len(x.edge_index[0]), self.node_latent_space_size), requires_grad= True).to(device)
        return x
    
    def __str__(self):
        return f'Edge update : assign a nul vector with correct dimension to the edges'

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        pass

    def update_parameters_recap_files(self, epoch):
        pass



class Encoder_nodes_update(nn.Module):
    def __init__(self, fcnn):
        super().__init__()
        self.fcnn = fcnn
        
    def forward(self,x):
        x.x = self.fcnn(x.x)
        return x
    
    def __str__(self):
        return f'Node update : {self.fcnn}'

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.fcnn.update_gradients_recap_files(epoch)

    def update_parameters_recap_files(self, epoch):
        self.fcnn.update_parameters_recap_files(epoch)


##########################
#Encoder creation function
##########################

def create_encoder(encoder_config, dirichlet_energy):
    number_node_features_input_graph = encoder_config['number_node_features_input_graph']
    node_latent_space_size = encoder_config['node_latent_space_size']
    fcnn_depth = encoder_config['fcnn_depth']
    activation = encoder_config['activation']
    
    track_parameters = encoder_config['track_parameters']
    track_gradients = encoder_config['track_gradients']

    encoder_saving_folder_path = os.path.join(encoder_config['model_saving_folder_path'], 'Encoder')
    os.makedirs(encoder_saving_folder_path, exist_ok = True)

    encoder_edge_update = Encoder_edge_update(node_latent_space_size)

    layer_structure = [number_node_features_input_graph + i*(node_latent_space_size - number_node_features_input_graph)/(fcnn_depth - 1) for i in range(fcnn_depth)]
    fcnn = FCNN.FCNN(layer_structure, activation, encoder_saving_folder_path, 'Node_update_FCNN', track_parameters, track_gradients)
    encoder_node_update = Encoder_nodes_update(fcnn)
    
    return GN.GN(name = 'Encoder', dirichlet_energy = dirichlet_energy, edge_update = encoder_edge_update, node_update = encoder_node_update)
     

