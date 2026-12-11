#!/usr/bin/env python3
"""Build the Carcara course database (exercise base data) on ANY PostGIS target.

Same script for every case the course supports:
  * the LInA remote server (admin builds it once; students get read-only logins),
  * a local PostgreSQL + PostGIS install (student builds it from the base files),
  * a hosted PostGIS (e.g. Supabase) — any libpq conninfo works.

It loads the shapefiles/CSV from the course `arquivos_base/` folder into schema
`fortaleza` (read-only base data) and creates an empty `sandbox` schema for the
exercises that write (ex05 CreateTable, ex06 CreateShapefile). The target database
must already exist (CREATE DATABASE needs rights the script should not assume).

Needs `shp2pgsql` and `psql` on PATH (both ship with every PostGIS install:
Postgres.app on macOS, the EDB installer + "PostGIS bundle" on Windows).

    # target as a libpq conninfo / URI; passwords come from ~/.pgpass or PGPASSWORD,
    # never from the command line.
    python tools/setup_course_db.py --data "<path>/arquivos_base" \
        --target "host=10.151.87.202 dbname=carcara_curso user=<admin>"
    python tools/setup_course_db.py --data ./arquivos_base --target "dbname=carcara_curso"

Re-running drops and reloads the `fortaleza` tables (idempotent); `sandbox` is kept.
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys

SRID = 31984  # SIRGAS 2000 / UTM 24S — every base layer
SCHEMA = "fortaleza"
SANDBOX = "sandbox"
OWNER_ROLE = "_gestor_carcara"  # NOLOGIN group: owns schemas + tables (LInA convention: _<função>_<escopo>)
READ_ROLE = "_leitor_carcara"   # NOLOGIN group: SELECT on fortaleza, USAGE+CREATE on sandbox

# (shapefile path relative to --data, table, shp2pgsql extra flags)
#   -S: single-part geometry (bus stops are MultiPoint holding one point each)
#   -W: source encoding — edificacoes has no .cpg; the bus-stop .cpg says UTF-8 but is Latin-1
LAYERS = [
    ("bairros/bairros.shp", "bairros", []),
    ("edificacoes/edificacoes.shp", "edificacoes", ["-W", "LATIN1"]),
    ("onibus/pontos_onibus_etufor_2015.shp", "pontos_onibus", ["-S", "-W", "LATIN1"]),  # .cpg lies: text is Latin-1
    ("pracas/pracas_2019.shp", "pracas", ["-W", "UTF-8"]),  # URBIFOR 2019, Praças e Áreas Verdes (Fortaleza em Mapas)
]
COVID_CSV = "covid_julho/covid_julho.csv"


def psql(target, sql=None, stdin=None):
    cmd = ["psql", "-v", "ON_ERROR_STOP=1", "-q", "-d", target]
    if sql is not None:
        cmd += ["-c", sql]
    subprocess.run(cmd, stdin=stdin, check=True)


def load_layer(target, data, rel, table, flags):
    shp = os.path.join(data, rel)
    print(f"  {SCHEMA}.{table:<14} <- {rel}")
    # Drop ourselves: shp2pgsql -d calls DropGeometryColumn, which errors on a first run.
    psql(target, f"DROP TABLE IF EXISTS {SCHEMA}.{table}")
    # -c create, -D COPY format (fast), -I GiST index; shp2pgsql adds `gid serial` PK.
    gen = subprocess.Popen(
        ["shp2pgsql", "-c", "-D", "-I", "-s", str(SRID), "-g", "geom", *flags,
         shp, f"{SCHEMA}.{table}"],
        stdout=subprocess.PIPE)
    psql(target, stdin=gen.stdout)
    if gen.wait() != 0:
        raise SystemExit(f"shp2pgsql failed on {rel}")


def load_covid(target, data):
    path = os.path.join(data, COVID_CSV)
    print(f"  {SCHEMA}.covid_julho    <- {COVID_CSV}")
    with open(path, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    cols = ", ".join(f'"{c}" integer' if c != "bairro" else '"bairro" text' for c in header)
    psql(target, f'DROP TABLE IF EXISTS {SCHEMA}.covid_julho; '
                 f'CREATE TABLE {SCHEMA}.covid_julho ({cols}, PRIMARY KEY ("id"));')
    with open(path, "rb") as f:
        psql(target, f"\\copy {SCHEMA}.covid_julho FROM STDIN WITH (FORMAT csv, HEADER true)", stdin=f)


SETUP_SQL = f"""
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS {SCHEMA};
CREATE SCHEMA IF NOT EXISTS {SANDBOX};
COMMENT ON SCHEMA {SCHEMA} IS 'Carcara course base data (Fortaleza, SRID {SRID}). Read-only for students.';
COMMENT ON SCHEMA {SANDBOX} IS 'Carcara course scratch space: exercises that create/insert tables write here.';
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{OWNER_ROLE}') THEN
    CREATE ROLE {OWNER_ROLE} NOLOGIN;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{READ_ROLE}') THEN
    CREATE ROLE {READ_ROLE} NOLOGIN;
  END IF;
END $$;
"""

GRANTS_SQL = f"""
REVOKE CONNECT, TEMPORARY ON DATABASE current_database_placeholder FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE current_database_placeholder TO {OWNER_ROLE}, {READ_ROLE};
ALTER SCHEMA {SCHEMA} OWNER TO {OWNER_ROLE};
ALTER SCHEMA {SANDBOX} OWNER TO {OWNER_ROLE};
DO $$ DECLARE t record; BEGIN
  FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = '{SCHEMA}' LOOP
    EXECUTE format('ALTER TABLE {SCHEMA}.%I OWNER TO {OWNER_ROLE}', t.tablename);
  END LOOP;
END $$;
GRANT USAGE ON SCHEMA {SCHEMA} TO {READ_ROLE};
GRANT SELECT ON ALL TABLES IN SCHEMA {SCHEMA} TO {READ_ROLE};
GRANT USAGE, CREATE ON SCHEMA {SANDBOX} TO {READ_ROLE};
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
ANALYZE;
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", required=True, help="the course arquivos_base/ folder")
    ap.add_argument("--target", required=True, help="libpq conninfo or URI of an EXISTING database")
    ap.add_argument("--skip", nargs="*", default=[], help="tables to skip (e.g. edificacoes)")
    args = ap.parse_args()

    for tool in ("shp2pgsql", "psql"):
        if not shutil.which(tool):
            raise SystemExit(f"'{tool}' not on PATH — install PostgreSQL + PostGIS (see the course setup guide)")

    print("Schemas, PostGIS, role …")
    psql(args.target, SETUP_SQL)
    print("Loading:")
    for rel, table, flags in LAYERS:
        if table not in args.skip:
            load_layer(args.target, args.data, rel, table, flags)
    if "covid_julho" not in args.skip:
        load_covid(args.target, args.data)
    print("Grants …")
    dbname = subprocess.run(["psql", "-At", "-d", args.target, "-c", "select current_database()"],
                            check=True, capture_output=True, text=True).stdout.strip()
    psql(args.target, GRANTS_SQL.replace("current_database_placeholder", f'"{dbname}"'))
    print(f"Done: {dbname} — schemas {SCHEMA} (read-only base) and {SANDBOX} (writable).")
    print(f"Give someone access:  CREATE ROLE <nome_sobrenome> LOGIN PASSWORD '…' IN ROLE {READ_ROLE};")


if __name__ == "__main__":
    sys.exit(main())
