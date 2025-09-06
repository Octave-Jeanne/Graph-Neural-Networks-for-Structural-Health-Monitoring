import lightning as L
import os
from torch.utils.data import random_split
from torch_geometric.data import DataLoader
from torch_geometric.data import Data
import torch
import random
import matplotlib.pyplot as plt
import csv
import yaml

import importlib 

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('data_module')

Dataset = importlib.import_module(current_directory+'dataset')
Graph_plotter = importlib.import_module(current_directory+'graph_plotter')

class Data_module(L.LightningDataModule):
    def __init__(self, database_path, ratio_test, ratio_eval, seed, data_module_saving_folder_path):
        datas_folder_path = database_path
        graph_plotter = Graph_plotter.Graph_plotter()

        if os.path.isdir(data_module_saving_folder_path):
            self.full_dataset = torch.load(os.path.join(os.path.join(data_module_saving_folder_path, 'full'), 'dataset.pt'))
            self.train_dataset = torch.load(os.path.join(os.path.join(data_module_saving_folder_path, 'train'), 'dataset.pt'))
            self.validation_dataset = torch.load(os.path.join(os.path.join(data_module_saving_folder_path, 'validation'), 'dataset.pt'))
            self.test_dataset = torch.load(os.path.join(os.path.join(data_module_saving_folder_path, 'test'), 'dataset.pt'))

        else:
            os.makedirs(data_module_saving_folder_path, exist_ok = True)
            self.create_datasets(datas_folder_path, ratio_test, ratio_eval, seed)
            self.save_datasets_creation_recap(database_path, ratio_test, ratio_eval, seed, data_module_saving_folder_path)
            self.save_datasets(data_module_saving_folder_path)
            self.analyse_datasets(data_module_saving_folder_path, graph_plotter)


    def save_datasets_creation_recap(self, database_path, ratio_test, ratio_eval, seed, data_module_saving_folder_path):
        with open(os.path.join(data_module_saving_folder_path, 'datasets_creation_recap.csv'), mode = 'w', newline = '') as file:
            writer = csv.writer(file)
            headings = ['Database path', 'ratio test', 'ratio eval', 'random splitting generation seed']
            writer.writerow(headings)
            values = [database_path, ratio_test, ratio_eval, seed]
            writer.writerow(values)


    #Split the database accordingly to the given ratios in a constant random shuffling associated with the givent seed
    #Put the datasets in the standard pytorch form so that they can easely be processed afterwards
    def create_datasets(self, datas_folder_path, ratio_test, ratio_eval, seed):
        #Count the total number of datas
        total_data_number = 0
        for direction_name in os.listdir(datas_folder_path):
            if os.path.isdir(os.path.join(datas_folder_path, direction_name)):
                total_data_number +=1

        
        #Calculate the number of data in each sets (training, testing, validation)
        test_data_number=int(ratio_test*total_data_number)
        validation_data_number=int(ratio_eval*total_data_number)
        train_data_number=total_data_number-validation_data_number-test_data_number
        
        #Define the set containing all of the datas
        full_index_datas=[i for i in range(total_data_number)]
        self.full_dataset=Dataset.Dataset(datas_folder_path, full_index_datas)
        
        #Split the datas into the different sets
        random.seed(seed)
        random.shuffle(full_index_datas)
        self.train_dataset = Dataset.Dataset(datas_folder_path, full_index_datas[:train_data_number])
        self.validation_dataset = Dataset.Dataset(datas_folder_path, full_index_datas[train_data_number:train_data_number + validation_data_number])
        self.test_dataset = Dataset.Dataset(datas_folder_path, full_index_datas[train_data_number + validation_data_number :])

        self.full_dataset.standardisator.assign_standardisation_properties(self.train_dataset)
        self.validation_dataset.standardisator.assign_standardisation_properties(self.train_dataset)
        self.test_dataset.standardisator.assign_standardisation_properties(self.train_dataset)
        self.train_dataset.standardisator.assign_standardisation_properties(self.train_dataset)

    #Save the creted datasets so that further analysis can be conducted on them after the training if necessary
    def save_datasets(self, data_module_saving_folder_path):
        for dataset, dataset_type in [[self.full_dataset, 'full'], [self.train_dataset, 'train'], [self.validation_dataset, 'validation'], [self.test_dataset, 'test']]:
            dataset_folder_path = os.path.join(data_module_saving_folder_path, dataset_type)
            os.makedirs(dataset_folder_path, exist_ok = True)
            save_path = os.path.join(dataset_folder_path, 'dataset.pt')
            torch.save(dataset, save_path)

    #Plot and save the interesting fields and distributions on the created datasets
    def analyse_datasets(self, data_module_saving_folder_path, graph_plotter):
        for dataset, dataset_type in [[self.full_dataset, 'full'], [self.train_dataset, 'train'], [self.validation_dataset, 'validation'], [self.test_dataset, 'test']]:
            dataset_folder_path = os.path.join(data_module_saving_folder_path, dataset_type)
            os.makedirs(data_module_saving_folder_path, exist_ok = True)
            self.analyse_dataset(dataset, dataset_type, dataset_folder_path, graph_plotter)
            
    #Plot and save the interesting fields and distributions of one specific created dataset
    def analyse_dataset(self, dataset, dataset_type, dataset_folder_path, graph_plotter):
        dataset_analysis_folder_path = os.path.join(dataset_folder_path, 'Dataset_analysis')
        os.makedirs(dataset_analysis_folder_path, exist_ok = True)
        datas_analysis_folder_path = os.path.join(dataset_folder_path, 'Datas_analysis')
        os.makedirs(datas_analysis_folder_path, exist_ok = True)
        
        global_standardized_delta_u1_distribution = []
        global_standardized_delta_u2_distribution = []
        global_d_distribution = []
        global_standardized_distance_x_distribution = []
        global_standardized_distance_y_distribution = []

        for full_data in dataset:
            
            input_data = full_data.x
            ground_truth = full_data.y
            data_index = full_data.pos

            delta_u1_standardized_distribution, delta_u2_standardized_distribution, d_distribution, distance_x_standardized_distribution, distance_y_standardized_distribution = self.analyse_data(input_data, ground_truth, data_index, dataset_type, graph_plotter, datas_analysis_folder_path)

            global_standardized_delta_u1_distribution += delta_u1_standardized_distribution
            global_standardized_delta_u2_distribution += delta_u2_standardized_distribution
            global_d_distribution += d_distribution
            global_standardized_distance_x_distribution += distance_x_standardized_distribution
            global_standardized_distance_y_distribution += distance_y_standardized_distribution

        dataset_global_analysis_folder_path = os.path.join(dataset_analysis_folder_path, 'Dataset')
        os.makedirs(dataset_global_analysis_folder_path, exist_ok = True)
        self.analyse_dataset_distribution(dataset_type, global_standardized_delta_u1_distribution, global_standardized_delta_u2_distribution, global_d_distribution, global_standardized_distance_x_distribution, global_standardized_distance_y_distribution, dataset_analysis_folder_path)



    #Plot and save the fields and distributions associated to one given data
    #Return its distribution to analyze the distributions on the whole dataset
    def analyse_data(self, input_data, ground_truth, data_index, dataset_type, graph_plotter, datas_analysis_folder_path):
        data_analysis_folder_path = os.path.join(datas_analysis_folder_path, f'Data_{data_index}')
        os.makedirs(data_analysis_folder_path, exist_ok = True)

        self.analyse_data_fields(input_data, ground_truth, data_index, dataset_type, graph_plotter, data_analysis_folder_path)
        delta_u1_standardized_distribution, delta_u2_standardized_distribution, d_distribution, distance_x_standardized_distribution, distance_y_standardized_distribution = self.analyse_data_distribution(input_data, ground_truth, data_index, dataset_type, graph_plotter, data_analysis_folder_path)
        return delta_u1_standardized_distribution, delta_u2_standardized_distribution, d_distribution, distance_x_standardized_distribution, distance_y_standardized_distribution

    #Plot and save the standardized relative distance, displacement and damage fields for a given data
    @staticmethod
    def analyse_data_fields(input_data, ground_truth, data_index, dataset_type, graph_plotter, data_analysis_folder_path):
        field_plot_file_name = os.path.join(data_analysis_folder_path, 'standardized_distance')
        graph_plotter.plot_field(input_data, 'edge_feature', [0,1])
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {data_index} - standardized node relative position')
        plt.colorbar(label=f'standardized node distance')
        plt.savefig(field_plot_file_name)
        plt.clf()
        plt.close()

        field_plot_file_name = os.path.join(data_analysis_folder_path, 'standardized_delta_u')
        graph_plotter.plot_field(input_data, 'node_feature', [0,1])
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {data_index} - standardized delta u')
        plt.colorbar(label=f'|| standardized delta u ||')
        plt.savefig(field_plot_file_name)
        plt.clf()
        plt.close()

        field_plot_file_name = os.path.join(data_analysis_folder_path, 'd')
        graph_plotter.plot_field(ground_truth, 'node_feature', 0)
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {data_index} - d')
        plt.colorbar(label=f'd')
        plt.savefig(field_plot_file_name)
        plt.clf()
        plt.close()

    #Plot and save and return the standardized relative distance, displacement and damage distributions for a given data
    @staticmethod
    def analyse_data_distribution(input_data, ground_truth, data_index, dataset_type, graph_plotter, data_analysis_folder_path):
        distance_x_standardized_distribution = graph_plotter.plot_distribution(input_data, 'edge_feature', 0)
        distribution_file_name = os.path.join(data_analysis_folder_path, 'standardized_distance_x_distribution')
        plt.xlabel('standardized node relative x')
        plt.ylabel('edge number')
        plt.title(f'Data {data_index} - standardized node relative x distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        distance_y_standardized_distribution = graph_plotter.plot_distribution(input_data, 'edge_feature', 1)
        distribution_file_name = os.path.join(data_analysis_folder_path, 'standardized_distance_y_distribution')
        plt.xlabel('standardized node relative y')
        plt.ylabel('edge number')
        plt.title(f'Data {data_index} - standardized node relative y distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        delta_u1_standardized_distribution = graph_plotter.plot_distribution(input_data, 'node_feature', 0)
        distribution_file_name = os.path.join(data_analysis_folder_path, 'standardized_delta_u1_distribution')
        plt.xlabel('standardized delta u1')
        plt.ylabel('node number')
        plt.title(f'Data {data_index} - standardized delta u1 distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        delta_u2_standardized_distribution = graph_plotter.plot_distribution(input_data, 'node_feature', 1)
        distribution_file_name = os.path.join(data_analysis_folder_path, 'standardized_delta_u2_distribution')
        plt.xlabel('standardized delta u2 ')
        plt.ylabel('node number')
        plt.title(f'Data {data_index} - standardized delta u2 distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        d_distribution = graph_plotter.plot_distribution(ground_truth, 'node_feature', 0)
        distribution_file_name = os.path.join(data_analysis_folder_path, 'd_distribution')
        plt.xlabel('d')
        plt.ylabel('node number')
        plt.title(f'Data {data_index} - d distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        return delta_u1_standardized_distribution, delta_u2_standardized_distribution, d_distribution, distance_x_standardized_distribution, distance_y_standardized_distribution




    #Plot and save the standardized distributions on the given dataset
    @staticmethod
    def analyse_dataset_distribution(dataset_type, global_standardized_delta_u1_distribution, global_standardized_delta_u2_distribution, global_d_distribution, global_standardized_distance_x_distribution, global_standardized_distance_y_distribution, dataset_global_analysis_folder_path):
        distribution_file_name = os.path.join(dataset_global_analysis_folder_path, 'standardized_delta_u1_distribution')
        plt.hist(global_standardized_delta_u1_distribution, bins=30, color='blue', edgecolor='black')
        plt.xlabel('standardized delta u1')
        plt.ylabel('node number')
        plt.title(f'{dataset_type} set - standardize delta u1 distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        distribution_file_name = os.path.join(dataset_global_analysis_folder_path, 'standardized_delta_u2_distribution')
        plt.hist(global_standardized_delta_u2_distribution, bins=30, color='blue', edgecolor='black')
        plt.xlabel('standardized delta u2')
        plt.ylabel('node number')
        plt.title(f'{dataset_type} set - standardized delta u2 distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        distribution_file_name = os.path.join(dataset_global_analysis_folder_path, 'd_distribution')
        plt.hist(global_d_distribution, bins=30, color='blue', edgecolor='black')
        plt.xlabel('d')
        plt.ylabel('node number')
        plt.title(f'{dataset_type} set - d distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        distribution_file_name = os.path.join(dataset_global_analysis_folder_path, 'standardized_distance_x_distribution')
        plt.hist(global_standardized_distance_x_distribution, bins=30, color='blue', edgecolor='black')
        plt.xlabel('standardized node relative x')
        plt.ylabel('edge number')
        plt.title(f'{dataset_type} set - standardized node relative x distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

        distribution_file_name = os.path.join(dataset_global_analysis_folder_path, 'standardized_distance_y_distribution')
        plt.hist(global_standardized_distance_y_distribution, bins=30, color='blue', edgecolor='black')
        plt.xlabel('standardized node relative y')
        plt.ylabel('edge number')
        plt.title(f'{dataset_type} set - standardized node relative y distribution')
        plt.savefig(distribution_file_name)
        plt.clf()
        plt.close()

    def full_dataloader(self, batch_size):
        return DataLoader(self.full_dataset, batch_size = batch_size)
        
    def train_dataloader(self, batch_size):
        return DataLoader(self.train_dataset, batch_size = batch_size)

    def val_dataloader(self, batch_size):
        return DataLoader(self.validation_dataset, batch_size = batch_size)

    def test_dataloader(self, batch_size):
        return DataLoader(self.test_dataset, batch_size = batch_size)

    def predict_dataloader(self, predict_dataset_path, batch_size):
        predict_dataset = torch.load(predict_dataset_path)
        return DataLoader(predict_dataset, batch_size = batch_size)

def create_data_module(data_module_config):
    database_path = data_module_config['data_module']['database_path']
    ratio_test = data_module_config['data_module']['ratio_test']
    ratio_eval = data_module_config['data_module']['ratio_eval']
    seed = data_module_config['data_module']['seed']
    data_module_saving_folder_path = data_module_config['data_module']['data_module_saving_folder_path']

    return Data_module(database_path, ratio_test, ratio_eval, seed, data_module_saving_folder_path)

if __name__ == '__main__':
    data_module_config_path = '/teamspace/studios/this_studio/config/data_module_config.yaml'
    with open(data_module_config_path,'r') as data_module_config_file:
        data_module_config = yaml.safe_load(data_module_config_file)
    data_module_config['data_module']['data_module_saving_folder_path'] = os.path.join('/teamspace/studios/this_studio', 'Data_module_creation_test')
    data_module = create_data_module(data_module_config)
    val_set = data_module.val_dataloader(3)
    test_set = data_module.test_dataloader(3)
    train_set = data_module.train_dataloader(3)

    for data in train_set:
        print(data)
