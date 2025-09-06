import os
import csv
import importlib

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('step_wise_metric')

Step_wise_metric_functions = importlib.import_module(current_directory+'step_wise_metric_functions')


class Step_wise_metric():
    def __init__(self, metric_function, metric_recap_folder_path, track):
        self.metric_function = metric_function
        self.train_step_metric_values = []
        self.validation_step_metric_values = []
        self.track = track
        self.initialize_recap_files(metric_recap_folder_path, metric_function)
        
        
        
    #Create the files directions and write the headings
    def initialize_recap_files(self, metric_recap_folder_path, metric_function):
        if self.track:
            os.makedirs(metric_recap_folder_path, exist_ok = True)
            self.train_recap_file_path = os.path.join(metric_recap_folder_path, f'{metric_function}_train_recap.csv')
            with open(self.train_recap_file_path, mode = 'w', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow(['epoch', 'metric'])

            self.validation_recap_file_path = os.path.join(metric_recap_folder_path, f'{metric_function}_validation_recap.csv')
            with open(self.validation_recap_file_path, mode = 'w', newline = '') as file:
                        writer = csv.writer(file)
                        writer.writerow(['epoch', 'metric'])
        
    #Compute the metric, store it for epoch wise computations and update the train recap file with it
    def train_step_processing(self, metric_function_args, epoch): #metric_function_args contains the arguments necessary to compute the metric
        metric = self.metric_function.compute_metric(metric_function_args)
        self.train_step_metric_values.append(metric.clone().detach().item())
        self.update_train_recap_file(epoch, metric.clone().detach().item())
        return metric

    #Compute the metric, store it for epoch wise computations and update the validation recap file with it
    def validation_step_processing(self, metric_function_args, epoch): #metric_function_args contains the arguments necessary to compute the metric
        metric = self.metric_function.compute_metric(metric_function_args)
        self.validation_step_metric_values.append(metric.clone().detach().item())
        self.update_validation_recap_file(epoch, metric.clone().detach().item())
        return metric

    #Write the metric value at the given epoch in a csv file
    def update_train_recap_file(self, epoch, metric):
        if self.track:
            with open(self.train_recap_file_path, mode = 'a', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow([epoch, metric])

    #Write the metric value at the given epoch in a csv file
    def update_validation_recap_file(self, epoch, metric):
        if self.track:
            with open(self.validation_recap_file_path, mode = 'a', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow([epoch, metric])

    #Give the train and validation lists of the metric values for a given epoch so that it can be used to compute an epoch wise metric
    #Clear the lists so make a distinction between the epochs
    def get_epoch_memory(self):
        #Get the metric values stored in memory
        train_step_metric_values = self.train_step_metric_values
        validation_step_metric_values = self.validation_step_metric_values

        #Clear the memory
        self.train_step_metric_values = []
        self.validation_step_metric_values = []

        return train_step_metric_values, validation_step_metric_values

    def __str__(self):
        return f'Step wise prediction metric associated with the function :\n\n{self.metric_function}'

###########################
#Step-wise metrics creation
###########################

def create_step_wise_metrics(metric_module_config):
    error_metrics_weights, error_metrics = create_error_metrics(metric_module_config)
    regularization_metrics_weights, regularization_metrics = create_regularization_metrics(metric_module_config)
    metrics_weights = error_metrics_weights | regularization_metrics_weights   # Merge the dictionnaries
    loss = create_loss(metrics_weights, metric_module_config)
    return error_metrics, regularization_metrics, loss


def create_error_metrics(metric_module_config):
    error_metrics = []
    error_metrics_weights = {}
    metric_module_folder_path = metric_module_config['metric_module_folder_path']
    for error_metric_name in metric_module_config['error_metrics'].keys():
        
        error_metric_function = assign_metric_function(metric_module_config, error_metric_name)
        error_metric_recap_folder_path = os.path.join(metric_module_folder_path, error_metric_name)
        track_error_metric = metric_module_config['error_metrics'][error_metric_name]['track']
        error_metric = Step_wise_metric(error_metric_function, error_metric_recap_folder_path, track_error_metric)
        error_metrics.append(error_metric)
        error_metrics_weights[error_metric_name] = float(metric_module_config['error_metrics'][error_metric_name]['weight'])
        
    return error_metrics_weights, error_metrics

def create_regularization_metrics(metric_module_config):
    regularization_metrics = []
    regularization_metrics_weights = {}
    metric_module_folder_path = metric_module_config['metric_module_folder_path']

    for regularization_metric_name in metric_module_config['regularization_metrics'].keys():
        
        regularization_metric_function = assign_metric_function(metric_module_config, regularization_metric_name)
        regularization_metric_recap_folder_path = os.path.join(metric_module_folder_path, regularization_metric_name)
        track_regularization_metric = metric_module_config['regularization_metrics'][regularization_metric_name]['track']
        regularization_metric = Step_wise_metric(regularization_metric_function, regularization_metric_recap_folder_path, track_regularization_metric)
        regularization_metrics.append(regularization_metric)
        regularization_metrics_weights[f'{regularization_metric_function}'] = float(metric_module_config['regularization_metrics'][regularization_metric_name]['weight'])
        
    return regularization_metrics_weights, regularization_metrics

def create_loss(metrics_weights, metric_module_config):
    metric_module_folder_path = metric_module_config['metric_module_folder_path']
    loss_function = Step_wise_metric_functions.Loss(metrics_weights)
    loss_recap_folder_path = os.path.join(metric_module_folder_path, 'Loss')
    track_loss = metric_module_config['loss']['track']
    loss = Step_wise_metric(loss_function, loss_recap_folder_path, track_loss)
    return loss


def assign_metric_function(metric_module_config, metric_name):
    if 'LP_regularization' in metric_name :
            p = metric_module_config['regularization_metrics'][metric_name]['p']
            metric_function = Step_wise_metric_functions.LP_regularization(p)

    elif metric_name in 'Graph_mse':
        metric_function = Step_wise_metric_functions.Graph_mse()
            
    elif metric_name in 'Graph_L1_error':
        metric_function = Step_wise_metric_functions.Graph_L1_error()

    return metric_function
            