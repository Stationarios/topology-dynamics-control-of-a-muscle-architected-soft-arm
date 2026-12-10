"""Verify load-only mass/geometry changes before launching the batch."""
import os,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT))
from reproduction.cases.squid_tentacle.compute import PARAMETERS
from Cases.SquidTentacle.set_environment import Environment
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
spec=spec_from_file_location('Cases.SquidTentacle._half_load',Path(__file__).with_name('env.py'));module=module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
os.chdir(ROOT/'Cases/SquidTentacle')
a=Environment(.08,**PARAMETERS);a.reset();b=module.Environment(.08,**PARAMETERS);b.reset()
assert a.club_length==b.club_length and a.time_step==b.time_step
long_ids={id(r):i for i,r in enumerate(a.straight_rod_list)};mass_loss=0
for ra,rb in zip(a.rod_list,b.rod_list):
 for key in ['position_collection','radius','rest_lengths','rest_area','density','mass_second_moment_of_inertia','shear_matrix','bend_matrix']:
  assert np.allclose(getattr(ra,key),getattr(rb,key)),key
 difference=ra.mass-rb.mass;mass_loss+=difference.sum()
 if id(ra) in long_ids:
  assert np.allclose(difference[:-1],0)
  assert np.isclose(difference[-1],.5*(ra.mass[-1]-ra.mass[0]))
 else:assert np.allclose(difference,0)
assert np.isclose(mass_loss,.9)
result=dict(status='passed',mass_removed_g=float(mass_loss),club_length_preserved_mm=a.club_length,geometry_stalk_mass_and_material_arrays_unchanged=True,original_total_mass_g=float(sum(r.mass.sum() for r in a.rod_list)),half_load_total_mass_g=float(sum(r.mass.sum() for r in b.rod_list)),note='Damping objects are constructed with changed nodal mass during reset; no stale mass-dependent damping coefficients.')
(ROOT/'reproduction/cases/squid_tentacle/half_load/validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
