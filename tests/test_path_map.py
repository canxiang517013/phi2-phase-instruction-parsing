"""Regression tests for the path substitution behind tools/path_map.py and the
relative-link resolution of tools/check_doc_links.py.

The rewrite has to catch a reference to a file *inside* a moved directory,
leave look-alike names alone, and refuse any edit it cannot put back.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


path_map = load("path_map")
check_doc_links = load("check_doc_links")

DOC = {
    "prefixes": [
        ["results/round_a", "moved/p/results/round_a"],
        ["workspace", "moved/p/research"],
        ["old_bundles", "archive/bundles/old_bundles"],
    ],
    "files": {
        "results/round_a/summary.json": "moved/p/results/round_a/summary.json",
        "workspace/brief/claims.json": "moved/p/research/brief/claims.json",
        "old_bundles/pkg.zip": "archive/bundles/old_bundles/pkg.zip",
        "datasets/v0.3.jsonl": "moved/p/datasets/v0.3.jsonl",
    },
}
RULES = path_map.rewrite_rules(DOC)


def test_reference_inside_a_moved_directory_is_rewritten():
    text = b"see results/round_a/summary.json and results/round_a/ alone"
    assert path_map.substitute(text, RULES) == b"see moved/p/results/round_a/summary.json and moved/p/results/round_a/ alone"
    assert path_map.substitute(b"`workspace/brief/claims.json`", RULES) == b"`moved/p/research/brief/claims.json`"
    assert path_map.substitute(b"--root workspace --quiet", RULES) == b"--root moved/p/research --quiet"


def test_a_longer_or_embedded_name_is_left_alone():
    for text in (b"results/round_a2/summary.json", b"results/round_ab/x", b"results/round_b/x",
                 b"my_workspace/x", b"/srv/rep/results/round_a/summary.json", b"x_results/round_a/summary.json"):
        assert path_map.substitute(text, RULES) == text


def test_windows_style_path_is_left_as_written():
    backslash = chr(92).encode()
    text = b"D:" + backslash + b"rep" + backslash + b"workspace" + backslash + b"brief"
    assert path_map.substitute(text, RULES) == text


def test_single_file_rule_needs_a_boundary_on_both_sides():
    assert path_map.substitute(b"datasets/v0.3.jsonl", RULES) == b"moved/p/datasets/v0.3.jsonl"
    assert path_map.substitute(b"datasets/v0.3.jsonl.bak", RULES) == b"datasets/v0.3.jsonl.bak"
    assert path_map.substitute(b"old_datasets/v0.3.jsonl", RULES) == b"old_datasets/v0.3.jsonl"


def test_an_archived_destination_is_not_written_into_records():
    assert path_map.substitute(b"unzip old_bundles/pkg.zip", RULES) == b"unzip old_bundles/pkg.zip"


def test_an_edit_is_accepted_when_the_old_form_does_not_change():
    # the file already cites one moved file by its new path (earlier pass, or
    # written by hand) and still cites another by its old path
    original = b"new: moved/p/datasets/v0.3.jsonl; old: results/round_a/summary.json"
    edited = path_map.substitute(original, RULES)
    assert edited.endswith(b"old: moved/p/results/round_a/summary.json")
    assert path_map.old_form(edited, RULES) == path_map.old_form(original, RULES)


def test_an_edit_that_changes_more_than_paths_is_refused():
    original = b"results/round_a/summary.json"
    tampered = path_map.substitute(original, RULES).replace(b"summary", b"tampered")
    assert path_map.old_form(tampered, RULES) != path_map.old_form(original, RULES)


def test_a_chain_of_moves_is_not_reversible():
    chain = [(b"a", b"b"), (b"b", b"c")]
    original = b"see b/x"
    assert path_map.old_form(path_map.substitute(original, chain), chain) != path_map.old_form(original, chain)


def test_relative_links_resolve_against_the_citing_file():
    resolve = check_doc_links.relative_to
    assert resolve("moved/p/docs/note.md", "../../README.md") == "moved/README.md"
    assert resolve("moved/p/docs/note.md", "../../../README.md") == "README.md"
    assert resolve("moved/p/docs/note.md", "../results/round_a/summary.json") == "moved/p/results/round_a/summary.json"
    assert resolve("moved/p/docs/note.md", "./figure.png") == "moved/p/docs/figure.png"
    assert resolve("moved/p/docs/note.md", "sibling.md") == "moved/p/docs/sibling.md"
    assert resolve("README.md", "./configs/x.json") == "configs/x.json"
    assert resolve("docs/note.md", "results/round_a/summary.json") == "docs/results/round_a/summary.json"
    assert resolve("docs/note.md", "../../elsewhere") is None


def test_a_backticked_path_is_read_from_the_repository_root_unless_it_is_relative():
    resolve = check_doc_links.resolve
    assert resolve("moved/p/docs/note.md", "results/round_a/summary.json") == "results/round_a/summary.json"
    assert resolve("moved/p/docs/note.md", "../results/round_a/summary.json") == "moved/p/results/round_a/summary.json"


def test_backticked_paths_and_link_targets_are_collected_separately():
    line = ("see [a](../results/round_a/summary.json), `results/round_a/`, [b](https://example.org/x), "
            "![figure](figures/x.png), [c](../x_<id>.md), [d](#section), [e](sibling.md)")
    assert check_doc_links.backticked(line) == ["results/round_a"]
    assert check_doc_links.link_targets(line) == ["../results/round_a/summary.json", "sibling.md"]
