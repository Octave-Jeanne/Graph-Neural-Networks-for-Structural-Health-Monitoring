# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2016.HF2 replay file
# Internal Version: 2016_01_20-01.35.00 126859
# Run by octav on Fri Apr 19 11:19:42 2024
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
    height=99.6749954223633)
session.viewports['Viewport: 1'].makeCurrent()
session.viewports['Viewport: 1'].maximize()
from caeModules import *
from driverUtils import executeOnCaeStartup
executeOnCaeStartup()
openMdb('tutorialExemple.cae')
#: The model database "C:\Users\octav\Documents\Cours\M1-MIP\Stage\Travail de stage\Generation DataBase 2D Beam\Test Field dependant properties using FORTRAN routines\Tutorial exemple\tutorialExemple.cae" has been opened.
session.viewports['Viewport: 1'].setValues(displayedObject=None)
session.viewports['Viewport: 1'].partDisplay.geometryOptions.setValues(
    referenceRepresentation=ON)
p = mdb.models['Model-1'].parts['Part-1']
session.viewports['Viewport: 1'].setValues(displayedObject=p)
a = mdb.models['Model-1'].rootAssembly
session.viewports['Viewport: 1'].setValues(displayedObject=a)
session.viewports['Viewport: 1'].assemblyDisplay.setValues(
    optimizationTasks=OFF, geometricRestrictions=OFF, stopConditions=OFF)
mdb.jobs['Job-1'].submit(consistencyChecking=OFF)
#: The job input file "Job-1.inp" has been submitted for analysis.
#: Error in job Job-1: Problem during compilation - C:\Users\octav\Documents\Cours\M1-MIP\Stage\Travail de stage\Generation DataBase 2D Beam\Test Field dependant properties using FORTRAN routines\Tutorial exemple\USDFLD_tutorialExemple.for
#: Job Job-1 aborted due to errors.
mdb.jobs['Job-1'].submit(consistencyChecking=OFF)
#: The job input file "Job-1.inp" has been submitted for analysis.
#: Error in job Job-1: Problem during compilation - C:\Users\octav\Documents\Cours\M1-MIP\Stage\Travail de stage\Generation DataBase 2D Beam\Test Field dependant properties using FORTRAN routines\Tutorial exemple\USDFLD_tutorialExemple.for
#: Job Job-1 aborted due to errors.
