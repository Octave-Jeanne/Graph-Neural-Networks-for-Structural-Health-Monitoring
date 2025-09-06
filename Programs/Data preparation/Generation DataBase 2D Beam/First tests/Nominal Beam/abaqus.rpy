# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2016.HF2 replay file
# Internal Version: 2016_01_20-01.35.00 126859
# Run by octav on Thu Apr 18 11:44:12 2024
#

# from driverUtils import executeOnCaeGraphicsStartup
# executeOnCaeGraphicsStartup()
#: Executing "onCaeGraphicsStartup()" in the site directory ...
#: Abaqus Error: Execution of "onCaeGraphicsStartup()" in the site directory failed.
#:   File "C:\Program Files\Dassault Systemes\SimulationServices\V6R2016x\win_b64\SMA\site\graphicsConfig.env", line 387, in onCaeGraphicsStartup
#:     elif glRenderer[32] == "Mobile Intel(R) 4 Series Express":
#: IndexError: string index out of range
#: 
#: This error may have occurred due to a change to the Abaqus Scripting
#: Interface. Please see the Abaqus Scripting Manual for the details of
#: these changes. Also see the "Example environment files" section of 
#: the Abaqus Site Guide for up-to-date examples of common tasks in the
#: environment file.
from abaqus import *
from abaqusConstants import *
session.Viewport(name='Viewport: 1', origin=(0.0, 0.0), width=159.524993896484, 
    height=120.149993896484)
session.viewports['Viewport: 1'].makeCurrent()
session.viewports['Viewport: 1'].maximize()
from caeModules import *
from driverUtils import executeOnCaeStartup
executeOnCaeStartup()
openMdb('Nominal2DBeam.cae')
#: The model database "C:\Users\octav\Documents\Cours\M1-MIP\Stage\Travail de stage\Generation DataBase 2D Beam\Nominal Beam\Nominal2DBeam.cae" has been opened.
session.viewports['Viewport: 1'].setValues(displayedObject=None)
session.viewports['Viewport: 1'].partDisplay.geometryOptions.setValues(
    referenceRepresentation=ON)
p = mdb.models['Model-1'].parts['Part-1']
session.viewports['Viewport: 1'].setValues(displayedObject=p)
session.viewports['Viewport: 1'].partDisplay.setValues(mesh=ON)
session.viewports['Viewport: 1'].partDisplay.meshOptions.setValues(
    meshTechnique=ON)
session.viewports['Viewport: 1'].partDisplay.geometryOptions.setValues(
    referenceRepresentation=OFF)
