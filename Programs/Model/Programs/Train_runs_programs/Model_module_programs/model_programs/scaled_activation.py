from torch import nn

class Scaled_activation(nn.Module):
    def __init__(self, activation, scaling_parameter):
        super().__init__()
        self.activation = activation
        self.scaling_parameter = scaling_parameter

    def forward(self, x):
        return self.scaling_parameter*self.activation(x/self.scaling_parameter)

    def __str__(self):
        return f'{self.scaling_parameter}-Scaled {self.activation}'

def create_scaled_activation(activation_name, scaling_parameter):
    if activation_name in 'Sigmoid':
        return Scaled_activation(nn.Sigmoid(), scaling_parameter)

    if activation_name in 'ReLU':
        return Scaled_activation(nn.ReLU(), scaling_parameter)

    if activation_name in 'SiLU':
        return Scaled_activation(nn.SiLU(), scaling_parameter)

    if activation_name in 'Tanh':
        return Scaled_activation(nn.Tanh(), scaling_parameter)

   