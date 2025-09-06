from torch import nn
import importlib
import os

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.replace('processor', '')

Meta_layer = importlib.import_module(current_directory+'meta_layer')


class Processor(nn.Module):
    def __init__(self, processor_blocks, shared_weights):
        super().__init__()
        self.processor_blocks = processor_blocks
        self.shared_weights = shared_weights

    def forward(self, x):
        self.steps_dirichlet_energies = []
        for processor_block in self.processor_blocks:
            x = processor_block(x)
            self.steps_dirichlet_energies.append(processor_block.meta_layer.steps_dirichlet_energies + [x.y.clone().detach().item()])

        return x

    def __str__(self):
        mes = 'Processor :\n\n'
        for index, processor_block in enumerate(self.processor_blocks):
            mes += f'Block {index} :\n{processor_block}\n'
        return mes

    
    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        if self.shared_weights:
            self.processor_blocks[0].update_gradients_recap_files(epoch)
            
        else:
            for processor_block in self.processor_blocks:
                processor_block.update_gradients_recap_files(epoch)
        

    def update_parameters_recap_files(self, epoch):
        if self.shared_weights:
            self.processor_blocks[0].update_parameters_recap_files(epoch)
            
        else:
            for processor_block in self.processor_blocks:
                processor_block.update_parameters_recap_files(epoch)



################
################
################
#Processor block
################
################
################

class Processor_block(nn.Module):
    def __init__(self, meta_layer, dirichlet_energy):
        super().__init__()
        self.meta_layer = meta_layer

        #Oversmoothing monitoring
        self.dirichlet_energy = dirichlet_energy


    def forward(self, x):
        x_residual = x.clone()
        x_residual = self.meta_layer(x_residual)
        x.x = x.x + x_residual.x
        x.edge_attr = x.edge_attr + x_residual.edge_attr
        x = self.dirichlet_energy(x)
        return x

    def __str__(self):
        return f'Residual GN with meta layer :\n{self.meta_layer}'

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.meta_layer.update_gradients_recap_files(epoch)
        

    def update_parameters_recap_files(self, epoch):
        self.meta_layer.update_parameters_recap_files(epoch)

    

############################
#Processor creation function
############################

def create_processor(processor_config, dirichlet_energy):
    processor_saving_folder_path = os.path.join(processor_config['model_saving_folder_path'], 'Processor')
    os.makedirs(processor_saving_folder_path, exist_ok = True)

    meta_layer_config = processor_config['meta_layer']
    meta_layer_config['node_latent_space_size'] = processor_config['node_latent_space_size']
    meta_layer_config['activation'] = processor_config['activation']

    meta_layer_config['track_parameters'] = processor_config['track_parameters']
    meta_layer_config['track_gradients'] = processor_config['track_gradients']


    if processor_config['shared_weights']:
        meta_layer_config['name'] = 'Shared_weights_meta_layer'
        meta_layer_config['saving_folder_path'] = os.path.join(processor_saving_folder_path, meta_layer_config['name'])

        meta_layer = Meta_layer.create_meta_layer(meta_layer_config, dirichlet_energy)
        processor_block = Processor_block(meta_layer, dirichlet_energy)
        processor_blocks = nn.ModuleList([processor_block for i in range(processor_config['passes_number'])])
        return Processor(processor_blocks, processor_config['shared_weights'])

    processor_blocks = []
    for i in range(processor_config['passes_number']):
        meta_layer_config['name'] = f'Meta_layer_{i}'
        meta_layer_config['saving_folder_path'] = os.path.join(processor_saving_folder_path, meta_layer_config['name'])
        meta_layer = Meta_layer.create_meta_layer(meta_layer_config, dirichlet_energy)
        processor_block = Processor_block(meta_layer, dirichlet_energy)
        processor_blocks.append(processor_block)
    processor_blocks = nn.ModuleList(processor_blocks)
    return Processor(processor_blocks, processor_config['shared_weights'])
