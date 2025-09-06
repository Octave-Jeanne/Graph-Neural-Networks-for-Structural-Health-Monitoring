import os
import lightning as L
import time
import importlib
import torch

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('model_module')

Visualisation_module = importlib.import_module(current_directory+'Visualisation_module_programs.visualisation_module')
Model = importlib.import_module(current_directory+'model_programs.model')
Metric_module = importlib.import_module(current_directory+'metric_module_programs.metric_module')

class Model_module(L.LightningModule):
    def __init__(self,metric_module, visualisation_module, model, optimizer, max_visualisation_epoch_wait, min_visualisation_epoch_wait, scale_visualisation_epoch_wait, track_parameters, track_gradients, track_dirichlet_energy):
        super().__init__()
        self.metric_module = metric_module
        self.visualisation_module = visualisation_module
        self.model = model
        self.optimizer = optimizer
        self.max_visualisation_epoch_wait = max_visualisation_epoch_wait
        self.min_visualisation_epoch_wait = min_visualisation_epoch_wait
        self.visualisation_epoch = min_visualisation_epoch_wait
        self.scale_visualisation_epoch_wait = scale_visualisation_epoch_wait

        self.track_parameters = track_parameters
        self.track_gradients = track_gradients
        self.track_dirichlet_energy = track_dirichlet_energy

    def configure_optimizers(self):
        return self.optimizer
    

    #########################
    #Training related methods
    #########################
    
    def on_train_epoch_start(self):
        #Get the epoch start time to compute the duration of the epoch
        self.epoch_start_time = time.time()

    def training_step(self, batch, batch_idx):

        predictions = []
        ground_truths = []

        for i in range(len(batch)):
            #Extract the interesting sub-datas from the considered batch data
            input_data = batch[i].x
            ground_truth = batch[i].y
            data_index = batch[i].pos

            #Process the sub-data
            data_index = data_index.item()
            input_data_copy = input_data.clone().detach().cpu()
            ground_truth_copy = ground_truth.clone().detach().cpu()

            #Make an inference based on the input data
            prediction = self.model(input_data)
            prediction_copy = prediction.clone().detach().cpu()

            predictions.append(prediction)
            ground_truths.append(ground_truth)

            if self.track_dirichlet_energy:
                self.model.update_dirichlet_energy_recap_files('Train', self.current_epoch)


            #Plot and save the fields related to the train step
            #We use copies so that the visualisation related operation
            #don't have an effect on computationnal tree associated with
            #the prediction
            if self.current_epoch >= self.visualisation_epoch or self.current_epoch == 0:
                self.visualisation_module.train_step_visualisation(input_data_copy, prediction_copy, ground_truth_copy, data_index, self.current_epoch, self.logger)

        #Compute the train step related metrics and compute the loss
        metrics = self.metric_module.train_step_metric_processing(predictions, ground_truths, self.model, self.current_epoch)
        self.log_metrics(metrics)
        return metrics['train_loss']

    def on_after_backward(self):
        if self.track_gradients:
            #Save the parameters gradients in some csv files
            self.model.update_gradients_recap_files(self.current_epoch)
        
        if self.track_parameters:
            #Save the parameters in some csv files
            self.model.update_parameters_recap_files(self.current_epoch)

    def validation_step(self,batch,batch_idx):
        #Same reasonning as the train step but we do not
        #need to return the loss since no backpropagation will be
        #done
        predictions = []
        ground_truths = []
        for i in range(len(batch)):

            #Extract the interesting sub-datas from the considered batch data
            input_data = batch[i].x
            ground_truth = batch[i].y
            data_index = batch[i].pos

            #Process the sub-data
            data_index = data_index.item()
            input_data_copy = input_data.clone().detach().cpu()
            ground_truth_copy = ground_truth.clone().detach().cpu()

            prediction = self.model(input_data)
            prediction_copy = prediction.clone().detach().cpu()

            predictions.append(prediction)
            ground_truths.append(ground_truth)

            if self.track_dirichlet_energy:
                self.model.update_dirichlet_energy_recap_files('Validation', self.current_epoch)


            if self.current_epoch >= self.visualisation_epoch or self.current_epoch == 0:
                self.visualisation_module.validation_step_visualisation(input_data_copy, prediction_copy, ground_truth_copy, data_index, self.current_epoch, self.logger)

        metrics = self.metric_module.validation_step_metric_processing(predictions, ground_truths, self.model, self.current_epoch)
        self.log_metrics(metrics)

        
    def on_train_epoch_end(self):
        #Update the epoch related metrics
        metrics = self.metric_module.epoch_metric_processing(self.current_epoch)
        self.log_metrics(metrics)

        #Plot the parameters and gradients values distribution
        # of the model parameters for this epoch based on the csv files
        #updated during the "on_after_backward" method.
        if self.current_epoch >= self.visualisation_epoch or self.current_epoch == 0:
            self.visualisation_module.end_epoch_visualisation(self.current_epoch, self.logger)
            if self.current_epoch >= self.visualisation_epoch:
                self.update_visualisation_epoch(metrics['progress'])

        #Log the duration at the very end to be as accurate as possible
        duration = time.time() - self.epoch_start_time
        self.log('epoch_duration', duration)
        
    def on_fit_end(self):
        #Create gifs to easely see the evolution of the plots
        #with respect to the epoch
        self.visualisation_module.fit_end_visualisation(self.logger)

    def log_metrics(self, metrics):
        for key in metrics.keys():
            self.log(key, metrics[key])

    def update_visualisation_epoch(self, progress):
        progress_threshold = self.metric_module.progress.metric_function.default_value

        if progress == 0:
            epoch_wait = self.max_visualisation_epoch_wait
        
        else:
            epoch_wait = 1 + int((progress_threshold / progress)*self.scale_visualisation_epoch_wait*self.max_visualisation_epoch_wait)

        if epoch_wait >= self.max_visualisation_epoch_wait:
            epoch_wait = self.max_visualisation_epoch_wait
        
        elif epoch_wait <= self.min_visualisation_epoch_wait:
            epoch_wait = self.min_visualisation_epoch_wait
        
        self.visualisation_epoch = self.current_epoch + epoch_wait

