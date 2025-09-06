# -*- coding: utf-8 -*-
"""
Created on Mon Jun 10 09:54:46 2024

@author: octav
"""

import os
import importlib
import random as rd

current_directory = __name__
current_directory = current_directory.strip('database_generator')
current_directory = current_directory.strip('__main__')


Nominal_mesh = importlib.import_module(current_directory+'Database_generator_programs.INP_manipulator_objects.nominal_mesh')
Damaged_mesh = importlib.import_module(current_directory+'Database_generator_programs.INP_manipulator_objects.damaged_mesh')
Damage_function = importlib.import_module(current_directory+'Database_generator_programs.INP_manipulator_objects.damage_function')
Load = importlib.import_module(current_directory+'Database_generator_programs.INP_manipulator_objects.load')
INP_manipulator = importlib.import_module(current_directory+'Database_generator_programs.INP_manipulator')
Abaqus_runner = importlib.import_module(current_directory+'Database_generator_programs.abaqus_runner')


N_datas = 50
N_load = 10

loads_nodes = [int(2021 + (i+1)*(2121- 2021)/N_load) for i in range(N_load)]
loads = [Load.Load(0, -10000,node_index) for node_index in loads_nodes]

datas_folder_path = 'C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Datas'
os.makedirs(datas_folder_path, exist_ok = True)

nominal_inp_file_path = 'C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Database_v2/Datas/Data_nominal/nominal.inp'
inp_manipulator = INP_manipulator.INP_manipulator(nominal_inp_file_path)
nominal_mesh = Nominal_mesh.Nominal_mesh(nominal_inp_file_path)

#Generating the inp files
for data_index in range(N_datas):
    N_damage = rd.randint(1,10)
    damage_functions = [Damage_function.Damage_function() for i in range(N_damage)]
    mesh = Damaged_mesh.Damaged_mesh(nominal_mesh, damage_functions)
    data_folder_name = f'Data_{data_index}'
    data_folder_path = os.path.join(datas_folder_path,data_folder_name)
    os.makedirs(data_folder_path, exist_ok = True)
    
    
    for load_index, load in enumerate(loads):
        inp_file_name = f'data_{data_index}_load_{load_index}'
        inp_manipulator.create_custom_inp(mesh, load, data_folder_path, inp_file_name)
    
    print(f'{data_folder_name} created\n')

        
#generating the odb files
abaqus_runner = Abaqus_runner.Abaqus_runner()
job_name = 'job_'
for data_folder_name in os.listdir(datas_folder_path):
    data_folder_path = os.path.join(datas_folder_path,data_folder_name)
    abaqus_runner.generate_odb_from_inp(data_folder_path, job_name)
print("Done")


######################################################################################################################################
#Once this script and nominal_database_generator have been run, run the abaqus_odb_to_data directly in the abaqus run script interface
#to write the fields reports
#Do not forget to put the right folder path in the abaqus_odb_to_data script before running it
#######################################################################################################################################

    
    
    