import os
import matplotlib.pyplot as plt
import importlib

current_directory = __name__
current_directory = current_directory.replace('graph_maker', '')
current_directory = current_directory.replace('__main__','')

Graph_maker = importlib.import_module(current_directory+'graph_maker')

class Graph_database_maker():
    def __init__(self):
        pass

    def make_database(self, mesh_database_folder_path, graph_database_folder_path):
        os.makedirs(graph_database_folder_path, exist_ok = True)
        nominal_mesh_data_folder_path = os.path.join(mesh_database_folder_path, 'Data_nominal')
        graph_maker = Graph_maker.Graph_maker(nominal_mesh_data_folder_path)
        
        
        database_distribution_delta_u1 = []
        database_distribution_delta_u2 = []
        database_distribution_d = []
        database_distribution_relative_x = [] 
        database_distribution_relative_y = []
        for mesh_data_folder_name in os.listdir(mesh_database_folder_path):
            if 'nominal' not in mesh_data_folder_name:
                data_index = mesh_data_folder_name.split('_')[-1]
                mesh_data_folder_path = os.path.join(mesh_database_folder_path, mesh_data_folder_name)
                distribution_delta_u1, distribution_delta_u2, distribution_d, distribution_relative_x, distribution_relative_y = graph_maker.process_data(mesh_data_folder_path, graph_database_folder_path, data_index)

                database_distribution_delta_u1 += distribution_delta_u1
                database_distribution_delta_u2 += distribution_delta_u2
                database_distribution_d += distribution_d
                database_distribution_relative_x +=  distribution_relative_x
                database_distribution_relative_y += distribution_relative_y

        distributions = [database_distribution_delta_u1, database_distribution_delta_u2, database_distribution_d, database_distribution_relative_x, database_distribution_relative_y]
        names = ['delta u1', 'delta u2', 'd', 'relative x', 'relative y']
        for i in range(5):
            plt.hist(distributions[i], bins=30, color='blue', edgecolor='black')

            if names[i] in 'd':
                plt.xlabel('d')
            else:
                plt.xlabel(f'{names[i]} (m)')

            if 'relative' in names[i]:
                plt.ylabel('Number of edges')
            else:
                plt.ylabel('Number of nodes')
            
            plt.title(f'Database - {names[i]} distribution')

            save_path = os.path.join(graph_database_folder_path, f'distribution_{names[i]}.png')
            plt.savefig(save_path)
            plt.clf()
            plt.close()


if __name__ == '__main__':
    graph_database_maker = Graph_database_maker()
    mesh_database_folder_path = '/teamspace/studios/this_studio/Mesh_database/Mesh_database'
    graph_database_folder_path = os.path.join('/teamspace/studios/this_studio', 'Graph_database')
    graph_database_maker.make_database(mesh_database_folder_path, graph_database_folder_path)