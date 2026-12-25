---
name: oracle-apexlang-validation
description: Retrieve the Oracle APEXlang skills pinned by a migration project and validate local APEX application trees with SQLcl without connecting to a database. Use after Forms-to-APEX source generation and before deployment.
metadata:
  short-description: Install pinned Oracle APEXlang skills and validate apps
---

# Oracle APEXlang validation

Use this skill to make the APEXlang toolchain reproducible across Oracle Forms →
APEX migrations. It installs only the Oracle skills named by the project's
`docs/migration/toolchain.json`, validates local application trees, and records
the result. It never imports or deploys to Oracle, APEX, or ORDS.

## Preconditions

- Run from the migration project root.
- `docs/migration/toolchain.json` exists and contains `oracle_skills.repository`,
  `oracle_skills.commit`, `oracle_skills.version_directory`, and `oracle_skills.used`.
- SQLcl is installed locally and Java is available.
- Each application directory to validate is explicitly provided or listed by the
  user. Never guess application IDs or target workspaces.

## Retrieve pinned skills

1. Read the repository URL, exact commit, version directory, and requested skill
   names from `toolchain.json`.
2. Clone the repository to a temporary directory and checkout the exact commit.
   Do not use the moving default branch for a migration validation.
3. Confirm each requested skill exists beneath the declared version directory.
4. Install the requested skills into the Codex skill library. Do not install
   unrelated skills or overwrite an existing skill without confirmation.
5. Verify the installed directories contain `SKILL.md`; report the commit used.

For the standard Oracle layout, the paths are:

```text
apex/apexlang/<version>/apexlang-inventory
apex/apexlang/<version>/apexlang-compile
apex/apexlang/<version>/apexlang-example-applications
```

## Validate local applications

Use the installed `apexlang-compile` helper with an absolute SQLcl path:

```bash
SQLCL_BIN="$PWD/sqlcl/bin/sql" \
  bash "$HOME/.codex/skills/apexlang-compile/scripts/validate-apex-app.sh" \
  apex/<module>
```

Validate each requested application separately. A validation is successful only
when all three conditions hold:

- process exit status is zero;
- output contains `Validation successful`;
- output contains no `APEXLang Compile Errors:`.

Save the complete sanitized output in a new report under the application or
migration artifacts directory. Do not include credentials or connection strings.

## Reporting and boundaries

Report the Oracle skills commit, SQLcl version, applications checked, and result
per application. Distinguish clearly between `validated locally` and `imported`,
`deployed`, or `tested in APEX`.

Do not connect to a database, use `.env` credentials, modify source Forms/XML,
overwrite existing APEX files, or deploy. Those actions require their own explicit
workflow and authorization after source review.