def create_model_module(model_module_configuration):
    track_parameters = model_module_configuration['track_parameters']
    track_gradients = model_module_configuration['track_gradients']
    track_dirichlet_energy = model_module_configuration['track_dirichlet_energy']

    metric_module = Metric_module.create_metric_module(model_module_configuration['metric_module'])

    visualisation_module_config = model_module_configuration['visualisation_module']
    visualisation_module_config['track_input'] = model_module_configuration['track_input']
    visualisation_module_config['track_ground_truth'] = model_module_configuration['track_ground_truth']
    visualisation_module_config['track_prediction'] = model_module_configuration['track_prediction']
    visualisation_module_config['track_error'] = model_module_configuration['track_error']
    visualisation_module_config['track_parameters'] = model_module_configuration['track_parameters']
    visualisation_module_config['track_gradients'] = model_module_configuration['track_gradients']
    visualisation_module_config['track_dirichlet_energy'] = model_module_configuration['track_dirichlet_energy']
    visualisation_module = Visualisation_module.create_visualisation_module(visualisation_module_config)

    model_config = model_module_configuration['model']
    model_config['track_parameters'] = model_module_configuration['track_parameters']
    model_config['track_gradients'] = model_module_configuration['track_gradients']
    model = Model.create_model(model_config)

    optimizer = torch.optim.Adam(params = model.parameters(),
                                        lr = float(model_module_configuration['optimizer']['learning_rate']),
                                        betas = (model_module_configuration['optimizer']['beta_1'],model_module_configuration['optimizer']['beta_2']),
                                        eps = float(model_module_configuration['optimizer']['epsilon']))

    max_visualisation_epoch_wait = model_module_configuration['visualisation_module']['max_visualisation_epoch_wait']
    min_visualisation_epoch_wait = model_module_configuration['visualisation_module']['min_visualisation_epoch_wait']
    scale_visualisation_epoch_wait = model_module_configuration['visualisation_module']['scale_visualisation_epoch_wait']

    return Model_module(metric_module, visualisation_module, model, optimizer, max_visualisation_epoch_wait, min_visualisation_epoch_wait, scale_visualisation_epoch_wait, track_parameters, track_gradients, track_dirichlet_energy)