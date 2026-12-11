# Course database setup (`carcara_curso`)

The exercises (see [`exercises-analysis.md`](exercises-analysis.md)) read Fortaleza base data from
PostGIS. There are two ways to get a working database, and both end with the **same schemas and
tables**, so every exercise runs unchanged. Only the `ConnectionString` inputs differ.

| Path | For whom | What you need |
|---|---|---|
| **A. Remote (LInA server)** | lab members, course students | VPN or UFC network + a login on `carcara_curso` |
| **B. Local** | anyone, offline, outside UFC | PostgreSQL + PostGIS on your machine + the `arquivos_base/` files |
| C. Hosted (Supabase etc.) | later | to be written. `setup_course_db.py` accepts any conninfo, so the same load works |

## What the database contains

Built by [`tools/setup_course_db.py`](../tools/setup_course_db.py) from the course `arquivos_base/`
folder (Drive: `LInA_PESQUISA/CARCARA/CARCARA_/EXAMPLES/arquivos_base/`).

| Schema.table | Geometry | Rows | Notes |
|---|---|---|---|
| `fortaleza.bairros` | MultiPolygon, 31984 | 118 | `bairro` (lowercase, no accents, e.g. `jacarecanga`), `regional` |
| `fortaleza.edificacoes` | MultiPolygon, 31984 | 1 000 000 (~390 MB loaded) | `altura`, `area`, `pav_arredo`, `pav_trunca`, `galpao` |
| `fortaleza.pontos_onibus` | Point, 31984 | 4 783 | ETUFOR 2015 stops (source `.cpg` says UTF-8, text is Latin-1). Attractor layer for ex04 |
| `fortaleza.pracas` | MultiPolygon, 31984 | 484 | `nome`, `nome_pop`, `bairro`, `area`. Public squares, URBIFOR 2019 ("Praças e Áreas Verdes", Fortaleza em Mapas) |
| `fortaleza.covid_julho` | (no geometry) | 118 | monthly cases/deaths/recoveries; `bairro` joins `bairros.bairro` except 4 spelling mismatches (`edson queiroz`/`edson queiros`, `boa vista / castelao`/`boa Vista / castelao`, `quintino cunha`/`quitino cunha`, `parque sao jose`/`parque sao joao`). Left as-is: a data-cleaning teaching point |
| `sandbox` | — | — | empty, writable: exercises that create tables (ex05, ex06) write here |

- Every geometry table has a `gid` serial primary key and a GiST index on `geom`. Carcara orders
  reads by the PK so geometries and values stay parallel.
- SRID **31984** (SIRGAS 2000 / UTM 24S). Use `CRC_FindCorrectionParameters` for Cx/Cy.

Roles follow the LInA server convention (`_<função>_<escopo>`, NOLOGIN groups):

- `_gestor_carcara` owns the schemas and tables.
- `_leitor_carcara` has SELECT on `fortaleza` and USAGE + CREATE on `sandbox`.
- `PUBLIC` has no CONNECT. Only members of these roles (and superusers) can connect.

## A. Remote: LInA server

1. Connect to the UFC network or the LInA OpenVPN.
2. Ask a LInA admin for a login. The admin runs, on `10.151.87.202`:
   ```sql
   CREATE ROLE nome_sobrenome LOGIN PASSWORD '…' IN ROLE _leitor_carcara;
   ```
   Use the lab's login convention (`nome_sobrenome`, VPN login with `.` → `_`). Never put
   passwords in this repo or in a saved `.gh`.
3. In Grasshopper, `CRC_ConnectionString`: host `10.151.87.202`, port `5432`, database
   `carcara_curso`, your user and password.
4. Test: `CRC_QuerySchemaNames` should list `fortaleza` and `sandbox`.

`10.151.87.205` is a streaming read-only replica of `.202`. It is fine for reads but rejects writes
(the `sandbox` exercises).

## B. Local: your own PostgreSQL + PostGIS

1. Install PostgreSQL 14+ with PostGIS 3+:
   - **macOS**: [Postgres.app](https://postgresapp.com) (PostGIS, `psql` and `shp2pgsql` included).
     Add its `bin` to PATH: `/Applications/Postgres.app/Contents/Versions/latest/bin`.
   - **Windows**: the EDB PostgreSQL installer, then Stack Builder → *Spatial Extensions → PostGIS
     bundle*. `psql.exe` and `shp2pgsql.exe` are in `C:\Program Files\PostgreSQL\<ver>\bin`. Add
     that folder to PATH.
2. Create the database:
   ```bash
   createdb carcara_curso
   ```
3. Download `arquivos_base/` and run the loader (Python 3.9+, no extra packages):
   ```bash
   python tools/setup_course_db.py --data <path>/arquivos_base --target "dbname=carcara_curso"
   ```
   Add `--skip edificacoes` for a quick, light load (the buildings are 1M rows, ~600 MB).
4. In Grasshopper: host `localhost`, port `5432`, database `carcara_curso`, your local user and
   password.

## Re-running and maintenance

- The loader is idempotent: it drops and reloads the `fortaleza` tables and keeps `sandbox`.
- Passwords come from `~/.pgpass` / `PGPASSWORD`, never from the command line.
- To give a group of students separate scratch space, follow the MIP2 pattern
  (`lina-servers`: `POP-Permissoes-da-MIP2-no-ide_icapui`). It uses one schema per team with
  USAGE + CREATE.
