"""Profile evolution must not break executable legacy research entry points."""
import ast
import inspect
from pathlib import Path
import pytest
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options


@pytest.mark.parametrize('runner',[
    'capacity_campaign.py','table_resolution_campaign.py',
    'cable_inventory_campaign.py','integrated_reference_replay.py'])
def test_all_profile_options_route_to_supported_builder_or_model_arguments(runner):
    # These scripts perform expensive work at import/run time. Inspect their
    # declared case-key partition without executing the research campaign.
    path=Path(__file__).resolve().parents[1]/'scripts'/runner
    tree=ast.parse(path.read_text(encoding='utf8'))
    partitions=[node.value for node in ast.walk(tree) if isinstance(node,ast.Assign)
        and any(isinstance(target,ast.Name) and target.id=='keys' for target in node.targets)]
    assert len(partitions)==1
    keys=ast.literal_eval(partitions[0])
    for profile in final_profile_options().values():
        case={name:value for name,value in profile.items() if name in keys}
        physics={name:value for name,value in profile.items() if name not in keys}
        physics['native_proxy']=profile['native_proxy']
        inspect.signature(S.build_case).bind(object(),**case)
        inspect.signature(S.make_model).bind(object(),object(),object(),**physics)
