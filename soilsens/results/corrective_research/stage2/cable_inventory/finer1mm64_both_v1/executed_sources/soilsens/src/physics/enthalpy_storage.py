"""Temperature-dependent porous sensible enthalpy, referenced to liquid water at 0 C.

Uses the existing measured cs(20 C)/cs(70 C) piecewise-linear law and its
analytic integral in radial_thermal_solver. Water's cw and all phase enthalpy
conventions remain unchanged. Conductors/layers retain their configured C.
"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu
import radial_thermal_solver as R
import cross_section_thermal_solver as X

VERSION = 'porous_integrated_cs20_70_v1'


def density(model, theta, temperature):
    """Sensible energy per bulk volume [J/m3] on the Cartesian grid."""
    temperature=np.asarray(temperature,float)
    value=model.th.Cv*temperature
    for name in model.ground_materials:
        sel=model.ground_materials[name]
        value[sel]=R.material_enthalpy(model.cfg['materials'][name],theta[sel],temperature[sel])
    return value


def capacity(model, theta, temperature):
    """Exact dH_sensible/dT at fixed liquid storage [J/(m3 K)]."""
    value=model.th.Cv.copy()
    for name,sel in model.ground_materials.items():
        value[sel]=R.heat_capacity(model.cfg['materials'][name],theta[sel],np.asarray(temperature)[sel])
    return value


def energy_and_capacity(model, temperature, theta=None):
    """Physical sensible state and tangent per metre; ghosts stay nonphysical."""
    if theta is None:theta=model.hy.theta
    th=model.th;g=model.g;temperature=np.asarray(temperature,float)
    energy=th.C*temperature
    tangent=th.C.copy()
    T=temperature[:g.N].reshape(g.Ny,g.Nx)
    h=density(model,theta,T);c=capacity(model,theta,T)
    active=model.ground.ravel();volume=(g.DX*g.DY).ravel()
    energy[:g.N][active]=h.ravel()[active]*volume[active]
    tangent[:g.N][active]=c.ravel()[active]*volume[active]
    if not np.isfinite(energy).all() or not np.isfinite(tangent).all() or np.any(tangent[th.free]<=0.):
        raise RuntimeError('Nonfinite energy or nonpositive physical heat capacity')
    return energy,tangent


def thermal_step(model,I,t_old,t_new,dt_s,old_energy,extra,picard=40):
    """Backward Euler in H, Newton storage and Picard electrical losses.

    [H(Tnew,theta_new)-H(Told,theta_old)]/dt = S(I,Tnew)-K*Tnew+b.
    K is fixed within this sequential thermal step. Each tangent solve uses
    its exact capacity, never an old-capacity cached factorization.
    """
    if not np.isfinite(dt_s) or dt_s<=0.:raise ValueError('Positive finite timestep required')
    th=model.th;free=th.free;trial=th.T.copy()
    prescribed=X._fixed_values(th,t_new) if len(th.fixed_idx) else np.zeros(0)
    if len(th.fixed_idx):trial[th.fixed_idx]=prescribed
    boundary=X._bnd_rhs(th,t_new)
    fixed_rhs=-(th.K_FD@prescribed) if th.K_FD is not None else 0.
    currents=[I*float(c.get('load_scale',1.)) for c in model.cfg['cables']]
    for iteration in range(picard):
        Tc=[float((trial[ch['idx'][ch['is_cond']]]*ch['area'][ch['is_cond']]).sum()/ch['area'][ch['is_cond']].sum()) for ch in th.chains]
        source,_=X._sources(th,currents,Tc,.5*(t_old+t_new));source=source+extra
        energy,tangent=energy_and_capacity(model,trial)
        matrix=(sp.diags(tangent[free]/dt_s)+th.K_FF).tocsc()
        rhs=(old_energy[free]-energy[free]+tangent[free]*trial[free])/dt_s+source[free]+boundary[free]+fixed_rhs
        update=splu(matrix).solve(rhs)
        residual=float(np.max(np.abs(update-trial[free])))
        trial[free]=update
        if residual<1e-8:break
    else:raise RuntimeError(f'Enthalpy thermal solve did not converge at {t_new}h; deltaT={residual}')
    Tc=[float((trial[ch['idx'][ch['is_cond']]]*ch['area'][ch['is_cond']]).sum()/ch['area'][ch['is_cond']].sum()) for ch in th.chains]
    source,_=X._sources(th,currents,Tc,.5*(t_old+t_new));source=source+extra
    final,_=energy_and_capacity(model,trial)
    residual=final-old_energy-dt_s*(source+boundary-th.K@trial)
    scale=np.maximum.reduce([np.abs(old_energy),np.abs(dt_s*source),np.ones(th.Ntot)])
    if np.any(np.abs(residual[free])>np.maximum(1e-5,1e-9*scale[free])):
        raise RuntimeError('Enthalpy thermal solve: local energy residual exceeds original tolerance')
    th.thermal_diagnostics=dict(local_energy_residual_max_J_per_m=float(np.max(abs(residual[free]))),
        energy_residual_J_per_m=float(residual[free].sum()),enthalpy_iterations=iteration+1)
    th.T=trial
    return trial
