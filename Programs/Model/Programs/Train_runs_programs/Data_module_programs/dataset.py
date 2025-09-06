from torch.utils.data import Dataset
import torch
import os
from torch_geometric.data import Data
import importlib

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('dataset')

Standardisator = importlib.import_module(current_directory+'standardisator')



class Dataset(Dataset):
    def __init__(self,datas_folder_path, index_datas):
        super().__init__()
        self.datas_folder_path=datas_folder_path
        self.index_datas=index_datas
        self.standardisator = Standardisator.Standardisator()
        
    #Necessary for lightning to work
    def __len__(self):
       return len(self.index_datas)

    #Necessary for lightning to work
    #Give the data and its name associated to the specified index
    def __getitem__(self, idx):
        data_index = self.index_datas[idx]
        data_folder_path = os.path.join(self.datas_folder_path, f'Data_{idx}')
        input_data = torch.load(os.path.join(data_folder_path, f'input.pt'))
        ground_truth = torch.load(os.path.join(data_folder_path, f'ground_truth.pt'))
        
        input_data = self.standardisator.standardise(input_data)

        #The automatic splitting into batches only works with data objects
        #Hence we have to create a "fake" data object to use the automatic batch splitting
        #The following line should be interpreted as 
        # "return input_data, ground_truth, data_index"abs
        #But with compatibility wirth torch geometric

        return Data(x = input_data, y = ground_truth, pos = data_index)

    def __str__(self):
        return f'Dataset containing the datas with the following indexes :\n{self.index_datas}'

if __name__ == '__main__':
    datas_folder_path = '/teamspace/studios/data-generation-for-model-v6/Graph_database'
    index_datas = [i for i in range(10)]
    dataset = Dataset(datas_folder_path, index_datas)

    print(dataset[0])

