from torch import nn
import importlib
import os

current_directory = __name__
current_directory = current_directory.replace('__main__', '')
current_directory = current_directory.replace('meta_layer', '')

FCNN = importlib.import_module(current_directory+'Classic_blocks.FCNN')
GN = importlib.import_module(current_directory+'Classic_blocks.GN')
Meta_layer_objects = importlib.import_module(current_directory+'meta_layer_objects')

class Meta_layer(nn.Module):
    def __init__(self, gn_unit, passes_number):
        super().__init__()
        self.gn_unit = gn_unit
        self.passes_number = passes_number
    
    def forward(self, x):
        self.steps_dirichlet_energies = []
        for i in range(self.passes_number):
            x = self.gn_unit(x)
            self.steps_dirichlet_energies.append(x.y.clone().detach().item())
        return x

    def __str__(self):
        return f'Meta layer :\nPasses number : {self.passes_number}\nGN unit : {self.gn_unit}'


    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.gn_unit.update_gradients_recap_files(epoch)
        
    def update_parameters_recap_files(self, epoch):
        self.gn_unit.update_parameters_recap_files(epoch)


#############################
#############################
#Meta_layer creation function 
#############################
#############################


def create_meta_layer(meta_layer_config, dirichlet_energy):
    os.makedirs(meta_layer_config['saving_folder_path'], exist_ok = True)

    edge_update_config = meta_layer_config['edge_update']
    edge_update_config['node_latent_space_size'] = meta_layer_config['node_latent_space_size']
    edge_update_config['activation'] = meta_layer_config['activation']
    edge_update_config['meta_layer_saving_folder'] = meta_layer_config['saving_folder_path']
    edge_update_config['track_parameters'] = meta_layer_config['track_parameters']
    edge_update_config['track_gradients'] = meta_layer_config['track_gradients']
    edge_update = Meta_layer_objects.create_edge_update(edge_update_config)

    edge_to_node_aggregation = Meta_layer_objects.create_edge_to_node_aggregation()

    node_update_config = meta_layer_config['node_update']
    node_update_config['node_latent_space_size'] = meta_layer_config['node_latent_space_size']
    node_update_config['activation'] = meta_layer_config['activation']
    node_update_config['meta_layer_saving_folder'] = meta_layer_config['saving_folder_path']
    node_update_config['track_parameters'] = meta_layer_config['track_parameters']
    node_update_config['track_gradients'] = meta_layer_config['track_gradients']
    node_update = Meta_layer_objects.create_node_update(node_update_config)

    name = meta_layer_config['name'] + '_gn_unit'
    
    gn_unit = GN.GN(name = name, dirichlet_energy = dirichlet_energy, edge_update = edge_update, edge_to_node_aggregation = edge_to_node_aggregation, node_update = node_update)

    return Meta_layer(gn_unit, meta_layer_config['passes_number'])


