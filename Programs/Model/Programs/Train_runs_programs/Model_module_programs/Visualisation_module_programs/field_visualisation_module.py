import os
import matplotlib.pyplot as plt
import imageio
from PIL import Image
import wandb
import importlib

current_directory = __name__
current_directory = current_directory.strip('__main__')
current_directory = current_directory.strip('field_visualisation_module')

Graph_plotter = importlib.import_module(current_directory+'graph_plotter')

class Field_visualisation_module():
    def __init__(self, field_visualisation_saving_folder_path, track_input, track_ground_truth, track_prediction, track_error):
        self.graph_plotter = Graph_plotter.Graph_plotter()
        self.validation_datas_index = []
        self.train_datas_index = []

        self.track_input = track_input
        self.track_ground_truth = track_ground_truth
        self.track_prediction =  track_prediction
        self.track_error = track_error

        self.make_datasets_plot_direction(field_visualisation_saving_folder_path)

        

    def make_datasets_plot_direction(self, visualisation_folder_path):
        if self.track_input or self.track_ground_truth or self.track_prediction or self.track_error:
            os.makedirs(visualisation_folder_path, exist_ok = True)
            self.validation_visualisation_folder_path = os.path.join(visualisation_folder_path, 'Validation')
            os.makedirs(self.validation_visualisation_folder_path, exist_ok = True)
            self.train_visualisation_folder_path = os.path.join(visualisation_folder_path, 'Train')
            os.makedirs(self.train_visualisation_folder_path, exist_ok = True)


    def train_step_visualisation(self, input_data, output_data, ground_truth, data_index, epoch, logger):
        if data_index not in self.train_datas_index:
            self.train_datas_index.append(data_index)
            self.make_data_direction(data_index, 'Train')

        if epoch == 0:
            if self.track_input:
                self.plot_input_data(input_data, data_index, 'Train', logger)
            
            if self.track_ground_truth:
                self.plot_ground_truth(ground_truth, data_index, 'Train', logger)

        if self.track_prediction:
            self.plot_prediction(output_data, data_index, epoch, 'Train', logger)
        
        if self.track_error:
            self.plot_error(output_data, ground_truth, data_index, epoch, 'Train', logger)

    def validation_step_visualisation(self, input_data, output_data, ground_truth, data_index, epoch, logger):
        if data_index not in self.validation_datas_index:
            self.validation_datas_index.append(data_index)
            self.make_data_direction(data_index, 'Validation')

        if epoch == 0:
            if self.track_input:
                self.plot_input_data(input_data, data_index, 'Validation', logger)
            
            if self.track_ground_truth:
                self.plot_ground_truth(ground_truth, data_index, 'Validation', logger)

        if self.track_prediction:
            self.plot_prediction(output_data, data_index, epoch, 'Validation', logger)
        
        if self.track_error:
            self.plot_error(output_data, ground_truth, data_index, epoch, 'Validation', logger)


    def get_visualisation_folder(self, stage):
        if stage in 'Train':
            visualisation_folder_path = self.train_visualisation_folder_path
        if stage in 'Validation':
            visualisation_folder_path = self.validation_visualisation_folder_path
        
        return visualisation_folder_path

    def make_data_direction(self, data_index, stage):
        if self.track_input or self.track_ground_truth or self.track_prediction or self.track_error:
            visualisation_folder_path = self.get_visualisation_folder(stage)
            data_folder_path = os.path.join(visualisation_folder_path, f'Data_{data_index}')
            os.makedirs(data_folder_path, exist_ok = True)

            if self.track_ground_truth:
                os.makedirs(os.path.join(data_folder_path, 'Ground_truth'), exist_ok = True)
            
            if self.track_input:
                os.makedirs(os.path.join(data_folder_path, 'Input'), exist_ok = True)
            
            if self.track_prediction:
                os.makedirs(os.path.join(data_folder_path, 'Prediction'), exist_ok = True)
            
            if self.track_error:
                os.makedirs(os.path.join(data_folder_path, 'Error'), exist_ok = True)

    def plot_input_data(self, input_data, data_index, stage, logger):
        visualisation_folder_path = self.get_visualisation_folder(stage)

        save_file_path = os.path.join(visualisation_folder_path, f'Data_{data_index}')
        save_file_path = os.path.join(save_file_path, 'Input')
        save_file_path = os.path.join(save_file_path, 'input.png')


        scale = self.graph_plotter.plot_field(input_data, 'node_feature', [0,1])

        plt.title(f'{stage} - Data {data_index} - Normalized delta u - {scale}')
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.colorbar(label = '||Normalized delta u||')
        plt.savefig(save_file_path)
        plt.clf()
        plt.close()

        logger.log_image(key = f'{stage}_Data_{data_index}_delta_u', images = [save_file_path])


    def plot_ground_truth(self, ground_truth, data_index, stage, logger):
        visualisation_folder_path = self.get_visualisation_folder(stage)
        
        save_file_path = os.path.join(visualisation_folder_path, f'Data_{data_index}')
        save_file_path = os.path.join(save_file_path, 'Ground_truth')
        save_file_path = os.path.join(save_file_path, 'ground_truth.png')

        self.graph_plotter.plot_field(ground_truth, 'node_feature', 0)

        plt.title(f'{stage} - Data {data_index} - d')
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.colorbar(label = 'd')
        plt.savefig(save_file_path)
        plt.clf()
        plt.close()

        logger.log_image(key = f'{stage}_Data_{data_index}_ground_truth', images = [save_file_path])


    def plot_prediction(self, output_data, data_index, epoch, stage, logger):
        visualisation_folder_path = self.get_visualisation_folder(stage)

        save_file_path = os.path.join(visualisation_folder_path, f'Data_{data_index}')
        save_file_path = os.path.join(save_file_path, 'Prediction')
        save_file_path = os.path.join(save_file_path, f'prediction_{epoch}.png')

        self.graph_plotter.plot_field(output_data, 'node_feature', 0)

        plt.title(f'{stage} - Data {data_index} - Predicted d - Epoch {epoch}')
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.colorbar(label = 'd')
        plt.savefig(save_file_path)
        plt.clf()
        plt.close()

        logger.log_image(key = f'{stage}_Data_{data_index}_prediction', images = [save_file_path])


    def plot_error(self, output_data, ground_truth, data_index, epoch, stage, logger):
        visualisation_folder_path = self.get_visualisation_folder(stage)

        save_file_path = os.path.join(visualisation_folder_path, f'Data_{data_index}')
        save_file_path = os.path.join(save_file_path, 'Error')
        save_file_path = os.path.join(save_file_path, f'error_{epoch}.png')

        output_data.x = output_data.x - ground_truth.x

        self.graph_plotter.plot_field(output_data, 'node_feature', 0)

        plt.title(f'{stage} - Data {data_index} - Error - Epoch {epoch}')
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.colorbar(label = 'prediction d - ground_truth d')
        plt.savefig(save_file_path)
        plt.clf()
        plt.close()

        logger.log_image(key = f'{stage}_Data_{data_index}_error', images = [save_file_path])


    def fit_end_visualisation(self, logger):
        self.make_gifs('Train', logger)
        self.make_gifs('Validation', logger)

    def make_gifs(self, stage, logger):
        if self.track_input or self.track_ground_truth or self.track_prediction or self.track_error:
            visualisation_folder_path = self.get_visualisation_folder(stage)
            for data_folder_name in os.listdir(visualisation_folder_path):
                data_folder_path = os.path.join(visualisation_folder_path, data_folder_name)
                prediction_folder_path = os.path.join(data_folder_path, 'Prediction')
                self.make_gif(prediction_folder_path, 'prediction', data_folder_name, logger)
                error_folder_path = os.path.join(data_folder_path, 'Error')
                self.make_gif(error_folder_path, 'error', data_folder_name, logger)

    def make_gif(self, folder_path, plot_type, data_folder_name, logger):
        #Gather the frames and sort them in the correct order
        frames = [f for f in os.listdir(folder_path)]
        frames.sort(key = self.get_frame_index)
        images = [Image.open(os.path.join(folder_path, frame)) for frame in frames]

        #Save the frames as GIF in the GIF folder
        save_path = os.path.join(folder_path, f'{plot_type}.gif')
        images[0].save(save_path, save_all=True, append_images=images[1:], duration=100, loop=0)

        logger.log_metrics({f'{data_folder_name}_{plot_type}_gif': wandb.Video(save_path, format='gif')})

    def get_frame_index(self, filename):
        index = filename.split('_')
        index = index[-1].split('.')
        index = int(index[0])
        return index

    

