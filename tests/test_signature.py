""" test_signature.py - parameters and their multiplicity in a state signature """

import pytest
from pathlib import Path
from xsm_parser.exceptions import ModelParseError
from xsm_parser.state_model_parser import StateModelParser
from xsm_parser.state_model_visitor import Parameter_a

model = """domain Vehicle Guidance
class Traveling Ego Vehicle
interaction events
    Get into lane
--
state Initiate lane change{signature}
activity
--
"""


def parse_state(tmp_path, signature):
    """Parse a model with one state and return that state's specification"""
    path = tmp_path / "signature.xsm"
    path.write_text(model.format(signature=signature))
    return StateModelParser.parse_file(file_input=path, debug=False).states[0].state


def test_unmarked_parameter_has_no_multiplicity(tmp_path):
    """Existing signatures parse as before"""
    state = parse_state(tmp_path, "( new dest: Level Name )")
    assert list(state.signature) == [Parameter_a(name="new dest", type="Level Name", mult=None)]


@pytest.mark.parametrize("signature", [
    "( target lane : Driving Lane.1 )",
    "(target lane: Driving Lane.1)",
])
def test_single_instance_parameter(tmp_path, signature):
    """The mark is reported as the multiplicity and is not part of the type name"""
    state = parse_state(tmp_path, signature)
    assert list(state.signature) == [Parameter_a(name="target lane", type="Driving Lane", mult="1")]


def test_multiplicity_is_per_parameter(tmp_path):
    state = parse_state(tmp_path, "( lanes: Driving Lane, target lane: Driving Lane.1, dir: Direction )")
    assert [(p.name, p.mult) for p in state.signature] == [("lanes", None), ("target lane", "1"), ("dir", None)]


def test_single_instance_parameter_in_deletion_state(tmp_path):
    state = parse_state(tmp_path, "( target lane: Driving Lane.1 ) !*")
    assert state.deletion
    assert [p.mult for p in state.signature] == ["1"]


@pytest.mark.parametrize("ptype", ["Driving Lane.2", "Driving Lane.", "Driving Lane .1", "Driving Lane.11"])
def test_invalid_multiplicity(tmp_path, ptype):
    """Only .1 directly after the type name is accepted"""
    with pytest.raises(ModelParseError):
        parse_state(tmp_path, f"( target lane: {ptype} )")
