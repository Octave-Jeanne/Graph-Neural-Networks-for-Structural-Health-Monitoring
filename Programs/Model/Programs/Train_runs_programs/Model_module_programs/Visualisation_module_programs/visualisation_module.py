import importlib
import os

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('visualisation_module')

Distribution_visualisation_module = importlib.import_module(current_directory+'distribution_visualisation_module')
Field_visualisation_module = importlib.import_module(current_directory+'field_visualisation_module')


class Visualisation_module():
    def __init__(self, field_visualisation_module, distribution_visualisation_module):
        
        self.field_visualisation_module = field_visualisation_module
        self.distribution_visualisation_module = distribution_visualisation_module

    def train_step_visualisation(self, input_data, output_data, ground_truth, data_index, epoch, logger):
        self.field_visualisation_module.train_step_visualisation(input_data, output_data, ground_truth, data_index, epoch, logger)

    def validation_step_visualisation(self, input_data, output_data, ground_truth, data_index, epoch, logger):
        self.field_visualisation_module.validation_step_visualisation(input_data, output_data, ground_truth, data_index, epoch, logger)

    def end_epoch_visualisation(self, epoch, logger):
        self.distribution_visualisation_module.end_epoch_visualisation(epoch, logger)
        

    def fit_end_visualisation(self, logger):
        self.field_visualisation_module.fit_end_visualisation(logger)
        self.distribution_visualisation_module.fit_end_distribution_visualisation(logger)
        

def create_visualisation_module(visualisation_module_config):
    visualisation_saving_folder_path = visualisation_module_config['visualisation_saving_folder_path']
    os.makedirs(visualisation_saving_folder_path, exist_ok = True)

    field_visualisation_saving_folder_path = os.path.join(visualisation_saving_folder_path, 'Field')
    track_input = visualisation_module_config['track_input']
    track_ground_truth = visualisation_module_config['track_ground_truth']
    track_prediction = visualisation_module_config['track_prediction']
    track_error = visualisation_module_config['track_error']
    field_visualisation_config = {'field_visualisation_saving_folder_path' : field_visualisation_saving_folder_path,
                                    'track_input' : track_input,
                                    'track_ground_truth' : track_ground_truth,
                                    'track_prediction' : track_prediction,
                                    'track_error' : track_error}
    field_visualisation_module = Field_visualisation_module.create_field_visualisation_module(field_visualisation_config)

    distribution_visualisation_saving_folder_path = os.path.join(visualisation_saving_folder_path, 'Distribution')
    model_recap_folder_path = visualisation_module_config['model_recap_folder_path']
    track_parameters = visualisation_module_config['track_parameters']
    track_gradients = visualisation_module_config['track_gradients']
    track_dirichlet_energy = visualisation_module_config['track_dirichlet_energy']
    distribution_visualisation_config = {'distribution_visualisation_saving_folder_path' : distribution_visualisation_saving_folder_path,
                                            'model_recap_folder_path' : model_recap_folder_path,
                                            'track_parameters' : track_parameters,
                                            'track_gradients' : track_gradients,
                                            'track_dirichlet_energy' : track_dirichlet_energy}
    distribution_visualisation_module = Distribution_visualisation_module.create_distribution_visualisation_module(distribution_visualisation_config)

    return Visualisation_module(field_visualisation_module, distribution_visualisation_module)