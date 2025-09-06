from torch import nn
import torch
from torch_scatter import scatter_add

import importlib

current_directory = __name__
current_directory = current_directory.replace('__main__', '')
current_directory = current_directory.replace('meta_layer_objects', '')

FCNN = importlib.import_module(current_directory+'Classic_blocks.FCNN')

#######################
#######################
#Meta layer Edge_update 
#######################
#######################

class Edge_update(nn.Module):
    def __init__(self, fcnn):
        super().__init__()
        self.fcnn = fcnn
        
        
    def forward(self,x): 
        # Ensure the input tensors are on the same device
        device = x.x.device

        # Ensure x.edge_attr is properly initialized with requires_grad=True if it is empty
        if x.edge_attr.numel() == 0:  # More robust check for empty tensor
            x.edge_attr = torch.zeros((x.x[x.edge_index[1] - 1]).size(), requires_grad=True, device=device)

        # First edge feature concatenation and processing
        edge_feature_1 = torch.cat((x.x[x.edge_index[1] - 1].to(device), x.x[x.edge_index[0] - 1].to(device)), dim=1)
        edge_feature_1 = torch.cat((x.edge_attr.to(device), edge_feature_1), dim=1)
        edge_feature_1 = self.fcnn(edge_feature_1)

        # Second edge feature concatenation and processing
        edge_feature_2 = torch.cat((x.x[x.edge_index[0] - 1].to(device), x.x[x.edge_index[1] - 1].to(device)), dim=1)
        edge_feature_2 = torch.cat((x.edge_attr.to(device), edge_feature_2), dim=1)
        edge_feature_2 = self.fcnn(edge_feature_2)

        # Averaging edge features and updating x.edge_attr
        x.edge_attr = 0.5 * (edge_feature_1 + edge_feature_2)

        return x
    
    def __str__(self):
        return f'Edge update : \n\n Concatenate the node info\nProcess them with : \n{str(self.fcnn)}'

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.fcnn.update_gradients_recap_files(epoch)

    def update_parameters_recap_files(self, epoch):
        self.fcnn.update_parameters_recap_files(epoch)

##############################
#Edge_update creation function
##############################

def create_edge_update(edge_update_config):
    track_parameters = edge_update_config['track_parameters']
    track_gradients = edge_update_config['track_gradients']

    node_latent_space_size = edge_update_config['node_latent_space_size']
    fcnn_depth = edge_update_config['fcnn_depth']
    fcnn_name = 'Edge_update_FCNN'
    activation = edge_update_config['activation']
    meta_layer_saving_folder = edge_update_config['meta_layer_saving_folder']
    name = 'Edge_update'
    layer_structure = [int(3*node_latent_space_size + i*(node_latent_space_size - 3*node_latent_space_size)/(fcnn_depth - 1)) for i in range(fcnn_depth)]
    fcnn = FCNN.FCNN(layer_structure, activation, meta_layer_saving_folder, name, track_parameters, track_gradients)
    return Edge_update(fcnn)

####################################
####################################
#Meta layer Edge_to_node_aggregation 
####################################
####################################

class Edge_to_node_aggregation(nn.Module):
    def __init__(self):
        super().__init__()
        
    def forward(self,x):
        # for i in range(len(x.x)):
        #     for j in range(len(x.edge_index[0])):
        #         #If the edge points toward the considered node then add the edge attribute to the considered node
        #         if x.edge_index[1,j] == i:
        #             x.x[i,:]+=x.edge_attr[j,:]
        
        #The following line do the same thing as the upper commented line 
        #with less computationnal cost
        
        #Create a mask matrice whose product with the edge attribute matrice will
        #be a matrix with each column being the sum of the attribute of the edge 
        #pointing towards the node associated with that column
        
        #device = x.edge_index[1].device     # Ensure that arrange_tensor is on the same device (CPU or GPU) that x.edge_index[1], x.edge_index[0] and x.x
        #arrange_tensor = torch.arange(x.num_nodes, device=device).unsqueeze(1)
        #mask_0 = x.edge_index[0] == arrange_tensor
        #mask_1 = x.edge_index[1] == arrange_tensor
        #x.x = x.x + torch.matmul(mask_0.float(), x.edge_attr)
        #x.x = x.x + torch.matmul(mask_1.float(), x.edge_attr) 
        
        # Accumulate edge attributes into node features

        x.x = scatter_add(x.edge_attr, x.edge_index[1] - 1, dim=0, dim_size=x.x.size(0))
        x.x = x.x + scatter_add(x.edge_attr, x.edge_index[0] - 1, dim=0, dim_size=x.x.size(0))

        return x
    
    def __str__(self):
        return "Sum the node attributes with the attributes of the edges that they are a part of"

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    #This GN unit function do not have nay parameters
    #Thus it do not need to update any parameters or gradients recap files
    #However for coding convenience in the GN code the parameters and gradients tracking methods
    #are defined even if they do nothing

    def update_gradients_recap_files(self, epoch):
        pass

    def update_parameters_recap_files(self, epoch):
        pass

###########################################
#Edge_to_node_aggregation creation function
###########################################

def create_edge_to_node_aggregation():
    return Edge_to_node_aggregation()

#######################
#######################
#Meta layer Node_update 
#######################
#######################

class Node_update(nn.Module):
    def __init__(self, fcnn):
        super().__init__()
        self.fcnn = fcnn
    
    def forward(self,x):
        x.x = self.fcnn(x.x)
        return x
    
    def __str__(self):
        return f'Processor node update : \n\n{self.fcnn}'

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.fcnn.update_gradients_recap_files(epoch)

    def update_parameters_recap_files(self, epoch):
        self.fcnn.update_parameters_recap_files(epoch)

#############################
#Node_update creation function
##############################

def create_node_update(node_update_config):
    track_parameters = node_update_config['track_parameters']
    track_gradients = node_update_config['track_gradients']
    node_latent_space_size = node_update_config['node_latent_space_size']
    fcnn_depth = node_update_config['fcnn_depth']
    activation = node_update_config['activation']
    meta_layer_saving_folder = node_update_config['meta_layer_saving_folder']
    
    layer_structure = [node_latent_space_size for i in range(fcnn_depth)]
    name =  'Node_update_FCNN'
    fcnn = FCNN.FCNN(layer_structure, activation, meta_layer_saving_folder, name, track_parameters, track_gradients)
    return Node_update(fcnn)

    