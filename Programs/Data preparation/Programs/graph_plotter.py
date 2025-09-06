import numpy as np
import matplotlib.pyplot as plt

class Graph_plotter():   
    def __init__(self):
        self.x_edge = []
        self.y_edge = []
        self.x_node = []
        self.y_node = []


    def plot_field(self, graph, field_type, field_id):
        if field_type in 'node_feature':
            if len(self.x_node) == 0:
                self.get_node_coordinates(graph)
            plot_info = self.sub_plot_field(self.x_node, self.y_node, self.x_node_with_redundancies, self.y_node_with_redundancies, self.X_node, self.Y_node, graph.x, field_id)

        elif field_type in 'node_feature_ground_truth':
            if len(self.x_node) == 0:
                self.get_node_coordinates(graph)
            plot_info = self.sub_plot_field(self.x_node, self.y_node, self.x_node_with_redundancies, self.y_node_with_redundancies, self.X_node, self.Y_node, graph.y, field_id)
        
        else:
            if len(self.x_edge) == 0:
                self.get_edge_coordinates(graph)
            plot_info = self.sub_plot_field(self.x_edge, self.y_edge, self.x_edge_with_redundancies, self.y_edge_with_redundancies, self.X_edge, self.Y_edge, graph.edge_attr, field_id)
        
        return plot_info

    #Compute the space coordinates of each node in a way
    #that is compatible with a 3D plot
    def get_node_coordinates(self, graph):
        self.x_node_with_redundancies = graph.pos[:,0].numpy()
        self.y_node_with_redundancies = graph.pos[:,1].numpy()
        self.x_node = np.unique(self.x_node_with_redundancies)
        self.y_node = np.unique(self.y_node_with_redundancies)
        self.X_node, self.Y_node = np.meshgrid(self.x_node, self.y_node)

    
    #Compute the space coordinates of each edge's middle in a way
    #that is compatible with a 3D plot
    def get_edge_coordinates(self, graph):
        self.x_edge_with_redundancies = graph.pos[graph.edge_index[0] - 1, 0] + (graph.pos[graph.edge_index[1] - 1, 0] - graph.pos[graph.edge_index[0] - 1, 0]) /2
        self.x_edge_with_redundancies = self.x_edge_with_redundancies.numpy()
        self.x_edge = np.unique(self.x_edge_with_redundancies)
        self.y_edge_with_redundancies = graph.pos[graph.edge_index[0] - 1, 1] + (graph.pos[graph.edge_index[1] - 1, 1] - graph.pos[graph.edge_index[0] - 1, 1]) /2
        self.y_edge_with_redundancies = self.y_edge_with_redundancies.numpy()
        self.y_edge = np.unique(self.y_edge_with_redundancies)
        self.X_edge, self.Y_edge = np.meshgrid(self.x_edge, self.y_edge)

    def sub_plot_field(self, x, y, x_with_redundancies, y_with_redundancies, X, Y, features, field_id):
        if type(field_id) == list:
            field_norm, field_1, field_2 = self.get_vector_field(x, y, x_with_redundancies, y_with_redundancies, X, Y, features[:, field_id[0]], features[:, field_id[1]])
            plot_info = self.plot_vector_field(X, Y, field_norm, field_1, field_2)

        else:
            field = self.get_scalar_field(x, y, x_with_redundancies, y_with_redundancies, X, Y, features[:, field_id])
            plot_info = self.plot_scalar_field(X, Y, field)
        
        return plot_info

    @staticmethod
    def get_vector_field(x, y, x_with_redundancies, y_with_redundancies, X, Y, v1, v2):
        field_1 = np.zeros_like(X)
        field_2 = np.zeros_like(X)
        field_norm = np.zeros_like(X)

        for feature_index, feature in enumerate(v1):
            xi = np.where(x == x_with_redundancies[feature_index])[0][0]
            yi = np.where(y == y_with_redundancies[feature_index])[0][0]
            field_1[yi, xi] = v1[feature_index].item()
            field_2[yi, xi] = v2[feature_index].item()
            field_norm[yi, xi] = (v1[feature_index].item()**2 + v2[feature_index].item()**2)**0.5

        return field_norm, field_1, field_2

    @staticmethod
    def plot_vector_field(X, Y, field_norm, field_1, field_2):
        plt.figure(figsize=(10, 7))
        #Scale of the vectors length
        scale = 0.0001
        #Do not plot the vectors at every point for better lisibility
        step = 2
        # Plot the vector field
        plt.quiver(X[::step, ::step], Y[::step, ::step], field_1[::step, ::step], field_2[::step, ::step], color='black', scale_units='xy', width=0.002, scale=scale)

        # Plot the norm colorfield
        plt.contourf(X, Y, field_norm, alpha=0.5, cmap='jet')

        plot_optionnal_info = f'Vector scale 1 / {scale}'

        return plot_optionnal_info


    @staticmethod
    def get_scalar_field(x, y, x_with_redundancies, y_with_redundancies, X, Y, v):
        field = np.zeros_like(X)

        for feature_index, feature in enumerate(v):
            xi = np.where(x == x_with_redundancies[feature_index])[0][0]
            yi = np.where(y == y_with_redundancies[feature_index])[0][0]
            field[yi, xi] = feature.item()
        
        return field

    @staticmethod
    def plot_scalar_field(X, Y, field):
        plt.contourf(X, Y, field, alpha=0.5, cmap='jet')


    def plot_distribution(self, graph, field_type, field_id):
        if field_type in 'node_feature':
            distribution = self.get_distribution(graph.x, field_id)

        elif field_type in 'node_feature_ground_truth':
            distribution = self.get_distribution(graph.y, field_id)

        else:
            distribution = self.get_distribution(graph.edge_attr, field_id)

        plt.hist(distribution, bins=30, color='blue', edgecolor='black')

        return distribution

    @staticmethod
    def get_distribution(features, field_id):
        if type(field_id) == list:
            distribution = []
            for index in field_id:
                distribution += features[:, index].tolist()
            return distribution
        
        return features[:, field_id].tolist()