from torch import nn
import torch
import importlib
import os
import csv

###################################
#Custom objects and function import
###################################

#These lines ensure that the import is robust to changes in the files
#where the code is run 
current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('model')

Encoder_objects = importlib.import_module(current_directory+'encoder_objects')
Decoder_objects = importlib.import_module(current_directory+'decoder_objects')
Dirichlet_energy = importlib.import_module(current_directory+'dirichlet_energy')
Processor = importlib.import_module(current_directory+'processor')


Scaled_activation = importlib.import_module(current_directory+'scaled_activation')


class Model(nn.Module):
    def __init__(self, encoder, processor, decoder, saving_folder_path):
        super().__init__()
        self.encoder = encoder
        self.processor = processor
        self.decoder = decoder
        
        self.init_dirichlet_energy_recap_files(saving_folder_path)

    def forward(self, x):
        x = self.encoder(x)
        self.encoder_dirichlet_energy_value = x.y.clone().detach().item()

        x = self.processor(x)
        self.processor_steps_dirichlet_energies = self.processor.steps_dirichlet_energies

        x = self.decoder(x)
        self.decoder_dirichlet_energy_value = x.y.clone().detach().item()

        return x
    
    def __str__(self):
        return f'Model :\n\nEncoder :\t{self.encoder}\nProcessor :\t{self.processor}\nDecoder :\t{self.decoder}'

    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def update_gradients_recap_files(self, epoch):
        self.encoder.update_gradients_recap_files(epoch)
        self.processor.update_gradients_recap_files(epoch)
        self.decoder.update_gradients_recap_files(epoch)

    def update_parameters_recap_files(self, epoch):
        self.encoder.update_parameters_recap_files(epoch)
        self.processor.update_parameters_recap_files(epoch)
        self.decoder.update_parameters_recap_files(epoch)

    ##################################
    #Dirichlet Energy tracking methods
    ##################################

    def init_dirichlet_energy_recap_files(self, saving_folder_path):
      headings = ['Epoch', 'Dirichlet_energy']
      self.dirichlet_energy_recap_saving_folder_path = os.path.join(saving_folder_path, 'Dirichlet_energy_recaps')
      os.makedirs(self.dirichlet_energy_recap_saving_folder_path, exist_ok = True)

      for stage in ['Train', 'Validation']:
        encoder_dirichlet_energy_recap_folder_path = os.path.join(self.dirichlet_energy_recap_saving_folder_path, 'Encoder')
        os.makedirs(encoder_dirichlet_energy_recap_folder_path, exist_ok = True)

        encoder_dirichlet_energy_recap_file_path = os.path.join(encoder_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
        with open(encoder_dirichlet_energy_recap_file_path, mode = 'w') as file:
          writer = csv.writer(file)
          writer.writerow(headings)

        processor_dirichlet_energy_recap_folder_path = os.path.join(self.dirichlet_energy_recap_saving_folder_path, 'Processor')
        os.makedirs(processor_dirichlet_energy_recap_folder_path, exist_ok = True)

        for processor_block_index, processor_block in enumerate(self.processor.processor_blocks):
          processor_block_dirichlet_energy_recap_folder_path = os.path.join(processor_dirichlet_energy_recap_folder_path, f'Block_{processor_block_index}')
          os.makedirs(processor_block_dirichlet_energy_recap_folder_path, exist_ok = True)

          for meta_layer_pass_index in range(processor_block.meta_layer.passes_number):
            
            meta_layer_dirichlet_energy_recap_folder_path = os.path.join(processor_block_dirichlet_energy_recap_folder_path, f'Meta_layer_pass_{meta_layer_pass_index}')
            os.makedirs(meta_layer_dirichlet_energy_recap_folder_path, exist_ok = True)

            meta_layer_dirichlet_energy_recap_file_path = os.path.join(meta_layer_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
            with open(meta_layer_dirichlet_energy_recap_file_path, mode = 'w') as file:
              writer = csv.writer(file)
              writer.writerow(headings)

          processor_block_out_dirichlet_energy_recap_folder_path = os.path.join(processor_block_dirichlet_energy_recap_folder_path, f'Block_output')
          os.makedirs(processor_block_out_dirichlet_energy_recap_folder_path, exist_ok = True)

          processor_block_out_dirichlet_energy_recap_file_path = os.path.join(processor_block_out_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
          with open(processor_block_out_dirichlet_energy_recap_file_path, mode = 'w') as file:
              writer = csv.writer(file)
              writer.writerow(headings)

            
        decoder_dirichlet_energy_recap_folder_path = os.path.join(self.dirichlet_energy_recap_saving_folder_path, 'Decoder')
        os.makedirs(decoder_dirichlet_energy_recap_folder_path, exist_ok = True)

        decoder_dirichlet_energy_recap_file_path = os.path.join(decoder_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
        with open(decoder_dirichlet_energy_recap_file_path, mode = 'w') as file:
          writer = csv.writer(file)
          writer.writerow(headings)

      


    def update_dirichlet_energy_recap_files(self, stage, epoch):
      encoder_dirichlet_energy_recap_folder_path = os.path.join(self.dirichlet_energy_recap_saving_folder_path, 'Encoder')
      encoder_dirichlet_energy_recap_file_path = os.path.join(encoder_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
      with open(encoder_dirichlet_energy_recap_file_path, mode = 'a') as file:
        writer = csv.writer(file)
        row = [epoch, self.encoder_dirichlet_energy_value]
        writer.writerow(row)

      processor_dirichlet_energy_recap_folder_path = os.path.join(self.dirichlet_energy_recap_saving_folder_path, 'Processor')
      for processor_block_index, processor_block in enumerate(self.processor.processor_blocks):
        processor_block_dirichlet_energy_recap_folder_path = os.path.join(processor_dirichlet_energy_recap_folder_path, f'Block_{processor_block_index}')
        for meta_layer_pass_index in range(processor_block.meta_layer.passes_number):
          meta_layer_dirichlet_energy_recap_folder_path = os.path.join(processor_block_dirichlet_energy_recap_folder_path, f'Meta_layer_pass_{meta_layer_pass_index}')
          meta_layer_dirichlet_energy_recap_file_path = os.path.join(meta_layer_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
          with open(meta_layer_dirichlet_energy_recap_file_path, mode = 'a') as file:
            writer = csv.writer(file)
            row = [epoch, self.processor_steps_dirichlet_energies[processor_block_index][meta_layer_pass_index]]
            writer.writerow(row)

        processor_block_out_dirichlet_energy_recap_folder_path = os.path.join(processor_block_dirichlet_energy_recap_folder_path, f'Block_output')
        processor_block_out_dirichlet_energy_recap_file_path = os.path.join(processor_block_out_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
        with open(processor_block_out_dirichlet_energy_recap_file_path, mode = 'a') as file:
            writer = csv.writer(file)
            row = [epoch, self.processor_steps_dirichlet_energies[processor_block_index][-1]]
            writer.writerow(row)

      decoder_dirichlet_energy_recap_folder_path = os.path.join(self.dirichlet_energy_recap_saving_folder_path, 'Decoder')
      decoder_dirichlet_energy_recap_file_path = os.path.join(decoder_dirichlet_energy_recap_folder_path, f'{stage}_dirichlet_energy_recap.csv')
      with open(decoder_dirichlet_energy_recap_file_path, mode = 'a') as file:
        writer = csv.writer(file)
        row = [epoch, self.decoder_dirichlet_energy_value]
        writer.writerow(row)
    

#########################
#Model creation functions
#########################

def create_model(model_config):
    dirichlet_energy = Dirichlet_energy.Dirichlet_energy()

    track_parameters = model_config['track_parameters']
    track_gradients = model_config['track_gradients']
    activation = Scaled_activation.create_scaled_activation(model_config['activation_name'], model_config['activation_scaling_parameter'])

    #Making model related direction
    os.makedirs(model_config['model_saving_folder_path'], exist_ok = True)

    #Encoder creation
    encoder_config = model_config['encoder']
    encoder_config['model_saving_folder_path'] = model_config['model_saving_folder_path']
    encoder_config['node_latent_space_size'] = model_config['node_latent_space_size']
    encoder_config['activation'] = activation
    encoder_config['track_parameters'] = track_parameters
    encoder_config['track_gradients'] = track_gradients
    

    encoder = Encoder_objects.create_encoder(encoder_config, dirichlet_energy)

    #Processor creation
    processor_config = model_config['processor']
    processor_config['model_saving_folder_path'] = model_config['model_saving_folder_path']
    processor_config['node_latent_space_size'] = model_config['node_latent_space_size']
    processor_config['activation'] = activation
    processor_config['track_parameters'] = track_parameters
    processor_config['track_gradients'] = track_gradients
    processor = Processor.create_processor(processor_config, dirichlet_energy)
    

    #Decoder creation
    decoder_config = model_config['decoder']
    decoder_config['model_saving_folder_path'] = model_config['model_saving_folder_path']
    decoder_config['node_latent_space_size'] = model_config['node_latent_space_size']
    decoder_config['activation'] = activation
    decoder_config['track_parameters'] = track_parameters
    decoder_config['track_gradients'] = track_gradients
    decoder = Decoder_objects.create_decoder(decoder_config, dirichlet_energy)


    #Full model creation
    return Model(encoder, processor, decoder, model_config['model_saving_folder_path'])


if __name__ == '__main__':
    
    model_saving_folder_path = os.path.join('/teamspace/studios/this_studio', 'Test_model_creation_shared_weights')

    from torch import nn

    model_config = {

    'activation_name': 'Sigmoid',
    'activation_scaling_parameter': 1,
    'model_saving_folder_path': model_saving_folder_path,

    'node_latent_space_size': 50,
    'encoder':{
      'fcnn_depth': 4,
      'number_node_features_input_graph': 2
    },

    'processor':{
      'shared_weights' : True,
      'passes_number': 12,
      'meta_layer':
        {'passes_number': 12,
        'edge_update':
          {'fcnn_depth': 4},
        'node_update': {
          'fcnn_depth': 4}}},

    'decoder' : {
      'fcnn_depth': 4,
      'number_edge_features_output_graph': 1},
    }
    




    model = create_model(model_config)
    print(model)
    from torch_geometric.data import Data
    node_feature = torch.tensor([[1,1] for i in range(3)], dtype = torch.float32)
    edge_index = torch.tensor([[1,2,3],
                                [2,3,1]])
    ground_truth = torch.tensor([1 for  i in range(3)], dtype = torch.float32)
    X = Data(x = node_feature, edge_attr = torch.tensor([]), edge_index = edge_index)
    pred = model(X)
    model.update_dirichlet_energy_recap_files('Train', 0)
    model.update_dirichlet_energy_recap_files('Validation', 0)

    loss_fn = nn.MSELoss()
    J = loss_fn(pred.x, ground_truth)
    J.backward()  
    model.update_gradients_recap_files(0)
    model.update_parameters_recap_files(0)