'''
    This script appears to open an Abaqus output database (ODB), iterate over frames, and write the nodal
    displacements (U) to a text file for each frame. It is assumed that the script is run within the directory
    containing the ODB file of interest. If you want to extract additional data or make other modifications,
    you can adapt the script as needed.
'''


from abaqus import *
from abaqusConstants import *
from viewerModules import *
from driverUtils import executeOnCaeStartup


#################SOME FUNCTIONS#########################
def find_odb_files(folder):
    odb_files = []  # List to store found .odb files
    for item in os.listdir(folder):
        item_path = os.path.join(folder, item)
        if os.path.isdir(item_path):
            # If it's a subfolder, dive into it and extend the list with the files found in it
            subfolder_odb_files = find_odb_files(item_path)
            odb_files.extend(subfolder_odb_files)
        elif os.path.isfile(item_path) and item.endswith('.odb'):
            #print("Found .odb file:", item_path)
            odb_files.append(item_path)  # Add the file to the list
    return odb_files
##############################################################




#odb_files_path="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/DataBase/odb files"
odb_files_path="C:/Users/octav/Documents/Cours/M1-MIP/Stage/Travail de stage/Generation DataBase 2D Beam/Nominal 2D Beam"

# Create a viewport and set it as the current one
session.Viewport(name='Viewport: 1',
             origin=(0.0, 0.0),
             width=253.28515625,
             height=127.874992370605)
session.viewports['Viewport: 1'].makeCurrent()
session.viewports['Viewport: 1'].maximize()
executeOnCaeStartup()

# Call the function to start looping through folders
odb_files = find_odb_files(odb_files_path)

#print(odb_files)

for odb_file in odb_files:
    #print(os.path.splitext(odb_file)[0])
    # Open the identified .odb file
    odb_session = session.openOdb(name=odb_file)

    # Set the current displayed object in the viewport to the opened .odb
    session.viewports['Viewport: 1'].setValues(displayedObject=odb_session)

    # Access the .odb file using its name
    odb = session.odbs[odb_file]

    # Extracting Step 1, assuming there is only one step
    step1 = odb_session.steps.values()[0]
    
    print(step1)


    # Loop over all frames in Step 1
    for count, i in enumerate(odb_session.steps[step1.name].frames):

        # Set the frame to display in the viewport
        session.viewports['Viewport: 1'].odbDisplay.setFrame(step=0, frame=count)

        # Configure field report options
        session.fieldReportOptions.setValues(printTotal=OFF,
                                             printMinMax=OFF,)
                                             #numberFormat=nf)

        # Write a field report to a text file
        session.writeFieldReport(
            fileName=os.path.splitext(odb_file)[0] + '_variables_data.txt',
            append=ON,
            sortItem='Element Label',
            odb=odb,
            step=0,
            frame=count,
            outputPosition=NODAL,
            variable=(
                ('U', NODAL),  # Nodal displacements
                  # Nodal tension                    

            ))
        
        


                # ('PE', INTEGRATION_POINT),
                # ('PEMAG', INTEGRATION_POINT),
                # ('S', INTEGRATION_POINT),
                
                
    # # Interpolate stresses to the nodes
    
    
    # session.printIntersections(
    #     fileName=os.path.splitext(odb_file)[0] + '_stress_nodal.txt',
    #     format=CSV,
    #     append=OFF,
    #     odb=odb,
    #     step=0,
    #     frame=count,
    #     instance=None,
    #     leaf=MODEL,
    #     position=NODAL,
    #     variable=((('S', INTEGRATION_POINT, ((INVARIANT, 'Mises'),)), NODAL, ((INVARIANT, 'Mises'),)),)
    # )
    # Close the .odb file
    odb.close()


