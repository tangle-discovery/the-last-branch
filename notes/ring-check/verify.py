"""Synthetic annulus verification for OpenFOAM 1912. Use a fresh directory."""
from pathlib import Path
from math import pi, cos, sin
import subprocess, time, sys, re, json

def run(name,n=1,wave=0.,scale=1,steps=300):
    case=Path(name)
    case.mkdir()
    def write(path,body,cls='dictionary'):
        f=case/path
        f.parent.mkdir(exist_ok=True)
        f.write_text('FoamFile\n{ version 2.0; format ascii; class '+cls+'; object '+f.name+'; }\n'+body+'\n')
    def xyz(i,r,z):
        a=i*pi/8
        return f'({r*cos(a):.15g} {r*sin(a):.15g} {z})'
    def face(*ids):
        return '('+' '.join(map(str,ids))+')'
    assert n in (1,16)
    vertices=[xyz(i,r,z) for i in range(n+(n==1)) for z in (0,0.4) for r in (0.05,0.07)]
    blocks,edges,walls,ins,outs=[],[],[],[],[]
    for i in range(n):
        a=4*i
        b=4*((i+1)%16)
        ids=face(a,a+1,b+1,b,a+2,a+3,b+3,b+2)
        blocks.append(f'hex {ids} ({8*scale} {4*scale} {24*scale}) simpleGrading (1 1 1)')
        for j in range(4):
            edges.append(f'arc {a+j} {b+j} '+xyz(i+.5,[.05,.07][j%2],.4*(j//2)))
        walls += [face(a,b,b+2,a+2),face(a+1,a+3,b+3,b+1)]
        ins.append(face(a,b,b+1,a+1))
        outs.append(face(a+2,a+3,b+3,b+2))
    def patch(key,kind,faces):
        return key+' { type '+kind+'; faces ('+' '.join(faces)+'); }'
    patches=[patch('walls','wall',walls),patch('inlet','patch',ins)]
    patches += [patch('out'+str(i),'patch',[f]) for i,f in enumerate(outs)]
    cyclic=''
    if n==1:
        for key,other,f in [('left','right',face(0,1,3,2)),('right','left',face(4,6,7,5))]:
            patches.append(patch(key,'cyclic; neighbourPatch '+other+'; transform rotational; rotationAxis (0 0 1); rotationCentre (0 0 0)',[f]))
            cyclic+=key+' { type cyclic; }\n'
    write('system/blockMeshDict','scale 1;\n'+''.join(k+'\n(\n'+'\n'.join(v)+'\n);\n' for k,v in [('vertices',vertices),('blocks',blocks),('edges',edges),('boundary',patches)]))
    write('system/controlDict',f"""application simpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {steps}; deltaT 1;
writeControl timeStep; writeInterval {steps//2}; writePrecision 12;
writeFormat ascii; writeCompression off; runTimeModifiable false;""")
    write('system/fvSchemes',"""ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes
{
 default none;
 div(phi,U) bounded Gauss upwind;
 div(phi,k) bounded Gauss upwind;
 div(phi,omega) bounded Gauss upwind;
 div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
wallDist { method meshWave; }""")
    write('system/fvSolution',"""solvers
{
 p { solver GAMG; tolerance 1e-10; relTol 0.01; smoother GaussSeidel; }
 "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-11; relTol 0.05; }
}
SIMPLE { nNonOrthogonalCorrectors 0; }
relaxationFactors { fields { p 0.3; } equations { U 0.7; k 0.7; omega 0.7; } }""")
    write('constant/transportProperties','transportModel Newtonian; nu [0 2 -1 0 0 0 0] 1e-6;')
    write('constant/turbulenceProperties','simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }')
    def field(key,dims,val,wall,inlet,out):
        body='dimensions ['+dims+' 0 0 0 0];\ninternalField uniform '+val+';\nboundaryField\n{\n'+cyclic
        body+='walls { type '+wall+'; }\ninlet { type '+inlet+'; }\n'
        for i in range(n):
            condition=out if key!='p' else 'fixedValue; value uniform '+str(wave*cos(i*pi/8))
            body+=f'out{i} {{ type {condition}; }}\n'
        write('0/'+key,body+'}', 'volVectorField' if key=='U' else 'volScalarField')
    field('p','0 2 -2','0','zeroGradient','totalPressure; p0 uniform 0.6; value uniform 0.1',None)
    vel='pressureInletOutletVelocity; value uniform (0 0 1)'
    field('U','0 1 -1','(0 0 1)','noSlip',vel,vel)
    for key,dims,val,wall in [('k','0 2 -2','0.00375','kqRWallFunction'),('omega','0 0 -1','40','omegaWallFunction'),('nut','0 2 -1','0','nutkWallFunction')]:
        fix='value uniform '+val
        field(key,dims,val,wall+'; '+fix,('calculated' if key=='nut' else 'fixedValue')+'; '+fix, 'calculated; '+fix if key=='nut' else 'zeroGradient')
    for tool in ['blockMesh','checkMesh','simpleFoam']:
        cmd=[tool,"-case",str(case)]
        tic=time.monotonic()
        log=case/('log.'+tool)
        with log.open('w') as f:
            p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        print(name,tool,p.returncode,round(time.monotonic()-tic,3),flush=True)
        s=log.read_text()
        if p.returncode or (tool=='checkMesh' and 'Mesh OK.' not in s):
            raise RuntimeError(s[-1800:])
if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 1)
