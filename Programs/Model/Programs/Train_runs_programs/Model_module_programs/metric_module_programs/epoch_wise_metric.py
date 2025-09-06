import os
import csv
import importlib

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('epoch_wise_metric')

Epoch_wise_metric_functions = importlib.import_module(current_directory+'epoch_wise_metric_functions')


class Epoch_wise_metric():
    def __init__(self, metric_function, metric_recap_folder_path, track):
        self.metric_function = metric_function
        self.track = track
        self.initialize_recap_file(metric_recap_folder_path, metric_function)
        
    #Create the file direction and write the headings
    def initialize_recap_file(self, metric_recap_folder_path, metric_function):
        if self.track:
            os.makedirs(metric_recap_folder_path, exist_ok = True)
            self.recap_file_path = os.path.join(metric_recap_folder_path, f'{metric_function}_recap.csv')
            with open(self.recap_file_path, mode = 'w', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow(['epoch', 'metric']) 

    #Compute the metric and write it in the recap file
    def end_epoch_step_processing(self, metric_function_args, epoch): #metric_function_args contains the arguments necessary to compute the metric
        metric = self.metric_function.compute_metric(metric_function_args)
        self.update_recap_file(epoch, metric)
        return metric

    #Write the metric in the recap file
    def update_recap_file(self, epoch, metric):
        if self.track:
            with open(self.recap_file_path, mode = 'a', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow([epoch, metric])

##################
#Creation function
##################

def create_epoch_wise_metrics(metric_module_config):
    
    metric_module_folder_path = metric_module_config['metric_module_folder_path']

    avg_train_loss_function = Epoch_wise_metric_functions.Metric_avg('train_loss')
    avg_train_loss_recap_folder_path = os.path.join(metric_module_folder_path, 'Avg_train_loss')
    track_avg_train_loss = metric_module_config['epoch_wise_metrics']['avg_train_loss']['track']
    avg_train_loss = Epoch_wise_metric(avg_train_loss_function, avg_train_loss_recap_folder_path, track_avg_train_loss)

    avg_validation_loss_function = Epoch_wise_metric_functions.Metric_avg('validation_loss')
    avg_validation_loss_recap_folder_path = os.path.join(metric_module_folder_path, 'Avg_validation_loss')
    track_avg_validation_loss = metric_module_config['epoch_wise_metrics']['avg_validation_loss']['track']
    avg_validation_loss = Epoch_wise_metric(avg_validation_loss_function, avg_validation_loss_recap_folder_path, track_avg_validation_loss)

    progress_default_value = metric_module_config['epoch_wise_metrics']['progress']['progress_default_value']
    train_loss_sequence_length = metric_module_config['epoch_wise_metrics']['progress']['train_loss_sequence_length']
    track_progress = metric_module_config['epoch_wise_metrics']['progress']['track']
    progress_function = Epoch_wise_metric_functions.Progress(progress_default_value, train_loss_sequence_length)
    progress_recap_folder_path = os.path.join(metric_module_folder_path, 'Progress')
    progress = Epoch_wise_metric(progress_function, progress_recap_folder_path, track_progress)
    
    generalization_loss_function = Epoch_wise_metric_functions.Generalization_loss()
    generalization_loss_recap_folder_path = os.path.join(metric_module_folder_path, 'Generalization_loss')
    track_generalization_loss = metric_module_config['epoch_wise_metrics']['generalization_loss']['track']
    generalization_loss = Epoch_wise_metric(generalization_loss_function, generalization_loss_recap_folder_path, track_generalization_loss)

    generalization_loss_progress_ratio_default_value = metric_module_config['epoch_wise_metrics']['generalization_loss_progress_ratio']['generalization_loss_progress_ratio_default_value']
    generalization_loss_progress_ratio_function = Epoch_wise_metric_functions.Generalization_loss_progress_ratio(generalization_loss_progress_ratio_default_value)
    generalization_loss_progress_ratio_recap_folder_path = os.path.join(metric_module_folder_path, 'Generalization_loss_progress_ratio')
    track_generalization_loss_progress_ratio = metric_module_config['epoch_wise_metrics']['generalization_loss_progress_ratio']['track']
    generalization_loss_progress_ratio = Epoch_wise_metric(generalization_loss_progress_ratio_function, generalization_loss_progress_ratio_recap_folder_path, track_generalization_loss_progress_ratio)
    
    return avg_train_loss, avg_validation_loss, progress, generalization_loss, generalization_loss_progress_ratio

    