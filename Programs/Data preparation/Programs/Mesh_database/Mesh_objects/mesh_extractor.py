import os
import csv
import matplotlib.pyplot as plt
import importlib

current_directory = __name__
current_directory = current_directory.replace('mesh_extractor', '')
current_directory = current_directory.replace('__main__','')

Node = importlib.import_module(current_directory+'node')
Element = importlib.import_module(current_directory+'element')
Element_Set = importlib.import_module(current_directory+'element_set')
Mesh = importlib.import_module(current_directory+'mesh')

Mesh_field_plotter = importlib.import_module(current_directory+'mesh_field_plotter')
Mesh_distribution_plotter = importlib.import_module(current_directory+'mesh_distribution_plotter')

class Mesh_extractor():
    def __init__(self):
        self.mesh_field_plotter = Mesh_field_plotter.Mesh_field_plotter()
        self.mesh_distribution_plotter = Mesh_distribution_plotter.Mesh_distribution_plotter()

    #Extract and plot the specified mesh
    #Returns the mesh distribution for further processing
    def process_mesh(self, inp_file_path, result_file_path, saving_folder_path, index):
        mesh = self.extract_mesh(inp_file_path, result_file_path, index)
        distribution_u1, distribution_u2, distribution_d, distribution_magnitude_u = self.plot_mesh(mesh, saving_folder_path)
        self.save_mesh(mesh, saving_folder_path)
        return distribution_u1, distribution_u2, distribution_d, distribution_magnitude_u

    #Put the raw data features in the form of a standard graph
    #See description document for more info on the graph
    def extract_mesh(self, inp_file_path, result_file_path, index):
        nodes, elements, element_sets = self.extract_features_from_inp(inp_file_path, index)
        nodes = self.extract_features_from_result(result_file_path, nodes)
        mesh = Mesh.Mesh(index, nodes, elements)
        return mesh
         
    #Extract the nodes and elements raw features from the raw data inp file
    #This method is meant to be used in "extract_features"
    def extract_features_from_inp(self, inp_file_path, index):
        inp_file = open(inp_file_path, 'r')
        raw_data_inp = inp_file.readlines()
        inp_file.close()

        #Index of the line we currently are in the inp file reading
        line_index = 0

        #Extracting the node features means progressing in reading the file
        #Hence the line_index variable has to be updated
        line_index, nodes = self.extract_node_properties_from_inp(line_index, raw_data_inp)

        #Extracting the element features means progressing in reading the file
        #Hence the line_index variable has to be updated
        line_index, elements,  element_sets = self.extract_element_properties_from_inp(line_index, raw_data_inp, nodes, index)

        return nodes, elements, element_sets

    #Find the part where the nodes are declared and extract their index
    #and their coordinates
    #This will be summerized in a node list attributes self.nodes
    #This method is meant to be used in "extract_features_from_inp"
    def extract_node_properties_from_inp(self, line_index, raw_data_inp):

        #Find the beginning of the declaration of the nodes
        while '*Node' not in raw_data_inp[line_index]:
            line_index +=1
        line_index +=1
        

        #While we are declaring the nodes keep updating
        #the data node list attribute
        nodes = []
        while '*Element, type=CPS3' not in raw_data_inp[line_index]:
            line=raw_data_inp[line_index]
            line=line.strip("\n")
            line=line.split(',')
            node_index = int(line[0])
            node_x_coordinate = float(line[1])
            node_y_coordinate = float(line[2])
            node = Node.Node(node_index,node_x_coordinate,node_y_coordinate)
            nodes.append(node)
            line_index += 1

        return line_index, nodes

    #Find the part where the elements are declared and extract their 
    #nodes and their damage value
    #This will be summerized in a node list attributes self.elements
    #This method is meant to be used in "extract_features_from_inp"
    #After "extract_node_properties_from_inp" has been called
    def extract_element_properties_from_inp(self, line_index, raw_data_inp, nodes, index):
        line_index +=1
        elements = []

        #Find the element definition
        while '*Nset' not in raw_data_inp[line_index] and '*Elset' not in raw_data_inp[line_index]:
            line=raw_data_inp[line_index]
            line=line.split(',')
            
            #The elements are declared in order so we can just do this command
            element_index = int(line[0])

            #The nodes are declared in order so we can just do this command
            element_nodes = [nodes[int(i)-1] for i in line[1:]]
            element = Element.Element(element_index,element_nodes)
            elements.append(element)
            line_index+=1
        
        element_sets = []
        if str(index) in 'nominal':
            element_set = Element_Set.Element_set('nominal')
            element_set.E = 2e11
            element_set.mu = 0.3
            element_set.d = 0
            element_set.material_name = "Steel ODG"
            for element in elements :
                element.d = 0
                element_set.elements.append(element)
            return line_index, elements,  element_sets
        

        #Find the different element sets in order to find the material
        #properties of each element
        element_sets = []
        while '** Section' not in raw_data_inp[line_index]:
            set_name=raw_data_inp[line_index].split(',')
            set_name=set_name[-1].split('=')
            set_name=set_name[-1].strip('\n')
            element_set = Element_Set.Element_set(set_name)
            
            line_index+=1
            while '** Section' not in raw_data_inp[line_index] and '*Elset' not in raw_data_inp[line_index] :
                element_index = int(raw_data_inp[line_index].strip('\n').strip(','))
                #The elements are declared in order so we can just use this command
                element_set.elements.append(elements[element_index-1])
                line_index+=1

            
            element_sets.append(element_set)
        
        #Read the section definition to assign a material name to each
        #element set. This will be used to find their material properties
        element_sets_names = [element_set.name for element_set in element_sets]

        set_index=-1
        while '*End Part' not in raw_data_inp[line_index]:
            while '*Solid Section' not in raw_data_inp[line_index] and '*End Part' not in raw_data_inp[line_index]:
                line_index += 1
            
            if '*End Part' not in raw_data_inp[line_index]: 
                line = raw_data_inp[line_index]
                line = line.strip('\n')
                line = line.split(',')
                element_set_name = line[1].split('=')
                element_set_name = element_set_name[-1]
                material_name = line[2].split('=')
                material_name = material_name[-1]

                set_index = element_sets_names.index(element_set_name)
                element_sets[set_index].material_name = material_name
                line_index +=1
        
        #Assign material properties to each element set
        element_set_material_names = [element_set.material_name for element_set in element_sets]
        while '** STEP' not in raw_data_inp[line_index]:
            while '*Material' not in raw_data_inp[line_index] and '** STEP' not in raw_data_inp[line_index]:
                line_index +=1

            if '** STEP' not in raw_data_inp[line_index]:
                #Find the element set associated with the declared material
                line = raw_data_inp[line_index].strip('\n')
                
                material_name = line.split('=')
                material_name = material_name[-1]

                #Some materials were defined without being associated with
                #Any element set, hence the following "if" condition
                if material_name in element_set_material_names:
                    element_set_index = element_set_material_names.index(material_name)

                    #Assign the material properties to its associated element
                    #set
                    line_index += 4
                    line = raw_data_inp[line_index].strip('\n')
                    line = line.split(',')
                    element_sets[element_set_index].E = float(line[0])
                    element_sets[element_set_index].mu = float(line[1])
                line_index +=1

        #Find the nominal E to compute the damage value of each set
        nominal_element_set_index = element_sets_names.index('Nominal-Set')
        E_nom = element_sets[nominal_element_set_index].E

        #Compute the damage for each element set
        for element_set in element_sets:
            element_set.d = 1 - (element_set.E / E_nom)
            #Assign the computed damage value to each element of the set
            for element in element_set.elements:
                element.d = element_set.d

        return line_index, elements,  element_sets

    #Extract the nodes and elements raw features from the raw data
    #result file This method is meant to be used in "extract_features"
    def extract_features_from_result(self, result_file_path, nodes):
        raw_data_result_file = open(result_file_path,'r')
        raw_data_result = raw_data_result_file.readlines()
        raw_data_result_file.close()

        #find the begining of the intersting part of the raw data file (final step values)
        line_index=0
        while '   Frame: Increment      1: Step Time =    1.000' not in raw_data_result[line_index]:
            line_index+=1
        
        #find the index where the nodes features are being written
        while '-----------------------------------------------------------------\n' not in raw_data_result[line_index]:
            line_index+=1
    
        for line in raw_data_result[line_index+1:-2]:
            line=line.strip('\n')
            line=line.split(' ')
            
            
            #Collect the node features taking into account that multiple ' ' are used as a separators
            i=0
            while line[i]=='':
                i+=1
            node_index = int(line[i])
            i+=1
            while line[i]=='':
                i+=1
            nodes[node_index-1].magnitude_u = float(line[i])
            i+=1
            while line[i]=='':
                i+=1
            nodes[node_index-1].u1 = float(line[i])
            i+=1
            while line[i]=='':
                i+=1
            nodes[node_index-1].u2 = float(line[i])

        return nodes



    #Plot the mesh filed and its distribution
    def plot_mesh(self, mesh, saving_folder_path):
        scale = self.mesh_field_plotter.plot_displacement_field(mesh)
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {mesh.index} - u - {scale}')
        plt.colorbar(label = '||u|| (m)')
        plt.savefig(os.path.join(saving_folder_path, 'u.png'))
        plt.clf()
        plt.close()

        self.mesh_field_plotter.plot_damage_field(mesh)
        plt.xlabel('x (m)')
        plt.ylabel('y (m)')
        plt.title(f'Data {mesh.index} - d')
        plt.colorbar(label = 'd')
        plt.savefig(os.path.join(saving_folder_path, 'd.png'))
        plt.clf()
        plt.close()

        distribution_u1 = self.mesh_distribution_plotter.plot_without_labels(mesh, 'u1')
        plt.xlabel('u1 (m)')
        plt.ylabel('Number of nodes')
        plt.title(f'Data {mesh.index} - Distribution u1')
        plt.savefig(os.path.join(saving_folder_path, 'distribution_u1.png'))
        plt.clf()
        plt.close()

        distribution_u2 = self.mesh_distribution_plotter.plot_without_labels(mesh, 'u2')
        plt.xlabel('u2 (m)')
        plt.ylabel('Number of nodes')
        plt.title(f'Data {mesh.index} - Distribution u2')
        plt.savefig(os.path.join(saving_folder_path, 'distribution_u2.png'))
        plt.clf()
        plt.close()

        distribution_d = self.mesh_distribution_plotter.plot_without_labels(mesh, 'd')
        plt.xlabel('d')
        plt.ylabel('Number of elements')
        plt.title(f'Data {mesh.index} - Distribution d')
        plt.savefig(os.path.join(saving_folder_path, 'distribution_d.png'))
        plt.clf()
        plt.close()

        distribution_magnitude_u = self.mesh_distribution_plotter.plot_without_labels(mesh, '||u||')
        plt.xlabel('||u|| (m)')
        plt.ylabel('Number of nodes')
        plt.title(f'Data {mesh.index} - Distribution ||u||')
        plt.savefig(os.path.join(saving_folder_path, 'distribution_magnitude_u.png'))
        plt.clf()
        plt.close()

        return distribution_u1, distribution_u2, distribution_d, distribution_magnitude_u

    def save_mesh(self, mesh, saving_folder_path):
        self.save_nodes(mesh, saving_folder_path)
        self.save_elements(mesh, saving_folder_path)
    
    #Save the node info of the mesh in a csv file
    def save_nodes(self, mesh, saving_folder_path):
        nodes_save_file_path = os.path.join(saving_folder_path, 'nodes.csv')

        with open(nodes_save_file_path, mode = 'w') as file:
            writer = csv.writer(file)
            headings = ['Index', 'x', 'y', '||u||', 'u1', 'u2']
            writer.writerow(headings)

            for node_index, node in enumerate(mesh.nodes):
                row = [node_index, node.x, node.y, node.magnitude_u, node.u1, node.u2]
                writer.writerow(row)

    #Save the elements info of the mesh in a csv file
    def save_elements(self, mesh, saving_folder_path):
        elements_save_file_path = os.path.join(saving_folder_path, 'elements.csv')

        with open(elements_save_file_path, mode = 'w') as file:
            writer = csv.writer(file)
            headings = ['Index', 'index node 1', 'index node 2', 'index node 3', 'd']
            writer.writerow(headings)
            for element_index, element in enumerate(mesh.elements):
                row = [element_index] + [node.index for node in element.nodes] + [element.d]
                writer.writerow(row)
    
    

if __name__ == '__main__':
    inp_file_path = '/teamspace/studios/this_studio/Data/Raw data/inp_files/Damaged_Analysis_0.inp'
    result_file_path = '/teamspace/studios/this_studio/Data/Raw data/result_files/job_damaged_analysis_0_variables_data.txt'
    saving_folder_path = os.path.join('/teamspace/studios/this_studio', 'Test_mesh_extration')
    os.makedirs(saving_folder_path, exist_ok = True)
    mesh_extractor = Mesh_extractor()
    mesh_extractor.process_mesh(inp_file_path, result_file_path, saving_folder_path, 0)