def create_field_visualisation_module(field_visualisation_config):
    field_visualisation_saving_folder_path = field_visualisation_config['field_visualisation_saving_folder_path']
    track_input = field_visualisation_config['track_input']
    track_ground_truth = field_visualisation_config['track_ground_truth']
    track_prediction = field_visualisation_config['track_prediction']
    track_error = field_visualisation_config['track_error']
    return Field_visualisation_module(field_visualisation_saving_folder_path, track_input, track_ground_truth, track_prediction, track_error)

    
if __name__ == '__main__':
    visualisation_folder_path = os.path.join('/teamspace/studios/this_studio', 'Field_visualisation')

    visualisation_module = Visualisation_module(visualisation_folder_path)

    import torch
    from torch_geometric.data import Data

    x_in = torch.tensor([[i,i] for i in range(3)], dtype = torch.float32)
    x_out = torch.tensor([[1] for i in range(3)], dtype = torch.float32)
    y = torch.tensor([[i] for i in range(3)], dtype = torch.float32)

    edge_index = torch.tensor([[1,2,3],
                                [2,3,1]])

    num_nodes = 3

    pos = torch.tensor([[i,i] for i in range(3)], dtype = torch.float32)

    input_data = Data(x=x_in, y=y, pos = pos, edge_index = edge_index, num_nodes = num_nodes)
    output_data = Data(x=x_out, y=y, pos = pos, edge_index = edge_index, num_nodes = num_nodes)

    for epoch in range(12):
        for step in range(2):
            visualisation_module.train_step_visualisation(input_data, output_data, 0, epoch)
            visualisation_module.validation_step_visualisation(input_data, output_data, 1, epoch)

    visualisation_module.fit_end_visualisation()