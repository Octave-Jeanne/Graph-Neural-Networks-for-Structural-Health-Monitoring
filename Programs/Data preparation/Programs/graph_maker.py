from torch_geometric.data import Data
import os
import torch
import importlib
import matplotlib.pyplot as plt

current_directory = __name__
current_directory = current_directory.replace('graph_maker', '')
current_directory = current_directory.replace('__main__','')

Node = importlib.import_module(current_directory+'Mesh_database.Mesh_objects.node')
Element = importlib.import_module(current_directory+'Mesh_database.Mesh_objects.element')
Mesh = importlib.import_module(current_directory+'Mesh_database.Mesh_objects.mesh')
Graph_plotter = importlib.import_module(current_directory+'graph_plotter')

class Graph_maker():
    def __init__(self, nominal_mesh_data_folder_path):
        self.graph_plotter = Graph_plotter.Graph_plotter()
        self.nominal_input_data, nominal_ground_truth = self.mesh_to_graph(nominal_mesh_data_folder_path, 'nominal')

    #Load the mesh data
    #Turn it into a graph data
    #Plot and save it
    def process_data(self, mesh_data_folder_path, graph_database_folder_path, data_index):
        input_data, ground_truth = self.mesh_to_graph(mesh_data_folder_path, data_index)
        input_data.x = input_data.x - self.nominal_input_data.x
        self.save_data(input_data, ground_truth, graph_database_folder_path, data_index)
        distribution_delta_u1, distribution_delta_u2, distribution_d, distribution_relative_x, distribution_relative_y = self.plot_data(input_data, ground_truth, graph_database_folder_path, data_index)

        return distribution_delta_u1, distribution_delta_u2, distribution_d, distribution_relative_x, distribution_relative_y

    def mesh_to_graph(self, mesh_data_folder_path, data_index):
        mesh = self.extract_mesh(mesh_data_folder_path, data_index)
        num_nodes = len(mesh.nodes)
        node_displacements = self.extract_node_displacement_from_mesh(mesh)
        node_positions = self.extract_node_position_from_mesh(mesh)
        node_damage = self.extract_node_damage_from_mesh(mesh)
        graph_connectivity = self.extract_graph_connectivity_from_mesh(mesh)
        nodes_relative_position = self.compute_nodes_relative_position(node_positions, graph_connectivity)

        input_data = Data(x = node_displacements, edge_attr = nodes_relative_position, edge_index = graph_connectivity, pos = node_positions, num_nodes = num_nodes)
        ground_truth = Data(x = node_damage, edge_index = graph_connectivity, pos = node_positions, num_nodes = num_nodes)

        return input_data, ground_truth

    def extract_mesh(self, mesh_data_folder_path, data_index):
        nodes = self.extract_mesh_node_features(mesh_data_folder_path)
        elements = self.extract_mesh_element_features(mesh_data_folder_path, nodes)
        return Mesh.Mesh(data_index, nodes, elements)

    def extract_mesh_node_features(self, mesh_data_folder_path):
        node_file_path = os.path.join(mesh_data_folder_path, 'nodes.csv')
        nodes = []
        with open(node_file_path, mode = 'r') as file:
            content = file.readlines()
            for line in content[1:]:
                line = line.strip('\n').split(',')
                index = int(line[0]) + 1
                x = float(line[1])
                y = float(line[2])
                magnitude_u = float(line[3])
                u1 = float(line[4])
                u2 = float(line[5])
                node = Node.Node(index, x, y)
                node.u1 = u1
                node.u2 = u2
                node.magnitude_u = magnitude_u
                nodes.append(node)
        return nodes

    def extract_mesh_element_features(self, mesh_data_folder_path, nodes):
        element_file_path = os.path.join(mesh_data_folder_path, 'elements.csv')
        elements = []
        with open(element_file_path, mode = 'r') as file:
            content = file.readlines()
            for line in content[1:]:
                line = line.strip('\n').split(',')
                index = int(line[0])
                node_1 = nodes[[node.index for node in nodes].index(int(line[1]))]
                node_2 = nodes[[node.index for node in nodes].index(int(line[2]))]
                node_3 = nodes[[node.index  for node in nodes].index(int(line[3]))]
                d = float(line[4])

                element = Element.Element(index, [node_1, node_2, node_3])
                element.d = d
                elements.append(element)
        return elements

    def extract_node_displacement_from_mesh(self, mesh):
        node_displacement = torch.zeros((len(mesh.nodes), 2))
        for node_index, node in enumerate(mesh.nodes):
            node_displacement[node_index, 0] = node.u1
            node_displacement[node_index, 1] = node.u2
        return node_displacement

    def extract_node_position_from_mesh(self, mesh):
        node_position = torch.zeros((len(mesh.nodes), 2))
        for node_index, node in enumerate(mesh.nodes):
            node_position[node_index, 0] = node.x
            node_position[node_index, 1] = node.y
        return node_position

    def extract_node_damage_from_mesh(self, mesh):
        node_damage = torch.zeros((len(mesh.nodes), 1))
        for node_index, node in enumerate(mesh.nodes):
            number_elements_containing_node = 0
            sum_d = 0
            for element in mesh.elements:
                if node.index in [node.index for node in element.nodes]:
                    sum_d += element.d
                    number_elements_containing_node += 1
            node_damage[node_index, 0] = sum_d / number_elements_containing_node
        return node_damage

    def extract_graph_connectivity_from_mesh(self, mesh):
        graph_connectivity_transpose = []

        for element in mesh.elements:
            edge_1 = [element.nodes[0].index, element.nodes[1].index]
            edge_2 = [element.nodes[1].index, element.nodes[2].index]
            edge_3 = [element.nodes[2].index, element.nodes[0].index]

            if edge_1 not in graph_connectivity_transpose and edge_1.reverse() not in graph_connectivity_transpose:
                graph_connectivity_transpose.append(edge_1)
            
            if edge_2 not in graph_connectivity_transpose and edge_2.reverse() not in graph_connectivity_transpose:
                graph_connectivity_transpose.append(edge_2)

            if edge_3 not in graph_connectivity_transpose and edge_3.reverse() not in graph_connectivity_transpose:
                graph_connectivity_transpose.append(edge_3)
        graph_connectivity = torch.transpose(torch.tensor(graph_connectivity_transpose), 0, 1)
        return graph_connectivity

    def compute_nodes_relative_position(self, node_position, graph_connectivity):
        nodes_relative_position = torch.abs(node_position[graph_connectivity[1] - 1] - node_position[graph_connectivity[0] - 1])
        return nodes_relative_position

    def save_data(self, input_data, ground_truth, graph_database_folder_path, data_index):
        data_folder_path = os.path.join(graph_database_folder_path, f'Data_{data_index}')
        os.makedirs(data_folder_path, exist_ok = True)
        input_data_saving_path = os.path.join(data_folder_path, 'input.pt')
        torch.save(input_data, input_data_saving_path)
        ground_truth_saving_path = os.path.join(data_folder_path, 'ground_truth.pt')
        torch.save(ground_truth, ground_truth_saving_path)

    def plot_data(self, input_data, ground_truth, graph_database_folder_path, data_index):
        self.plot_fields(input_data, ground_truth, graph_database_folder_path, data_index)
        distribution_delta_u1, distribution_delta_u2, distribution_d, distribution_relative_x, distribution_relative_y = self.plot_distributions(input_data, ground_truth, graph_database_folder_path, data_index)
        return distribution_delta_u1, distribution_delta_u2, distribution_d, distribution_relative_x, distribution_relative_y

    def plot_fields(self, input_data, ground_truth, graph_database_folder_path, data_index):
        data_folder_path = os.path.join(graph_database_folder_path, f'Data_{data_index}')

        displacement_save_path = os.path.join(data_folder_path, 'u.png')
        scale = self.graph_plotter.plot_field(input_data, 'node_feature', [0,1])
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {data_index} - Delta u - {scale}')
        plt.colorbar(label = '||Delta u||')
        plt.savefig(displacement_save_path)
        plt.clf()
        plt.close()

        damage_save_path = os.path.join(data_folder_path, 'd.png')
        scale = self.graph_plotter.plot_field(ground_truth, 'node_feature', 0)
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {data_index} - d - {scale}')
        plt.colorbar(label = 'd')
        plt.savefig(damage_save_path)
        plt.clf()
        plt.close()

        relative_x_save_path = os.path.join(data_folder_path, 'relative_x.png')
        scale = self.graph_plotter.plot_field(input_data, 'edge_feature', [0,1])
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {data_index} - relative position - {scale}')
        plt.colorbar(label = '|| relative x || (m)')
        plt.savefig(relative_x_save_path)
        plt.clf()
        plt.close()

    def plot_distributions(self, input_data, ground_truth, graph_database_folder_path, data_index):
        data_folder_path = os.path.join(graph_database_folder_path, f'Data_{data_index}')

        distribution_delta_u1_save_path = os.path.join(data_folder_path, 'distribution_u1.png')
        distribution_delta_u1 = self.graph_plotter.plot_distribution(input_data, 'node_feature', 0)
        plt.xlabel('delta u1 (m)')
        plt.ylabel('Number of nodes')
        plt.title(f'Data {data_index} - Distribution delta u1')
        plt.savefig(distribution_delta_u1_save_path)
        plt.clf()
        plt.close()

        distribution_delta_u2_save_path = os.path.join(data_folder_path, 'distribution_u2.png')
        distribution_delta_u2 = self.graph_plotter.plot_distribution(input_data, 'node_feature', 1)
        plt.xlabel('delta u2 (m)')
        plt.ylabel('Number of nodes')
        plt.title(f'Data {data_index} - Distribution delta u2')
        plt.savefig(distribution_delta_u2_save_path)
        plt.clf()
        plt.close()

        distribution_d_save_path = os.path.join(data_folder_path, 'distribution_d.png')
        distribution_d = self.graph_plotter.plot_distribution(ground_truth, 'node_feature', 0)
        plt.xlabel('d')
        plt.ylabel('Number of nodes')
        plt.title(f'Data {data_index} - Distribution d')
        plt.savefig(distribution_d_save_path)
        plt.clf()
        plt.close()

        distribution_relative_x_save_path = os.path.join(data_folder_path, 'distribution_relative_x.png')
        distribution_relative_x = self.graph_plotter.plot_distribution(input_data, 'edge_feature', 0)
        plt.xlabel('relative x (m)')
        plt.ylabel('Number of edges')
        plt.title(f'Data {data_index} - Distribution relative x')
        plt.savefig(distribution_relative_x_save_path)
        plt.clf()
        plt.close()

        distribution_relative_y_save_path = os.path.join(data_folder_path, 'distribution_relative_y.png')
        distribution_relative_y = self.graph_plotter.plot_distribution(input_data, 'edge_feature', 1)
        plt.xlabel('relative y (m)')
        plt.ylabel('Number of edges')
        plt.title(f'Data {data_index} - Distribution relative y')
        plt.savefig(distribution_relative_y_save_path)
        plt.clf()
        plt.close()

        return distribution_delta_u1, distribution_delta_u2, distribution_d, distribution_relative_x, distribution_relative_y






    
    





if __name__ == '__main__':
    mesh_data_folder_path = '/teamspace/studios/this_studio/Mesh_database/Mesh_database/Data_nominal'
    graph_maker = Graph_maker(mesh_data_folder_path)
