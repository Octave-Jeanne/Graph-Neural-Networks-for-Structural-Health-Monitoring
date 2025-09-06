from part import *
from material import *
from section import *
from assembly import *
from step import *
from interaction import *
from load import *
from mesh import *
from optimization import *
from job import *
from sketch import *
from visualization import *
from connectorBehavior import *
mdb.models['Model-1'].ConstrainedSketch(name='__profile__', sheetSize=200.0)
mdb.models['Model-1'].sketches['__profile__'].rectangle(point1=(-31.25, -16.25)
    , point2=(33.75, 20.0))
mdb.models['Model-1'].sketches['__profile__'].ObliqueDimension(textPoint=(
    -17.8545074462891, 25.5893173217773), value=65.0, vertex1=
    mdb.models['Model-1'].sketches['__profile__'].vertices[1], vertex2=
    mdb.models['Model-1'].sketches['__profile__'].vertices[2])
mdb.models['Model-1'].sketches['__profile__'].ObliqueDimension(textPoint=(
    -43.6371917724609, 6.25230026245117), value=36.25, vertex1=
    mdb.models['Model-1'].sketches['__profile__'].vertices[0], vertex2=
    mdb.models['Model-1'].sketches['__profile__'].vertices[1])
mdb.models['Model-1'].sketches['__profile__'].dimensions[0].setValues(value=10)
mdb.models['Model-1'].sketches['__profile__'].dimensions[1].setValues(value=2)
mdb.models['Model-1'].sketches['__profile__'].dragEntity(entity=
    mdb.models['Model-1'].sketches['__profile__'].geometry[3], points=((
    27.5773334503174, 20.0), (27.5, 20.0), (22.5, 13.75), (20.0, 8.75), (17.5, 
    6.25), (13.75, 6.25), (7.5, 5.0), (2.5, 3.75), (0.0, 3.75), (-1.25, 2.5), (
    -1.25, 1.25), (-1.25, 0.0), (-1.25, -1.25), (-1.25, -1.25), (-1.25, -2.5), 
    (-1.25, -2.5), (-1.25, -1.25), (-1.25, 0.0), (0.0, 2.5), (0.0, 2.5), (0.0, 
    1.25), (0.0, 1.25)))
mdb.models['Model-1'].sketches['__profile__'].dragEntity(entity=
    mdb.models['Model-1'].sketches['__profile__'].geometry[2], points=((23.75, 
    0.356224060058594), (23.75, 0.0), (15.0, 0.0), (12.5, -1.25), (8.75, 0.0), 
    (5.0, 0.0), (3.75, 0.0), (3.75, 0.0), (2.5, 0.0), (1.25, 0.0), (0.0, 0.0)))
mdb.models['Model-1'].sketches['__profile__'].dragEntity(entity=
    mdb.models['Model-1'].sketches['__profile__'].geometry[5], points=((
    1.70760869979858, -0.75), (1.70760869979858, -0.79512882232666), (
    1.67803335189819, -1.25), (1.25, -0.706400394439697), (1.25, 
    -0.440216541290283), (1.25, 0.0), (1.25, 0.0)))
mdb.models['Model-1'].sketches['__profile__'].FixedConstraint(entity=
    mdb.models['Model-1'].sketches['__profile__'].geometry[2])
mdb.models['Model-1'].sketches['__profile__'].delete(objectList=(
    mdb.models['Model-1'].sketches['__profile__'].constraints[23], ))
mdb.models['Model-1'].sketches['__profile__'].FixedConstraint(entity=
    mdb.models['Model-1'].sketches['__profile__'].vertices[0])
mdb.models['Model-1'].Part(dimensionality=TWO_D_PLANAR, name='Part-1', type=
    DEFORMABLE_BODY)
mdb.models['Model-1'].parts['Part-1'].BaseShell(sketch=
    mdb.models['Model-1'].sketches['__profile__'])
del mdb.models['Model-1'].sketches['__profile__']
