import os
import lightning as L
import importlib
import yaml

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('train_run')

Model_module = importlib.import_module(current_directory+'Model_module_programs.model_module')
Create_callbacks = importlib.import_module(current_directory+'utilitary_functions.create_callbacks')
Standardize_train_run_config = importlib.import_module(current_directory+'utilitary_functions.standardize_train_run_config')
Get_datasets = importlib.import_module(current_directory+'utilitary_functions.get_datasets')


def train_run(train_run_config, train_dataset, validation_dataset, logger):
    #Complete train_run config
    train_run_config = Standardize_train_run_config.standardize_train_run_config(train_run_config)

    #Create the train_run objects based on the train_run config
    model_module = Model_module.create_model_module(train_run_config['model_module'])
    save_callbacks, stop_callbacks = Create_callbacks.create_callbacks(train_run_config['callback'])
    trainer = L.Trainer(logger = logger, max_epochs = train_run_config['callback']['stop_callbacks']['max_epochs'], log_every_n_steps = train_run_config['trainer_parameters']['log_every_n_steps'], val_check_interval = train_run_config['trainer_parameters']['val_check_interval'], callbacks = stop_callbacks + save_callbacks, num_sanity_val_steps = train_run_config['trainer_parameters']['num_sanity_val_steps'])

    #Recap the used train_run config into a yaml file
    train_run_recap_file_path = os.path.join(train_run_config['train_run']['train_run_folder_path'], 'train_run_recap.yaml')
    with open(train_run_recap_file_path, 'w') as file:
        yaml.dump(train_run_config, file, default_flow_style=False)

    #Do the train run
    trainer.fit(model = model_module, train_dataloaders = train_dataset, val_dataloaders = validation_dataset)


if __name__ == '__main__':
    main_folder_name = 'GNN_v6_best_hyperparameters'
    main_folder = os.path.join('/teamspace/studios/this_studio', main_folder_name)
    os.makedirs(main_folder, exist_ok = True)

    #################
    #Configure logger
    #################
    from lightning.pytorch.loggers import WandbLogger

    os.environ["WANDB_API_KEY"] = "37a895a97ce542880ecd3e83f2ead8e027b78158"
    logger = WandbLogger(project = main_folder_name)
    

    ###################
    #Create data_module
    ###################

    Data_module = importlib.import_module(current_directory+'Data_module_programs.data_module')
    data_module_config_path = '/teamspace/studios/this_studio/config/data_module_config.yaml'
    with open(data_module_config_path,'r') as data_module_config_file:
        data_module_config = yaml.safe_load(data_module_config_file)

    database_path = data_module_config['data_module']['database_path']
    ratio_test = data_module_config['data_module']['ratio_test']
    ratio_eval = data_module_config['data_module']['ratio_eval']
    seed = data_module_config['data_module']['seed']
    data_module_saving_folder_path = os.path.join(main_folder, 'Data_module')

    data_module = Data_module.Data_module(database_path, ratio_test, ratio_eval, seed, data_module_saving_folder_path)

    #################
    #Do the train run
    #################

    train_run_config_path = '/teamspace/studios/this_studio/config/train_run_config.yaml'
    with open(train_run_config_path,'r') as train_run_config_file:
        train_run_config = yaml.safe_load(train_run_config_file)
    train_run_config['train_run'] = {'train_runs_folder_path' : main_folder}
    train_run_config['train_run']['train_run_name'] = logger.experiment.name

    batch_size = train_run_config['data']['batch_size']

    train_run(train_run_config, data_module.train_dataloader(batch_size), data_module.val_dataloader(batch_size), logger)
    