import os
import importlib

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('metric_module')

Epoch_wise_metric_functions = importlib.import_module(current_directory+'epoch_wise_metric_functions')
Epoch_wise_metric = importlib.import_module(current_directory+'epoch_wise_metric')
Step_wise_metric = importlib.import_module(current_directory+'step_wise_metric')

class Metric_module():
    def __init__(self, metric_module_folder_path, error_metrics, regularization_metrics, loss, avg_train_loss, avg_validation_loss, progress, generalization_loss, generalization_loss_progress_ratio):
        os.makedirs(metric_module_folder_path, exist_ok = True)
        self.error_metrics = error_metrics
        self.regularization_metrics = regularization_metrics
        self.loss = loss
        self.avg_train_loss = avg_train_loss
        self.avg_validation_loss = avg_validation_loss
        self.progress = progress 
        self.generalization_loss = generalization_loss
        self.generalization_loss_progress_ratio = generalization_loss_progress_ratio
    
    #Compute and save every step wise metrics in the context of training
    def train_step_metric_processing(self, predictions, ground_truths, model, epoch):
        metrics = {}
        for error_metric in self.error_metrics:
            metrics[f'train_{error_metric.metric_function}'] = error_metric.train_step_processing([predictions, ground_truths], epoch)
        
        for regularization_metric in self.regularization_metrics:
            metrics[f'train_{regularization_metric.metric_function}'] = regularization_metric.train_step_processing(model, epoch)

        metrics['train_loss'] = self.loss.train_step_processing(metrics, epoch)

        return metrics

    #Compute and save every step wise metrics in the context of validation
    def validation_step_metric_processing(self, predictions, ground_truths, model, epoch):
        metrics = {}
        for error_metric in self.error_metrics:
            metrics[f'validation_{error_metric.metric_function}'] = error_metric.validation_step_processing([predictions, ground_truths], epoch)
        
        for regularization_metric in self.regularization_metrics:
            metrics[f'validation_{regularization_metric.metric_function}'] = regularization_metric.validation_step_processing(model, epoch)

        metrics['validation_loss'] = self.loss.validation_step_processing(metrics, epoch)

        return metrics

    #Compute and save every epoch wise metrics
    def epoch_metric_processing(self, epoch):
        train_loss_values, validation_loss_values = self.loss.get_epoch_memory()
        avg_train_loss = self.avg_train_loss.end_epoch_step_processing(train_loss_values, epoch)
        avg_validation_loss = self.avg_validation_loss.end_epoch_step_processing(validation_loss_values, epoch)

        progress = self.progress.end_epoch_step_processing(avg_train_loss, epoch)
        generalization_loss = self.generalization_loss.end_epoch_step_processing(avg_validation_loss, epoch)
        generalization_loss_progress_ratio = self.generalization_loss_progress_ratio.end_epoch_step_processing([generalization_loss, progress], epoch)
        return {'avg_train_loss' : avg_train_loss, 'avg_validation_loss' : avg_validation_loss, 'progress' : progress, 'generalization_loss' : generalization_loss, 'generalization_loss_progress_ratio' : generalization_loss_progress_ratio}

################################
################################
################################
#Metric module creation function
################################
################################
################################

def create_metric_module(metric_module_config):
    error_metrics, regularization_metrics, loss = Step_wise_metric.create_step_wise_metrics(metric_module_config)
    avg_train_loss, avg_validation_loss, progress, generalization_loss, generalization_loss_progress_ratio = Epoch_wise_metric.create_epoch_wise_metrics(metric_module_config)
    metric_module_folder_path = metric_module_config['metric_module_folder_path']
    return Metric_module(metric_module_folder_path, error_metrics, regularization_metrics, loss, avg_train_loss, avg_validation_loss, progress, generalization_loss, generalization_loss_progress_ratio)

    
if __name__ == '__main__':
    metric_module_folder_path = os.path.join('/teamspace/studios/this_studio', 'Metric_module_test')
    progress_default_value = 0
    train_loss_sequence_length = 3
    generalization_loss_progress_ratio_default_value = 0

    metric_module_config = {'metric_module_folder_path' : metric_module_folder_path,
                            'progress_default_value': progress_default_value,
                            'train_loss_sequence_length' : train_loss_sequence_length,
                            'generalization_loss_progress_ratio_default_value' : generalization_loss_progress_ratio_default_value}

    metric_module = create_metric_module(metric_module_config)

    import torch
    from torch_geometric.data import Data

    x_train = torch.tensor([i for i in range(3)], dtype = torch.float32)
    x_validation = torch.tensor([2*i for i in range(3)], dtype = torch.float32)
    y = torch.tensor([0 for i in range(3)], dtype = torch.float32)
    train_prediction = Data(x = x_train, y = y)
    validation_prediction = Data(x = x_validation, y = y)

    for epoch in range(5):
        for step in range(3):
            metric_module.train_step_metric_processing(train_prediction, epoch)
            metric_module.validation_step_metric_processing(validation_prediction, epoch)
        metric_module.epoch_metric_processing()
