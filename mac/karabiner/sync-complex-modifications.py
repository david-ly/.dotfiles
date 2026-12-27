#!/usr/bin/env python3

import copy
import json
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path


def load_source_rules(source_dir):
  rules_by_description = {}
  for path in sorted(source_dir.glob("*.json")):
    with path.open(encoding="utf-8") as source_file:
      document = json.load(source_file)
    if not isinstance(document, dict):
      raise ValueError(f"{path} must contain a JSON object")
    rules = document.get("rules")
    if not isinstance(rules, list):
      raise ValueError(f"{path} must contain a rules array")
    for rule in rules:
      description = rule.get("description") if isinstance(rule, dict) else None
      if not description:
        raise ValueError(f"{path} contains a rule without a description")
      if not isinstance(rule.get("manipulators"), list):
        raise ValueError(f"{path} rule '{description}' must contain manipulators")
      if description in rules_by_description:
        raise ValueError(f"Duplicate source rule description: {description}")
      rules_by_description[description] = rule
  return rules_by_description


def sync_rules(source_dir, config_path):
  with config_path.open(encoding="utf-8") as config_file:
    config = json.load(config_file)
  if not isinstance(config, dict):
    raise ValueError(f"{config_path} must contain a JSON object")

  source_rules = load_source_rules(source_dir)
  profiles = config.get("profiles")
  if not isinstance(profiles, list):
    raise ValueError(f"{config_path} must contain a profiles array")

  found = 0
  updated = 0
  for profile in profiles:
    if not isinstance(profile, dict):
      continue
    complex_modifications = profile.get("complex_modifications", {})
    if not isinstance(complex_modifications, dict):
      continue
    active_rules = complex_modifications.get("rules", [])
    if not isinstance(active_rules, list):
      continue
    for index, active_rule in enumerate(active_rules):
      if not isinstance(active_rule, dict):
        continue
      source_rule = source_rules.get(active_rule.get("description"))
      if source_rule is None:
        continue

      found += 1
      replacement = copy.deepcopy(source_rule)
      if "enabled" in active_rule:
        replacement["enabled"] = active_rule["enabled"]
      if replacement != active_rule:
        active_rules[index] = replacement
        updated += 1

  if not found:
    print("No installed rules matched the repo definitions; active profiles unchanged.")
    return
  if not updated:
    print(f"✓ {found} active rule(s) already match the repo definitions.")
    return

  backup_descriptor, backup_name = tempfile.mkstemp(
    prefix=f"{config_path.name}.bootstrap-", suffix=".bak", dir=config_path.parent
  )
  os.close(backup_descriptor)
  backup_path = Path(backup_name)
  shutil.copy2(config_path, backup_path)

  file_descriptor, temporary_name = tempfile.mkstemp(
    prefix=f".{config_path.name}.", dir=config_path.parent
  )
  try:
    with os.fdopen(file_descriptor, "w", encoding="utf-8") as temporary_file:
      json.dump(config, temporary_file, ensure_ascii=False, indent=2)
      temporary_file.write("\n")
      temporary_file.flush()
      os.fsync(temporary_file.fileno())
    os.chmod(temporary_name, stat.S_IMODE(config_path.stat().st_mode))
    os.replace(temporary_name, config_path.resolve())
  finally:
    if os.path.exists(temporary_name):
      os.unlink(temporary_name)

  print(f"✓ Synced {updated} active rule(s); backup: {backup_path}")


if __name__ == "__main__":
  try:
    sync_rules(Path(sys.argv[1]), Path(sys.argv[2]))
  except (IndexError, OSError, ValueError, json.JSONDecodeError) as error:
    print(f"Failed to sync Karabiner rules: {error}", file=sys.stderr)
    sys.exit(1)
