# -*- coding: utf-8 -*-
"""
Created on Wed Apr 24 12:07:15 2024

@author: octav
"""

from nominal_inp_processor import *
from damaged_areas_generator import *
import subprocess
import random as rd
import os
import sys
import time

#########################################
#Global parameters of the data generation
#########################################
#Nominal Young Modulus (GPa)
E_nominal=2

#Number of data to generate
N_data=50
#Folder to store the data
data_folder_path="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/DataBase/Data"
#Folder to store the inp files
inp_folder_path="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/DataBase/inp files"
#Nominal inp file path
nominal_inp_path="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/Nominal 2D Beam/nominal.inp"
#prefixe inp file name
prefixe_inp_file_name="Damaged_Analysis_"
#prefixe job name
prefixe_job_name="job_damaged_analysis_"
#prefixe model name
prefixe_model_name="damaged_model_"
#Abaqus to data python script path
path_abaqus_to_data="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/Codes to generate the database/database generation codes/abaqus_script_odb_to_data.py"
#Folder to store the odb files
odb_folder_path="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/DataBase/odb files"

#######################
#inp processor creation
#######################

inp_processor=Processor_nominal_inp(nominal_inp_path,inp_folder_path,odb_folder_path)

##########################################
##########################################
#Data generation
##########################################
##########################################

for data_number in range(N_data):
    #######################################
    #Local parameters of the data generated
    #######################################
    
    #Number of damaged areas
    N_damaged_areas=rd.randint(1,10)
    
    ################################
    #Generation of the damaged areas
    ################################
    
    list_damages_areas = [generate_ball_area() for i in range(N_damaged_areas) ]
    list_damages_magnitudes = [generate_damage_magnitude(E_nominal) for i in range(N_damaged_areas)] 
    
    #print(list_damages_magnitudes)
    
    ##############################################################
    #Generation of the inp file corresponding to the damaged model
    ##############################################################
    
    file_name=prefixe_inp_file_name+str(data_number)
    job_name=prefixe_job_name+str(data_number)
    model_name=prefixe_model_name+str(data_number)
    
    inp_processor.generate_inp_file(list_damages_areas,list_damages_magnitudes,file_name,job_name,model_name)
    
    
    
    
    
    ################################
    #Generate odb file from inp file
    ################################
    path_inp=inp_folder_path+"/"+file_name
    cmd=f'abaqus job={job_name} input="{path_inp}"'
    #print(cmd)
    subprocess.run(cmd, shell=True,cwd=odb_folder_path)
    
    ###############################################################################################
    #If the code freeze it means that the windows command terminal is waiting for clarification
    #To fix this kill the code and the kernel. Then delete all the files from the odb files folder.
    ###############################################################################################
    
    # Time break to let some processes finish on Abaqus
    print('\nTime break, Abaqus is closing files...')
    time.sleep(10)

##################################
#Data extraction from the odb file
##################################

cmd = f"abaqus cae noGui=abaqus_script_odb_to_data.py"
completed_process=subprocess.run(cmd, shell=True,cwd=data_folder_path)
# print(completed_process.returncode)
# error_output = completed_process.stderr.decode()
# print('\n\n\n',error_output)


    
    
    
    