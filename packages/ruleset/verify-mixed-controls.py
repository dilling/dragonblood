#!/usr/bin/env python3
"""Run one fault per disposable archive, never modifying the candidate."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
ENGINE = "packages/engine/"
RULESET = "packages/ruleset/"
DISCOVERY = ENGINE + "discovery.blood"
GATEHOUSE = RULESET + "gatehouse.yaml"
LIVE_CHECK = "    if !live_grants(game, actor).contains(request.grant) { fail .NotGranted }\n"
REVISION_CHECK = "    if request.revision != game.revision { fail .StaleRevision }\n"
DESCRIBE_ROUTE = "            inputs.push(Input { name: name.clone(), kind: .Route, choices: .DestinationSquares })"
PROBE_CATALOG = "discovers and issues original Attack and ordinary Unarmed"


def replace(tree, file, old, new):
    path = tree / file
    text = path.read_text()
    if text.count(old) != 1:
        raise RuntimeError(f"expected exactly one mutation site in {file}: {old!r}")
    path.write_text(text.replace(old, new, 1))


def omit(grant):
    loop = "    for handle in live_grants(game, entity) {\n"
    return DISCOVERY, loop, loop + f'        if handle.command == "{grant}" {{ continue }}\n'


def prevent_composition(equipped):
    point = "        if !equipped && command.body is .Resolve(steps) {\n"
    return ENGINE + "load_discovery.blood", point, (
        f"        if {'equipped' if equipped else '!equipped'} && command.input is .Entity {{ positive: .None, .. }} {{\n"
        '            fail .Invalid("control rejects ordinary composed grant")\n'
        "        }\n" + point
    )


def copy_strike(tree):
    path = tree / GATEHOUSE
    text = path.read_text()
    start = text.index("  strike:\n")
    end = text.index("  move:\n", start)
    a = text.index("  sword_attack:\n")
    b = text.index("  unarmed:\n", a)
    assert text[a:b].count("call: strike") == 2
    copy = text[start:end].replace("  strike:\n", "  weapon_strike:\n", 1)
    path.write_text((text[:a] + text[a:b].replace("call: strike", "call: weapon_strike") + text[b:])
                    .replace("\nfeatures:\n", "\n" + copy + "\nfeatures:\n", 1))


# Each entry is one archive mutation and the named assertion-bearing probe.
CONTROLS = {
    "omit-attack": (omit("attack"), PROBE_CATALOG),
    "omit-move": (omit("move"), PROBE_CATALOG),
    "omit-trait": (omit("unarmed"), PROBE_CATALOG),
    "hide-route": ((DISCOVERY, "        .Route(name) => {\n" + DESCRIBE_ROUTE + "\n        },",
                    "        .Route(_) => (),"), PROBE_CATALOG),
    "finite-route": ((DISCOVERY, DESCRIBE_ROUTE, DESCRIBE_ROUTE.replace(".DestinationSquares", ".Finite([])")),
                     PROBE_CATALOG),
    "reject-equipped-resolve": (prevent_composition(True), PROBE_CATALOG),
    "reject-trait-resolve": (prevent_composition(False), PROBE_CATALOG),
    "label-mode": ((ENGINE + "load.blood", 'if doc.get(node, "resolve") is .Some(program) {',
                    'if doc.get(node, "resolve") is .Some(program) && !label.starts_with("Shared ") {'),
                   "display labels do not select resolution"),
    "copy-strike": (copy_strike, "weapon and reaction invoke the same Strike"),
    "hardcode-argument": ((RULESET + "discovery_consumer_tests.blood", "name: input.name.clone()", 'name: "tank"'),
                          "renaming both command and input"),
    "allow-direct-strike": ((ENGINE + "game.blood",
                             "    if !game.state.entities[index].grants.contains(command) { fail .NotGranted }\n", ""),
                            "forbids direct ungranted Strike"),
    "allow-stale": ((DISCOVERY, REVISION_CHECK, ""), "original sword restored"),
    "ignore-current-source": ((DISCOVERY, LIVE_CHECK,
                                "    if request.grant.actor != actor.id { fail .NotGranted }\n"),
                               "unequipped and replaced source"),
    "ignore-handle-actor": ((DISCOVERY, LIVE_CHECK,
                             "    let matched = std.slice.any(live_grants(game, actor).view_of()) { handle =>\n"
                             "        handle.command == request.grant.command && handle.source == request.grant.source\n"
                             "    }\n"
                             "    if !matched { fail .NotGranted }\n"), "cross-actor grant"),
    "allow-foreign-item": ((DISCOVERY, "    let .Finite(candidates) = input.choices else { fail .InvalidArguments }\n",
                            "    if arg.value is .Item(_) { return .Some(arg.value.clone()) }\n"
                            "    let .Finite(candidates) = input.choices else { fail .InvalidArguments }\n"),
                           "foreign item and disabled"),
    "allow-extra-argument": ((DISCOVERY, "    if arguments.len() != grant.inputs.len() { fail .InvalidArguments }",
                              "    if arguments.len() < grant.inputs.len() { fail .InvalidArguments }"),
                             "cross-actor grant"),
    "ignore-disabled": ((DISCOVERY, "    if grant.blocked is .Some(reason) { fail .Blocked(reason) }\n", ""),
                        "foreign item and disabled"),
    "early-draw": ((DISCOVERY, REVISION_CHECK,
                    "    if request.revision != game.revision {\n"
                    "        let _ = draw(1)\n"
                    "        fail .StaleRevision\n"
                    "    }\n"),
                   "original sword restored"),
    "erase-redo": ((DISCOVERY, REVISION_CHECK, "    game.history.truncate(game.boundary)\n" + REVISION_CHECK),
                   "original sword restored"),
    "skip-equip-fact": ((ENGINE + "history.blood", "                        state.entities[i].hand = after.clone()\n", ""),
                        "equipment round trip"),
    "wrong-owned-copy": ((DISCOVERY,
                          "        staged.batch.facts.push(.UsedItem { actor: actor.id.clone(), instance: instance.clone() })",
                          "        let .Some(first) = std.slice.find(actor.inventory.view_of()) { candidate =>\n"
                          "            candidate.definition == item.definition\n"
                          "        } else { fail .NotGranted }\n"
                          "        staged.batch.facts.push(.UsedItem { actor: actor.id.clone(), instance: first.id.clone() })"),
                         "unequipped and replaced source"),
}

REGRESSIONS = [
    "engine_tests.blood", "feature_tests.blood", "movement_tests.blood", "history_tests.blood",
    "projection_tests.blood", "discovery_tests.blood", "discovery_rejection_tests.blood",
]
NATIVE = ["blood", "test", "--engine", "native"]


def run(cwd, command, logs=None):
    process = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, env={**os.environ, "BLOOD_NO_VERDICT_CACHE": "1"})
    if logs:
        logs.write_text("$ " + " ".join(command) + "\n" + process.stdout)
    return process


def check_result(process, passed, failed):
    expected = f"picked={passed + failed} executed={passed + failed} passed={passed} failed={failed} skipped=0 refused=0"
    if (process.returncode == 0) != (failed == 0) or expected not in process.stdout:
        raise RuntimeError(f"expected {expected} at exit {'0' if not failed else 'nonzero'}:\n{process.stdout}")
    for line in process.stdout.splitlines():
        if expected in line or "assert" in line or re.match(r"^ +(?:error|fail|panic)", line):
            print(f"  {line}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("controls", nargs="*", metavar="CONTROL", help="default: all")
    parser.add_argument("--logs", type=Path, help="save Blood output under this directory")
    args = parser.parse_args()
    names = args.controls or list(CONTROLS)
    if set(names) - CONTROLS.keys():
        parser.error(f"unknown control; available: {', '.join(CONTROLS)}")
    if args.logs:
        args.logs.mkdir(parents=True, exist_ok=True)
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not version.startswith("blood 0.0.30 "):
        parser.error(f"expected Blood 0.0.30, found {version}")
    sha = subprocess.check_output(["git", "rev-parse", "--verify", args.revision + "^{commit}"],
                                  cwd=ROOT, text=True).strip()
    archive = subprocess.check_output(["git", "archive", sha], cwd=ROOT)
    print(f"{sha}: {version}", flush=True)
    scratch = Path(tempfile.gettempdir()) / "opencode"
    with tempfile.TemporaryDirectory(prefix="dragonblood-38-controls-",
                                     dir=scratch if scratch.is_dir() else None) as temp:
        for name in names:
            tree = Path(temp) / name
            tree.mkdir()
            subprocess.run(["tar", "-xf", "-"], input=archive, cwd=tree, check=True)
            mutation, probe = CONTROLS[name]
            print(f"{name}: blood check, then {probe!r}", flush=True)
            if callable(mutation):
                mutation(tree)
            else:
                replace(tree, *mutation)

            def log(part):
                return args.logs / f"{name}-{part}.log" if args.logs else None

            checked = run(tree, ["blood", "check"], log("check"))
            if checked.returncode != 0 or "ok: check" not in checked.stdout:
                raise RuntimeError(f"control did not check:\n{checked.stdout}")
            print("  ok: check")
            if name == "copy-strike":
                print("  unchanged mixed outcomes and fact replay:")
                check_result(run(tree / RULESET, NATIVE + [".", "-k", "baseline outcomes"], log("baseline")), 1, 0)
                print("  unchanged M1 and #30 regressions:")
                check_result(run(tree / RULESET, NATIVE + REGRESSIONS, log("regressions")), 24, 0)
                print("  single edit no longer reaches weapon attacks:")
                check_result(run(tree / RULESET, NATIVE + [".", "-k", "one Strike edit"], log("edit")), 0, 1)
                print("  shared invocation identity also fails:")
            check_result(run(tree / RULESET, NATIVE + [".", "-k", probe], log("probe")), 0, 1)
    print(f"{len(names)} controls checked and discriminated")


if __name__ == "__main__":
    main()
