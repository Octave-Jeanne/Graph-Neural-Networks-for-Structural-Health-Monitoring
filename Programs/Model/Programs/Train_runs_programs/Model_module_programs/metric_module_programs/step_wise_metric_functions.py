from torch import nn
import torch

################
#Error functions
################

class Graph_mse():
    def __init__(self):
        self.mse_loss = nn.MSELoss()

    def compute_metric(self, args):
        # args = [predictions, ground_truths]
        datas_mse = []

        #iterate over each data of the batch and return the averrage
        for i in range(len(args[0])):
            datas_mse.append(self.mse_loss(args[0][i].x, args[1][i].x))

        return sum(datas_mse) / len(datas_mse)

    def __str__(self):
        return 'Graph_mse'

class Graph_L1_error():
    def __init__(self):
        self.graph_L1_error = nn.L1Loss()

    def compute_metric(self, args):
        # args = [predictions, ground_truths]
        datas_L1_error = []

        #iterate over each data of the batch and return the averrage
        for i in range(len(args[0])):
            datas_L1_error.append(self.graph_L1_error(args[0][i].x, args[1][i].x))

        return sum(datas_L1_error) / len(datas_L1_error)

    def __str__(self):
        return 'Graph_L1_error'

#########################
#Regularization functions
#########################

class LP_regularization():
    def __init__(self, p):
        self.p = p

    def compute_metric(self, model):
        sum_squared = 0
        for param in model.parameters():
            param_p = torch.abs(param)**self.p
            sum_squared = sum_squared + param_p.sum()
        return sum_squared


    def __str__(self):
        return f'L{self.p}_regularization'


#####
#Loss
#####

#Useless here since there is only one step wise metric
# but it is written for good practice
#The loss is a step wise metric that is a linear combinasion of 
#other step wise metrics
# This class will become usefull if we want to add physics information or regularization

class Loss():
    def __init__(self, metrics_weights):
        #The weights of the metric linear combination should be declared here
        self.metrics_weights = metrics_weights

    def compute_metric(self, metrics):
        loss = 0
        for metric_name in metrics.keys():

            loss = loss + self.metrics_weights[metric_name.replace('validation_','').replace('train_','')]*metrics[metric_name]
            
        return loss

    def __str__(self):
        return 'Loss'


