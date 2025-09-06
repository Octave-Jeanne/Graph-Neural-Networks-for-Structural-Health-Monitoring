import os
import matplotlib.pyplot as plt
import imageio
from PIL import Image
import wandb

class Distribution_visualisation_module():
    def __init__(self, distribution_visualisation_saving_folder_path, model_recap_folder_path, track_parameters, track_gradients, track_dirichlet_energy):
        self.model_recap_folder_path = model_recap_folder_path

        self.track_parameters = track_parameters
        self.track_gradients = track_gradients
        self.track_dirichlet_energy = track_dirichlet_energy

        self.make_distribution_plots_directions(distribution_visualisation_saving_folder_path)


    def make_distribution_plots_directions(self, distribution_visualisation_saving_folder_path):
        if self.track_parameters or self.track_gradients or self.track_dirichlet_energy:
            os.makedirs(distribution_visualisation_saving_folder_path, exist_ok = True)
            
            if self.track_gradients or self.track_parameters:
                self.model_distribution_saving_folder_path = os.path.join(distribution_visualisation_saving_folder_path, 'Model')
                os.makedirs(self.model_distribution_saving_folder_path, exist_ok = True)

            if self.track_dirichlet_energy:
                self.dirichlet_energy_distribution_saving_folder_path = os.path.join(distribution_visualisation_saving_folder_path, 'Dirichlet_energy')
                os.makedirs(self.dirichlet_energy_distribution_saving_folder_path, exist_ok = True)
            
        

    def end_epoch_visualisation(self, epoch, logger):
        if self.track_gradients or self.track_parameters:
            self.plot_model_distribution(epoch, logger, self.model_recap_folder_path, self.model_distribution_saving_folder_path, 'Model')

        if self.track_dirichlet_energy:
            model_dirichlet_energy_recap_folder_path = os.path.join(self.model_recap_folder_path, 'Dirichlet_energy_recaps')
            plot_title = ''
            self.plot_dataset_distribution(epoch, logger, model_dirichlet_energy_recap_folder_path, self.dirichlet_energy_distribution_saving_folder_path, plot_title)



    def plot_model_distribution(self, epoch, logger, recap_folder_path, saving_folder_path, plot_title):
        #parameters_distribution = []
        #gradients_distribution = []
        
        #for recap_direction_name in os.listdir(recap_folder_path):

        #    recap_direction = os.path.join(recap_folder_path, recap_direction_name)
            
        #    if recap_direction_name not in 'Dirichlet_energy_recaps':

        #        if os.path.isdir(recap_direction):

        #            specific_plot_title = f'{plot_title} {recap_direction_name}'
        #            saving_direction = os.path.join(saving_folder_path, recap_direction_name)
        #            os.makedirs(saving_direction, exist_ok = True)

        #            sub_parameters_distribution, sub_gradients_distribution = self.plot_model_distribution(epoch, logger, recap_direction, saving_direction, specific_plot_title)
        #            parameters_distribution += sub_parameters_distribution
        #            gradients_distribution += sub_gradients_distribution

        #        else:
        #            if 'gradients' in recap_direction_name:
        #                gradients_distribution = self.get_layer_distribution(recap_direction)

        #            else:
        #                parameters_distribution = self.get_layer_distribution(recap_direction)

        #Plot gradients distribution
        #save_path = os.path.join(saving_folder_path, f'gradients_epoch_{epoch}.png')
        #plt.hist(gradients_distribution, bins=30, color='blue', edgecolor='black')
        #plt.xlabel(f'Gradients values')
        #plt.ylabel('Number of parameters')
        #plt.title(f'{plot_title} - Epoch {epoch}')
        #plt.savefig(save_path)
        #plt.clf()
        #plt.close()
        #logger.log_image(key = f'{plot_title} gradients', images = [save_path])

        #Plot parameters distribution
        #save_path = os.path.join(saving_folder_path, f'parameters_epoch_{epoch}.png')
        #plt.hist(parameters_distribution, bins=30, color='blue', edgecolor='black')
        #plt.xlabel(f'Parameters values')
        #plt.ylabel('Number of parameters')
        #plt.title(f'{plot_title} - Epoch {epoch}')
        #plt.savefig(save_path)
        #plt.clf()
        #plt.close()
        #logger.log_image(key = f'{plot_title} parameters', images = [save_path])

        #return parameters_distribution, gradients_distribution

        parameters_distribution = []
        gradients_distribution = []

        for recap_direction_name in os.listdir(recap_folder_path):
            recap_direction = os.path.join(recap_folder_path, recap_direction_name)

            if recap_direction_name not in 'Dirichlet_energy_recaps' and os.path.isdir(recap_direction):
                specific_plot_title = f'{plot_title} {recap_direction_name}'
                saving_direction = os.path.join(saving_folder_path, recap_direction_name)
                os.makedirs(saving_direction, exist_ok=True)

                sub_parameters_distribution, sub_gradients_distribution = self.plot_model_distribution(epoch, logger, recap_direction, saving_direction, specific_plot_title)
                parameters_distribution.extend(sub_parameters_distribution)
                gradients_distribution.extend(sub_gradients_distribution)

            elif not os.path.isdir(recap_direction):
                if 'gradients' in recap_direction_name:
                    gradients_distribution.extend(self.get_layer_distribution(recap_direction))
                else:
                    parameters_distribution.extend(self.get_layer_distribution(recap_direction))

        if self.track_gradients:
            # Plot gradients distribution
            save_path = os.path.join(saving_folder_path, f'gradients_epoch_{epoch}.png')
            plt.hist(gradients_distribution, bins=30, color='blue', edgecolor='black')
            plt.xlabel('Gradients values')
            plt.ylabel('Number of parameters')
            plt.title(f'{plot_title} - Epoch {epoch}')
            plt.savefig(save_path)
            plt.clf()
            plt.close()
            logger.log_image(key=f'{plot_title} gradients', images=[save_path])

        if self.track_parameters:
            # Plot parameters distribution
            save_path = os.path.join(saving_folder_path, f'parameters_epoch_{epoch}.png')
            plt.hist(parameters_distribution, bins=30, color='blue', edgecolor='black')
            plt.xlabel('Parameters values')
            plt.ylabel('Number of parameters')
            plt.title(f'{plot_title} - Epoch {epoch}')
            plt.savefig(save_path)
            plt.clf()
            plt.close()
            logger.log_image(key=f'{plot_title} parameters', images=[save_path])

        return parameters_distribution, gradients_distribution


    
    @staticmethod
    def get_layer_distribution(recap_file_path):
        with open(recap_file_path,'r') as file:
                content = file.readlines()
                content.reverse()
                line_index = 0
                line = content[0].strip('\n').split(',')
                distribution = []
                epoch = line[0]
                while str(line[0]) in str(epoch):
                    distribution.extend(float(value) for value in line[1:])
                    line = content[line_index].strip('\n').split(',')
                    line_index += 1

        return distribution

        

    def plot_dataset_distribution(self, epoch, logger, recap_folder_path, saving_folder_path, plot_title):

        for recap_direction_name in os.listdir(recap_folder_path):

            recap_direction = os.path.join(recap_folder_path, recap_direction_name)
            

            if os.path.isdir(recap_direction):
                saving_direction = os.path.join(saving_folder_path, recap_direction_name)
                os.makedirs(saving_direction, exist_ok = True)
                specific_plot_title = f'{plot_title} {recap_direction_name}'

                self.plot_dataset_distribution(epoch, logger, recap_direction, saving_direction, specific_plot_title)

            else:
                distribution = self.extract_dirichlet_energy_distributions(epoch, recap_direction)
                if 'Train' in recap_direction_name:
                    specific_plot_title = f'{plot_title} Train set'
                    save_path = os.path.join(saving_folder_path,f'Train_set_epoch_{epoch}.png')


                else:
                    specific_plot_title = f'{plot_title} Validation set'
                    save_path = os.path.join(saving_folder_path,f'Validation_set_epoch_{epoch}.png')



                self.plot_dirichlet_energy_distribution(specific_plot_title, distribution, save_path, logger, epoch)


    def extract_dirichlet_energy_distributions(self, epoch, recap_file_path):
            with open(recap_file_path,'r') as file:
                content = file.readlines()
                content.reverse()
                line_index = 0
                line = content[0].strip('\n').split(',')
                distribution = []
                while str(line[0]) in str(epoch):
                    distribution.append(float(line[1]))
                    line = content[line_index].strip('\n').split(',')
                    line_index += 1
            return distribution


    def plot_dirichlet_energy_distribution(self, plot_title, distribution, save_path, logger, epoch):
            specific_plot_title = f'{plot_title} - Epoch {epoch}'

            plt.hist(distribution, bins=30, color='blue', edgecolor='black')
            plt.xlabel(f'Dirichlet energy value')
            plt.ylabel('Number of datas')
            plt.title(specific_plot_title)
            plt.savefig(save_path)
            plt.clf()
            plt.close()
            logger.log_image(key = plot_title, images = [save_path])

    
    def fit_end_distribution_visualisation(self, logger):
        if self.track_parameters or self.track_gradients:
            self.make_gifs(self.model_distribution_saving_folder_path, '', 'Model', logger)
        if self.track_dirichlet_energy:
            self.make_gifs(self.dirichlet_energy_distribution_saving_folder_path, 'Dirichlet_energy', 'Dirichlet_energy', logger)

    def make_gifs(self, folder, folder_name, plot_name, logger):
        png_files = []
        plot_name = f'{plot_name}_{folder_name}'

        for folder_element in os.listdir(folder):
            if os.path.isdir(os.path.join(folder, folder_element)):
                self.make_gifs(os.path.join(folder, folder_element), folder_element, plot_name, logger)
            else:
                png_files.append(os.path.join(folder, folder_element))
        
        self.make_gif(folder, png_files, plot_name, logger)


    def make_gif(self,folder, files, plot_name, logger):
        #Gather the frames and sort them in the correct order
        frames = [f for f in files]
        frames.sort(key = self.get_frame_index)
        images = [Image.open(frame) for frame in frames]

        #If there is no images in the folder than pass
        if len(images) !=0:
            #Save the frames as GIF in the GIF folder
            save_path = os.path.join(folder, f'{plot_name}.gif')
            images[0].save(save_path, save_all=True, append_images=images[1:], duration=100, loop=0)

            logger.log_metrics({f'{plot_name}': wandb.Video(save_path, format='gif')})


    def get_frame_index(self, filename):
        index = filename.split('_')
        index = index[-1].split('.')
        index = int(index[0])
        return index


def create_distribution_visualisation_module(distribution_visualisation_config):
    distribution_visualisation_saving_folder_path = distribution_visualisation_config['distribution_visualisation_saving_folder_path']
    model_recap_folder_path = distribution_visualisation_config['model_recap_folder_path']
    track_parameters = distribution_visualisation_config['track_parameters']
    track_gradients = distribution_visualisation_config['track_gradients']
    track_dirichlet_energy = distribution_visualisation_config['track_dirichlet_energy']
    return Distribution_visualisation_module(distribution_visualisation_saving_folder_path, model_recap_folder_path, track_parameters, track_gradients, track_dirichlet_energy)



if __name__ == '__main__':
    model_recap_folder_path = '/teamspace/studios/this_studio/Test_model_creation'
    distribution_visualisation_saving_folder_path = os.path.join('/teamspace/studios/this_studio', 'Distribution_visualisation')
    distribution_visualisation_module = Distribution_visualisation_module(distribution_visualisation_saving_folder_path, model_recap_folder_path)

    for epoch in range(2):
        distribution_visualisation_module.end_epoch_visualisation(epoch)

    distribution_visualisation_module.fit_end_distribution_visualisation()
    