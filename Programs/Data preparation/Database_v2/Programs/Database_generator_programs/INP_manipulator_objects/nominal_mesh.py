# -*- coding: utf-8 -*-
"""
Created on Sat Jun  8 17:34:53 2024

@author: octav
"""

import importlib

current_directory = __name__
current_directory = current_directory.strip('nominal_mesh')
current_directory = current_directory.strip('__main__')

Node = importlib.import_module(current_directory+'node')
Element = importlib.import_module(current_directory+'element')
Element_Set = importlib.import_module(current_directory+'element_set')

class Nominal_mesh():
    def __init__(self,inp_file_path):
        self.inp_file_path = inp_file_path


        self.extract_features_from_inp(inp_file_path)


    
    
         
    
    def extract_features_from_inp(self,inp_file_path):
        inp_file = open(inp_file_path, 'r')
        raw_data_inp = inp_file.readlines()
        inp_file.close()

        #Index of the line we currently are in the inp file reading
        line_index = 0

        #Extracting the node features means progressing in reading the file
        #Hence the line_index variable has to be updated
        line_index = self.extract_node_properties_from_inp(line_index,raw_data_inp)

        #Extracting the element features means progressing in reading the file
        #Hence the line_index variable has to be updated
        line_index = self.extract_element_properties_from_inp(line_index,raw_data_inp)

    #Find the part where the nodes are declared and extract their index
    #and their coordinates
    #This will be summerized in a node list attributes self.nodes
    #This method is meant to be used in "extract_features_from_inp"
    def extract_node_properties_from_inp(self,line_index,raw_data_inp):

        #Find the beginning of the declaration of the nodes
        while '*Node' not in raw_data_inp[line_index]:
            line_index +=1
        line_index +=1
        

        #While we are declaring the nodes keep updating
        #the data node list attribute
        self.nodes = []
        while '*Element, type=CPS3' not in raw_data_inp[line_index]:
            line=raw_data_inp[line_index]
            line=line.strip("\n")
            line=line.split(',')
            node_index = int(line[0])
            node_x_coordinate = float(line[1])
            node_y_coordinate = float(line[2])
            node = Node.Node(node_index,node_x_coordinate,node_y_coordinate)
            self.nodes.append(node)
            line_index += 1

        return line_index

    #Find the part where the elements are declared and extract their 
    #nodes and their damage value
    #This will be summerized in a node list attributes self.elements
    #This method is meant to be used in "extract_features_from_inp"
    #After "extract_node_properties_from_inp" has been called
    def extract_element_properties_from_inp(self,line_index,raw_data_inp):
        line_index +=1
        self.elements = []
        

        #Find the element definition
        while '*Nset' not in raw_data_inp[line_index]:
            line=raw_data_inp[line_index]
            line=line.split(',')

            #The elements are declared in order so we can just do this command
            element_index = int(line[0])

            #The nodes are declared in order so we can just do this command
            element_nodes = [self.nodes[int(i)-1] for i in line[1:]]
            element = Element.Element(element_index,element_nodes)
            self.elements.append(element)
            line_index+=1
        
        while '*Elset' not in raw_data_inp[line_index]:
            line_index+=1
       
        line = raw_data_inp[line_index]
        line = line.split(',')
        element_set_name = line[1].split('=')
        element_set_name = element_set_name[-1]
        
       
        
        while '*Material' not in raw_data_inp[line_index]:
            line_index += 1
        
        line = raw_data_inp[line_index]
        
       
        material_name = line.split(',')
        material_name = material_name[-1].split('=')
        material_name = material_name[-1]
        
        line_index += 4
        
        line = raw_data_inp[line_index]
        line = line.split(',')
       
        E = float(line[0])
        mu = float(line[1])
        
        self.nominal_set = Element_Set.Element_set(element_set_name)
        self.nominal_set.material_name = material_name
        self.nominal_set.E = E
        self.nominal_set.mu = mu
        self.nominal_set.d = 0
        
        for element in self.elements:
            element.d = 0
            self.nominal_set.elements.append(element)
        
        

        return line_index
    
    

    





if __name__ == '__main__':
    mesh = Nominal_mesh('C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Data/Data_nominal/nominal.inp')
    
    print(mesh.nodes[0])
    print(mesh.nominal_set)
   
