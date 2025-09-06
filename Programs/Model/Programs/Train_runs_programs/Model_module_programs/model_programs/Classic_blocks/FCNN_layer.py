import torch
import os
import csv 
from torch import nn

#One layer of an FCNN unit
class Layer(nn.Module):
    def __init__(self, input_size, output_size, activation, index, FCNN_saving_folder, track_parameters, track_gradients):
        super().__init__()
        self.input_size = int(input_size)
        self.output_size = int(output_size)
        self.linear = nn.Linear(int(input_size), int(output_size))
        self.activation = activation
        self.index = index

        self.track_parameters =  track_parameters
        self.track_gradients = track_gradients

        self.create_recap_files(FCNN_saving_folder)



    def forward(self, x):
        return self.activation(self.linear(x))

    def __str__(self):
        return f'Layer : {self.index}\tInput_size : {self.input_size}\tOutput_size : {self.output_size}\tActivation : {self.activation}'
   
    ##########################################
    #Parameters and gradients tracking methods
    ##########################################

    def create_recap_files(self, FCNN_saving_folder):

        layer_saving_folder = os.path.join(FCNN_saving_folder, f'Layer_{self.index}')
        os.makedirs(layer_saving_folder, exist_ok = True)
        headings = ['Epoch']
        initial_parameters_row = ['Initial values']
        for linear_matrice_index, linear_matrice in enumerate(self.linear.parameters()):
            if linear_matrice_index == 0:
                parameter_type = 'weight'
            else:
                parameter_type = 'bias'
            for parameter_index, parameter in enumerate(linear_matrice.clone().flatten().tolist()):
                headings += [f'{parameter_type} {parameter_index}']
                initial_parameters_row += [parameter] 
        
        if self.track_parameters:
            self.parameters_recap_file_path = os.path.join(layer_saving_folder, 'parameters_recap.csv')
            with open(self.parameters_recap_file_path, mode = 'w', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow(headings)
                writer.writerow(initial_parameters_row)

        if self.track_gradients:
            self.gradients_recap_file_path = os.path.join(layer_saving_folder,'gradients_recap.csv')
            with open(self.gradients_recap_file_path, mode = 'w', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow(headings)

    def update_gradients_recap_file(self, epoch):  
        if self.track_gradients:
            gradients_recap_row = [epoch]
            for linear_matrice_index, linear_matrice in enumerate(self.linear.parameters()):
                gradients_recap_row += linear_matrice.grad.clone().flatten().tolist()

            with open(self.gradients_recap_file_path, mode = 'a', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow(gradients_recap_row)

    def update_parameters_recap_file(self, epoch): 
        if self.track_parameters: 
            parameters_recap_row = [epoch]
            for linear_matrice_index, linear_matrice in enumerate(self.linear.parameters()):
                parameters_recap_row += linear_matrice.clone().flatten().tolist()

            with open(self.parameters_recap_file_path, mode = 'a', newline = '') as file:
                writer = csv.writer(file)
                writer.writerow(parameters_recap_row)

