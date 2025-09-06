import wandb
import yaml
from yaml import loader
import os
import shutil
from lightning.pytorch.loggers import WandbLogger
import importlib

current_directory = __name__
current_directory = current_directory.strip('hyper_parameters_tuning')
current_directory = current_directory.strip('__main__')

Train_run = importlib.import_module(current_directory+'Train_run_programs.train_run')
Data_module = importlib.import_module(current_directory+'Train_run_programs.Data_module_programs.data_module')
Get_datasets = importlib.import_module(current_directory+'Train_run_programs.utilitary_functions.get_datasets')
Data_module = importlib.import_module(current_directory+'Train_run_programs.Data_module_programs.data_module')



class Hyper_parameter_tuner():
    def __init__(self, hyper_parameters_tuning_config_path, default_train_run_config_path, data_module_config_path, saving_folder_path):
        
        with open(hyper_parameters_tuning_config_path,'r') as hyper_parameters_tuning_config_file:
            self.hyper_parameters_tuning_config = yaml.safe_load(hyper_parameters_tuning_config_file)

        with open(default_train_run_config_path,'r') as default_train_run_config_file:
            self.default_train_run_config = yaml.safe_load(default_train_run_config_file)

        with open(data_module_config_path,'r') as data_module_config_file:
            self.data_module_config = yaml.safe_load(data_module_config_file)

        self.saving_folder_path = saving_folder_path
    

    def update_parameter(self,parameter_name, parameter_value, config):
        if type(config) == dict:
            if parameter_name in config.keys():
                config[parameter_name] = parameter_value
            else:
                for sub_config_name in config.keys():
                    self.update_parameter(parameter_name,parameter_value,config[sub_config_name])
    
    def train_run_config_update(self, hyper_parameters_config):
        for parameter_name in hyper_parameters_config.keys():
            self.update_parameter(parameter_name,hyper_parameters_config[parameter_name], self.default_train_run_config)
        return self.default_train_run_config

    def tune(self, count, project_name):
        #Define the folder containing all the runs recap folders
        train_runs_saving_folder_path = os.path.join(self.saving_folder_path, project_name)
        os.makedirs(train_runs_saving_folder_path, exist_ok = True)

        #Set the wandb key to point where to log the datas
        os.environ["WANDB_API_KEY"] = "37a895a97ce542880ecd3e83f2ead8e027b78158"

        


        def train_run():

            #Trick to optimize train_run() using wandb sweep
            #Wandb agent takes a function thus train_run() returns a function
            #The returned function called run_wrapper is the one that actually do the training
            def run_wrapper():
                #Initialize wandb to do the logging
                wandb.init(project = project_name)
                logger = WandbLogger(project = project_name)

                
                #Initialize the data module for the training
                database_path = self.data_module_config['data_module']['database_path']
                ratio_test = self.data_module_config['data_module']['ratio_test']
                ratio_eval = self.data_module_config['data_module']['ratio_eval']
                seed = self.data_module_config['data_module']['seed']
                data_module_saving_folder_path = os.path.join(self.saving_folder_path, project_name)
                data_module_saving_folder_path = os.path.join(data_module_saving_folder_path, 'Data_module')
                data_module = Data_module.Data_module(database_path, ratio_test, ratio_eval, seed, data_module_saving_folder_path)

                #Construct the train_run config
                #based on the default config and the values of the hyperparameters
                #given by the wandb hyperparameters optimizer
                train_run_config = self.train_run_config_update(wandb.config)

                #Update the train_run_config to give the correct saving paths
                train_run_config['train_run'] = {'train_runs_folder_path' : train_runs_saving_folder_path}
                train_run_config['train_run']['train_run_name'] = logger.experiment.name

                #Get the training dataloaders (aka datasets conditionned for batchwise uses)
                batch_size = train_run_config['data']['batch_size']
                train_dataloader = data_module.train_dataloader(batch_size)
                validation_dataloader = data_module.val_dataloader(batch_size)

                #Do the train run
                Train_run.train_run(train_run_config, train_dataloader, validation_dataloader, logger)

            return run_wrapper

        wandb.login()
        sweep_id = wandb.sweep(sweep=self.hyper_parameters_tuning_config, project=project_name)
        wandb.agent(sweep_id, function = train_run(), count = count)



if __name__ == '__main__':
    hyper_parameters_tuning_config_path = '/teamspace/studios/this_studio/config/hyperparameter_tuning.yaml'
    default_train_run_config_path ='/teamspace/studios/this_studio/config/train_run_config.yaml'
    data_module_config_path = '/teamspace/studios/this_studio/config/data_module_config.yaml'
    saving_folder_path = '/teamspace/studios/this_studio'
    #count = 100
    #project_name = 'Data_Driven_v6_hyperparameters_tuning'

    count = 100
    project_name = 'Residual_GNN_Hyperparameters_tuning_batch_20'

    tuner = Hyper_parameter_tuner(hyper_parameters_tuning_config_path, default_train_run_config_path, data_module_config_path, saving_folder_path)
    tuner.tune(count, project_name)