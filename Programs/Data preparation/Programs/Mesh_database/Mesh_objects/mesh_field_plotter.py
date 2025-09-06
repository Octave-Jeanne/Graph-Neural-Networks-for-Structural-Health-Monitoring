import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import griddata
import matplotlib.ticker as ticker

class Mesh_field_plotter():
    def __init__(self):
        self.x = []
        self.y = []
    
    #Plot the specified field with all the titles and axes labels
    def plot(self, raw_data, field, delta = ''):
        optionnal_plot_info = self.plot_without_labels(raw_data, field)
        plt.title(f'Raw Data {raw_data.index} - {delta}{field} {optionnal_plot_info}')
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        units = 'm'
        colormap_field_name = f'||{delta}{field}||'
        if field in 'd':
            units = 'scalar value'
            colormap_field_name = 'd'
        plt.colorbar(label=f'{colormap_field_name} ({units})')


    #Plot the specified field without any title or labels
    #This method is meant to be used in "plot"
    #Or by the "raw_data_media_processor" in the context of a larger plot
    def plot_without_labels(self, raw_data, field):
        #Since the shape of the structure is the same for all data this only needs to be done once
        if len(self.x) == 0:
            self.get_x_and_y_values(raw_data)
        
        plot_optionnal_info = ''

        if field in "u":
            plot_optionnal_info = self.plot_displacement_field(raw_data)
        
        else:
            self.plot_damage_field(raw_data)
        
        return plot_optionnal_info

    #Get all the x and y values taken by the nodes without repetition
    #This method is meant to be used once in "plot_without_label"
    def get_x_and_y_values(self, raw_data):
        all_x_values = [node.x for node in raw_data.nodes]
        all_y_values = [node.y for node in raw_data.nodes]

        self.x = np.unique(np.array(all_x_values))
        self.y = np.unique(np.array(all_y_values))
        self.X, self.Y = np.meshgrid(self.x, self.y)

    #Plot the displacement field without any title or labels
    #This method is meant to be used in "plot_without_labels"
    def plot_displacement_field(self, raw_data):
        norm, U1, U2 = self.get_displacement_field_data(raw_data)

        plt.figure(figsize=(10, 7))
        #Scale of the vectors length
        scale = 0.0001
        #Do not plot the vectors at every point for better lisibility
        step = 2
        # Plot the U1, U2 vector field
        plt.quiver(self.X[::step, ::step], self.Y[::step, ::step], U1[::step, ::step], U2[::step, ::step], color='black', scale_units='xy', width=0.002, scale=scale)

        # Plot the norm colorfield
        plt.contourf(self.X, self.Y, norm, alpha=0.5, cmap='jet')

        plot_optionnal_info = f'Vector scale 1 / {scale}'

        return plot_optionnal_info

    #Get the information on the displacement field data in the correct shape for the plot
    #This method is meant to be used in "plot_displacement_field"
    def get_displacement_field_data(self, raw_data):
        if len(self.x) == 0:
            self.get_x_and_y_values(raw_data)
        node_features = np.array([[node.x, node.y, node.u1, node.u2, node.magnitude_u] for node in raw_data.nodes])
        U1 = np.zeros_like(self.X)
        U2 = np.zeros_like(self.X)
        norm = np.zeros_like(self.X)
        for i, node in enumerate(raw_data.nodes):
            xi = np.where(self.x == node_features[i, 0])[0][0]
            yi = np.where(self.y == node_features[i, 1])[0][0]
            U1[yi, xi] = node_features[i, 2]
            U2[yi, xi] = node_features[i, 3]
            norm[yi, xi] = node_features[i, 4]
        
        return norm, U1, U2

    #Plot the damage field without any title or labels
    #This method is meant to be used in "plot_without_labels"
    def plot_damage_field(self, raw_data):
        D = self.get_damage_field(raw_data)
        plt.contourf(self.X, self.Y, D, alpha=0.5, cmap='jet')

    #Get the damage field values in the correct format for the plot
    def get_damage_field(self, raw_data):
        #Each node is assigned the averrage damage of the elements it belongs to
        for node in raw_data.nodes:
            node.d_list = []
        for element in raw_data.elements:
            for node in element.nodes:
                node.d_list.append(element.d)
        node_features = []
        for node in raw_data.nodes:
            node.d = sum(node.d_list) / len(node.d_list)
            node_features.append([node.x, node.y, node.d])
        
        node_features = np.array(node_features)
        D = np.zeros_like(self.X)

        for i, node in enumerate(raw_data.nodes):
            xi = np.where(self.x == node_features[i, 0])[0][0]
            yi = np.where(self.y == node_features[i, 1])[0][0]
            D[yi, xi] = node_features[i, 2]
        
        return D      