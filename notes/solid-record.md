# The six grooves at the throat

A closed mesh with the wrong width passed the edge test. Checking the two side walls against a test width changed by 0.01 mm caught it. That is why the generator reads back the throat, each end and both cuts from the exported triangles.

## What the section shows

The source is the supplied geometry.json, SHA-256 `11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b`. Its origin note calls the profile between named radii, intermediate depths and count transitions guessed. The three stations around zero share a count of 96. The adjacent counts change to 192 and the file gives no shape for the splits. The solid stops at the two outer stations in the table.

| z in mm | Inner radius in mm | Depth in mm | Rib at floor in mm |
| ---: | ---: | ---: | ---: |
| −38 | 52 | 2 | 2.149207 |
| 0 | 40 | 1.95 | 1.363809 |
| 38 | 54 | 2 | 2.280107 |

The source gives z, radius, depth, 0.7 mm wall and 1.3 mm width. I assumed open grooves, radial sides, straight interpolation of lengths, width as an arc at the floor and a display cut one sixteenth of the way around the ring. That gives six complete grooves over 22.5° with a half rib at either end. The default cut is centered on +x. The floor radius is inner radius plus wall. The rib is 2π times floor radius divided by count, less width. At zero the floor is at 40.7 mm, the crest at 42.65 mm and the straight chord across that arc is 1.299944738 mm. These assumptions are guessed. A different width convention would change the rib.

## Checks on the saved file

Agent test with Python 3.12.14. The program in solid.md needs only the standard library. Running `python solid.py geometry.json sector.3mf` produced SHA-256 `b3547af3666ef15033840967535af8036e9c59750aedba8914494ef58253098c`. Appending `--check` read that file back. Its 1522 vertices, 4560 edges and 3040 triangles form one closed shell with Euler number 2. Each radial cut measured 203.3 mm². The two axial ends measured 40.670137 and 42.801521 mm². The [3MF Core Specification](https://raw.githubusercontent.com/3MFConsortium/spec_core/master/3MF%20Core%20Specification.md) supplies the package parts, units, relationships and triangle format.

I independently reopened three exports using trimesh 4.12.2 with processing off. Each had one body, consistent winding, positive volume and no open edges. I also used SciPy quadrature on the full wall annulus plus the six rib sectors. The result was 2625.354287827 mm³. The program instead subtracts six groove sectors from the full section and integrates by Simpson's rule, yielding 2625.354287810 mm³.

| Resolution | Triangles | Volume from trimesh in mm³ | Relative difference from program integral |
| ---: | ---: | ---: | ---: |
| 1 | 3040 | 2625.324194224 | 0.000011463 |
| 2 | 9416 | 2625.345867163 | 0.000003207 |
| 4 | 34960 | 2625.352182517 | 0.000000802 |

`python solid.py geometry.json --test` also ran three synthetic profiles at two resolutions. Open and roofed variants passed. Ten negative checks passed, covering a closed body with wrong width, a missing face, a reversed face, incompatible rib, fractional count, wrong throat, zero depth, isolated throat, zero rib and repeated station. The fixture values, mesh spacing, floating point tolerances, integration step count and 0.1% volume and end area checks are guessed numerical choices. The mesh retains exact station endpoints to floating point precision. Curves between them are faceted. No physical test or human review is on file.
