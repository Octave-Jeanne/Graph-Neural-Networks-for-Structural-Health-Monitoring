# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2016.HF2 replay file
# Internal Version: 2016_01_20-01.35.00 126859
# Run by octav on Thu Apr 18 15:18:22 2024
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
openMdb('BasePart.cae')
#: The model database "C:\Users\octav\Documents\Cours\M1-MIP\Stage\Travail de stage\Generation DataBase 2D Beam\Beam using distribution\BasePart.cae" has been opened.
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
p = mdb.models['Model-1'].parts['Part-1']
p.seedPart(size=0.1, deviationFactor=0.1, minSizeFactor=0.1)
p = mdb.models['Model-1'].parts['Part-1']
f = p.faces
pickedRegions = f.getSequenceFromMask(mask=('[#1 ]', ), )
p.setMeshControls(regions=pickedRegions, elemShape=TRI)
p = mdb.models['Model-1'].parts['Part-1']
p.generateMesh()
session.viewports['Viewport: 1'].view.setValues(nearPlane=18.6243, 
    farPlane=22.1679, width=10.1181, height=5.38867, viewOffsetX=0.195393, 
    viewOffsetY=0.778282)
mdb.meshEditOptions.setValues(enableUndo=True, maxUndoCacheElements=0.5)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
session.viewports['Viewport: 1'].view.setValues(nearPlane=18.6726, 
    farPlane=22.1195, width=9.84192, height=5.24156, viewOffsetX=0.111903, 
    viewOffsetY=0.772639)
session.viewports['Viewport: 1'].partDisplay.setValues(sectionAssignments=ON, 
    engineeringFeatures=ON, mesh=OFF)
session.viewports['Viewport: 1'].partDisplay.meshOptions.setValues(
    meshTechnique=OFF)
mdb.models['Model-1'].DiscreteField(name='E', description='Young Modulus', 
    location=ELEMENTS, fieldType=SCALAR, dataWidth=1, defaultValues=(
    200000000000.0, ), data=())
session.viewports['Viewport: 1'].partDisplay.setValues(sectionAssignments=OFF, 
    engineeringFeatures=OFF, mesh=ON)
session.viewports['Viewport: 1'].partDisplay.meshOptions.setValues(
    meshTechnique=ON)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
#: 
#: Part: Part-1
#:   Number of elements :  4000,   Analysis errors:  0 (0%),  Analysis warnings:  0 (0%)
p = mdb.models['Model-1'].parts['Part-1']
e = p.elements
elements = e.getSequenceFromMask(mask=('[#ffffffff:125 ]', ), )
p.Set(elements=elements, name='AllElements')
#: The set 'AllElements' has been created (4000 elements).
session.viewports['Viewport: 1'].partDisplay.setValues(sectionAssignments=ON, 
    engineeringFeatures=ON, mesh=OFF)
session.viewports['Viewport: 1'].partDisplay.meshOptions.setValues(
    meshTechnique=OFF)
session.viewports['Viewport: 1'].partDisplay.setValues(sectionAssignments=OFF, 
    engineeringFeatures=OFF, mesh=ON)
session.viewports['Viewport: 1'].partDisplay.meshOptions.setValues(
    meshTechnique=ON)
elemType1 = mesh.ElemType(elemCode=CPS4R, elemLibrary=STANDARD)
elemType2 = mesh.ElemType(elemCode=CPS3, elemLibrary=STANDARD, 
    secondOrderAccuracy=OFF, distortionControl=DEFAULT)
p = mdb.models['Model-1'].parts['Part-1']
f = p.faces
faces = f.getSequenceFromMask(mask=('[#1 ]', ), )
pickedRegions =(faces, )
p.setElementType(regions=pickedRegions, elemTypes=(elemType1, elemType2))
session.viewports['Viewport: 1'].partDisplay.setValues(sectionAssignments=ON, 
    engineeringFeatures=ON, mesh=OFF)
session.viewports['Viewport: 1'].partDisplay.meshOptions.setValues(
    meshTechnique=OFF)
