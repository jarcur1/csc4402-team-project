# CSC4402: Community Seed Bank & Regeneration Cooperative

A local SQLite database and command-line application for a nonprofit that collects seed lots, tracks stock and germination, distributes seeds to members, and assigns growers to replenish varieties. All records are synthetic. No hosting, database server, SQLite shell, or third-party Python packages are required.

## Run the project

Install **Python 3.11 or later** with **SQLite 3.37 or later**. Unzip the code package and open a terminal in the folder containing this README. On Windows, substitute `py -3` if `python` is not on your PATH.

1. **Check versions and run the automated tests.**

   ```sh
   python -c "import sys, sqlite3; print(sys.version.split()[0], sqlite3.sqlite_version)"
   python -m unittest discover -s tests -v
   ```

2. **Run the five SQL queries on the included populated database.** The runner opens it read-only. Compare the results to [expected results](queries/expected_results.md).

   ```sh
   python queries/run_queries.py
   ```

3. **Regenerate the default dataset and compare the outputs.** The generator needs a new filename and refuses to overwrite existing files. Defaults are seed `4402` and reference date `2026-11-29`.

   ```sh
   python scripts/generate_data.py --database database/seedbank-demo.db
   python queries/run_queries.py --database database/seedbank-demo.db
   ```

4. **Try the application against the generated test database, not the included `database/seedbank.db`.** Choose `1` for inventory, `2` for germination, `3` for distributions, or `4` for grow-outs. Choose `0` to go back or exit. See the [interface guide](docs/application-interfaces.md) and the [CLI acceptance cases](INTEGRATION.md#3-exercise-all-four-cli-workflows).

   ```sh
   python -m app.cli --database database/seedbank-demo.db
   ```

   To repeat the CLI demo from clean data, generate to a new filename and pass that path instead.

## Project files

### Joseph: E-R diagram

[Editable diagram](design/er-diagram.drawio), [PDF figure](design/er-diagram.pdf), and [entity dictionary](design/er-model.md).

### Project lead: Relational schema and inventory integrity

[SQLite schema](database/schema.sql), [database contract](database/README.md), [shared operations](app/db.py), and [integrity tests](tests/test_db.py).

### Luke: Synthetic data generation

[Populated database](database/seedbank.db), [generator](scripts/generate_data.py), [data guide](docs/data-generation.md), and [data tests](tests/test_generate_data.py).

### Owen: Five test queries and expected results

[SQL statements](queries/test_queries.sql), [Python runner](queries/run_queries.py), and [expected results](queries/expected_results.md).

### Trey: Application interfaces

[CLI](app/cli.py) and [application interface guide](docs/application-interfaces.md).

The [integration checklist](INTEGRATION.md) covers final verification and packaging. Background sources: Seed Savers Exchange’s [community seed-bank guide](https://shop.seedsavers.org/site/pdf/Start-Seed-Bank.pdf) and [seed regeneration overview](https://seedsavers.org/the-seed-regeneration-process/).
