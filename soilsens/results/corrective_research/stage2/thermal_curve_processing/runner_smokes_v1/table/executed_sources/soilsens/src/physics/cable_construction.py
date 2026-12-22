"""Explicit cable-inventory alternatives; historical construction stays default.

Nominal-metal capacity neglects void heat and strand-lay extra length. The
tape alternative is a homogeneous annulus with thickness t/(1-overlap), not
a resolved helical screen. Neither changes electrical resistance or losses.
"""
import copy
import math

VERSION='source_inventory_alternatives_v1'
STORAGE_BASES=('envelope','nominal_metal')
LAYER_MODELS=('legacy_polymer','catalogue_copper_tape')
TAPE_THICKNESS_M=5.*.001*.0254
TAPE_OVERLAP=.25
SOURCE='Frozen Southwire SPEC46319 rev1.000.009, construction items1-6 and Table1; local frozen source, not mutable online dimensions'

def val(x):return float(x['value']) if isinstance(x,dict) else float(x)
def sourced(value,unit,source):return dict(value=float(value),unit=unit,basis='derived',source=source)
def positive(value,label):
    value=val(value)
    if not math.isfinite(value) or value<=0.:raise ValueError('Positive finite '+label+' required')
    return value

def configure(cfg,*,conductor_capacity_basis='envelope',cable_layer_model='legacy_polymer'):
    """Apply once to a pristine configuration;the default is identity,not reset."""
    if conductor_capacity_basis not in STORAGE_BASES:raise ValueError('Unknown conductor_capacity_basis')
    if cable_layer_model not in LAYER_MODELS:raise ValueError('Unknown cable_layer_model')
    if conductor_capacity_basis=='envelope' and cable_layer_model=='legacy_polymer':return cfg
    result=copy.deepcopy(cfg)
    for name in sorted({c['cable_type'] for c in result['cables']}):
        ct=result['cable_types'][name]
        if ct.get('construction')!='single_core_MV' or ct.get('n_conductors')!=1:raise ValueError('Cable inventory alternative requires an explicit single-core construction')
        conductor=ct['conductor'];original_ref=conductor['material_ref'];material=result['materials'][original_ref]
        if '_nominal_capacity_' in original_ref or any(x['name']=='screen_copper_tape' for x in ct['layers']):
            raise ValueError('Construction alternative already applied;start from a pristine configuration')
        radius=positive(ct['layers'][0]['r_inner_m'],'conductor radius');envelope=math.pi*radius**2
        nominal=positive(conductor['area_m2'],'nominal conductor area')
        if nominal>envelope:raise ValueError('Nominal metal area exceeds conductor envelope; reconcile geometry, never clip the fill fraction')
        if conductor_capacity_basis=='nominal_metal':
            heat=material['heat_capacity']
            if heat['type']!='constant_volumetric':raise ValueError('Nominal-metal capacity needs an explicitly configured constant metal volumetric capacity')
            Cv=positive(heat['Cv_J_per_m3K'],'metal heat capacity')
            key=f'{original_ref}_nominal_capacity_{name}'
            if key in result['materials']:raise ValueError('Capacity material already exists; do not apply construction twice')
            changed=copy.deepcopy(material)
            changed['heat_capacity']['Cv_J_per_m3K']=sourced(Cv*nominal/envelope,'J/m3K',
                f'C034 nominal metal volume: configured metal Cv={Cv} times A_nominal/A_envelope={nominal/envelope}; void heat and strand-lay extra length neglected; conductivity unchanged')
            result['materials'][key]=changed;conductor['material_ref']=key
        if cable_layer_model=='catalogue_copper_tape':
            source=str(conductor['R_dc_ref_ohm_per_m'].get('source',''))
            layers=ct['layers']
            if 'Southwire SPEC 46319' not in source or [x['name'] for x in layers]!=['insulation','shield_layer','jacket']:
                raise ValueError('Copper-tape profile is restricted to the frozen Southwire46319 three-region template')
            if original_ref!='copper':raise ValueError('Catalogue tape requires the configured intrinsic copper material')
            jacket=layers[-1];inner=positive(jacket['r_inner_m'],'jacket inner radius')
            outer=inner+TAPE_THICKNESS_M/(1.-TAPE_OVERLAP)
            if outer>=positive(jacket['r_outer_m'],'jacket outer radius'):raise ValueError('Tape leaves no jacket; reconcile construction dimensions')
            tape=dict(name='screen_copper_tape',r_inner_m=copy.deepcopy(jacket['r_inner_m']),
                r_outer_m=sourced(outer,'m',SOURCE+'; equivalent continuous annulus dr=5mil/(1-0.25)'),material_ref=original_ref)
            jacket['r_inner_m']=copy.deepcopy(tape['r_outer_m']);layers.insert(-1,tape)
    return result

def inventory(cfg):
    """Configured per-metre inventories, not independently measured capacity."""
    result={}
    for name in sorted({c['cable_type'] for c in cfg['cables']}):
        ct=cfg['cable_types'][name]
        if ct.get('construction')!='single_core_MV' or ct.get('n_conductors')!=1:raise ValueError('Single-core thermal inventory required;never silently reduce a multicore cable')
        conductor=ct['conductor'];radius=val(ct['layers'][0]['r_inner_m']);area=math.pi*radius**2
        cm=cfg['materials'][conductor['material_ref']]
        if cm['heat_capacity']['type']!='constant_volumetric':raise ValueError('Inventory needs configured constant cable capacity')
        C=val(cm['heat_capacity']['Cv_J_per_m3K'])*area;layers=[]
        for layer in ct['layers']:
            inner=val(layer['r_inner_m']);outer=val(layer['r_outer_m']);material=cfg['materials'][layer['material_ref']]
            if material['heat_capacity']['type']!='constant_volumetric' or material['conductivity']['type']!='constant':
                raise ValueError('Inventory needs configured constant cable-layer properties')
            A=math.pi*(outer**2-inner**2);Cv=val(material['heat_capacity']['Cv_J_per_m3K']);k=val(material['conductivity']['k_W_per_mK'])
            layers.append(dict(name=layer['name'],material=layer['material_ref'],area_m2=A,
                C_J_per_mK=Cv*A,R_K_m_per_W=math.log(outer/inner)/(2*math.pi*k)))
        result[name]=dict(nominal_conductor_area_m2=val(conductor['area_m2']),conductor_envelope_area_m2=area,
            nominal_to_envelope_ratio=val(conductor['area_m2'])/area,conductor_capacity_J_per_mK=C,
            total_cable_capacity_J_per_mK=C+sum(x['C_J_per_mK'] for x in layers),
            nonconductor_layer_resistance_K_m_per_W=sum(x['R_K_m_per_W'] for x in layers),layers=layers,
            scope='Configured inventory; nominal area is not a measurement of strand-lay length/void fill. Semiconducting regions retain representative polymer properties.')
    return result
