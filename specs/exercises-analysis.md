# Carcará teaching set (ex00–ex05) — analysis and rebuild plan

> Source: `LInA_PESQUISA/CARCARA/CARCARA_/EXAMPLES/` (shared Google Drive), six legacy-plugin exercises ex00–ex05. Analysis 2026-12-08, read-only (rhinocode dump + direct parse).

Sources: `ex_dump.md` (structural dump) plus a direct read-only parse of the six `.gh` archives in
`scratchpad/ex/` (to recover what the dump truncates or omits: full panel texts, group-colour →
member mapping, panel background colours, slider/value-list values, unwired sockets, embedded
script sources). Current plugin facts from `COMPONENTS.md` and `build/components/*/code.py`;
legacy facts from `legacy-0.4.0-beta.2/ghuser-metadata/*.md`.

Not verified: nothing was opened in Rhino. Data-tree behaviour of the *legacy* clusters is taken
from the user's own panel texts and the legacy docs, not from a run.

---

## 1. Pedagogical arc

The course is named in ex00's header: "curso Bancos de Dados + Modelador Algorítmico". The arc is
a **cumulative pipeline**: every file from ex02 on physically contains the previous file's canvas
and appends new sections to the right. Object counts show it: 114 → 155 → 183 → 291 → 411, then
ex05 (104) is a detached fragment.

| | Goal | New idea introduced |
|---|---|---|
| ex00 | Grasshopper data structures, no database | lists, trees, graft/flatten, cull patterns |
| ex01 | Connect, explore DB structure, draw a map with labels | CString, false origin, schema→table→column |
| ex02 | Select features on the GH side | filter by position, filter by attribute value |
| ex03 | Use a selection as a spatial filter on a second table, extrude | DB-side spatial filter, meshes, colour gradient |
| ex04 | Analyse: distance from each building to nearest attractor | third table, distance, thematic colouring |
| ex05 | Write results back as a new table (for QGIS) | CREATE TABLE, column types, IDs for JOIN |

Teaching method visible in the files:

- **ex01 and ex02 are fully wired demonstrations.**
- **ex03 is a fill-in exercise**: 12 named Relay "sockets" are deliberately left without a source
  (`polígonos a filtrar`, `lista de valores`, `polígono filtro espacial`, `schema_name`,
  `table_name`, `column_name`, `contornos edificações`, `alturas` ×2, `volumes`), with an
  ungrouped panel "Escolha um método de filtragem".
- **ex04 is ex03 solved** (same sockets, now wired) plus the distance section.
- **ex05 is a blank form**: empty schema/table/column panels, nothing wired into the values input.

### ex00 — estruturas de dados

- **Learning goal**: list/tree mechanics before touching the database. Five numbered blocks, each
  with an `OBJETIVOS` panel.
- **Steps** (blocks stacked top→bottom, each reads left→right):
  1. `01.` Import Rhino points (two `Point` params, 5 and 4 internalised points) → `Line`: list
     matching with equal and different lengths, ordering.
  2. `02.` Tree structure: `Crv` (2 curves) → `Explode` → `Divide`, with a `Param Viewer` and a
     panel after each stage.
  3. `03.` Graft/flatten, list–tree matching, item selection: `Series` → `Construct Point` →
     slider-driven `List Item` → `Circle` → `Boundary Surfaces`.
  4. `04.` Exclusion patterns: `Cull Pattern`, `Dispatch` on a point grid → `Circle`/`Polygon`.
  5. `05.` Exclusion by containment: `Point in Curves` → `Cull Pattern` → `Circle`.
  - Reusable helper `NOMENCLATURA ELEMENTOS` (3 copies): `List Length` → `Series` → `Integer` →
    `Text Tag 3D`, labelling each item with its index in the viewport.
- **Data**: none from the DB; geometry is internalised, so the file is self-contained.
- **Carcará components**: none. Nothing to port; only restyle and annotate.

### ex01 — construindo um mapa básico

- **Learning goal**: connect to PostGIS, understand schema → table → column, read geometry and one
  attribute column, label the map.
- **Steps**:
  1. Header: `informações gerais`, `PLUGINS NECESSÁRIOS` (Telepathy), `legenda cromática`.
  2. `utilitários` — toggle `01` Connection String (`database_name` panel) → `CString` remote
     sender; toggle `02` Find Correction Parameters (`public` / `bairros` / `bairro` / `Centro`)
     → `_cX`, `_cY` remote senders.
  3. `consulta estrutura banco de dados` — toggles `03`–`05`: Query Schema Names → slider
     `select schema` → `List Item` → `schemaName`; same for tables and columns.
  4. `consultando dados de uma tabela` — toggle `06` Geometry Entities (`geometria`), toggle `07`
     Query Values (`dados tabulares`).
  5. `plotando os dados consultados sobre a geometria` — `Area` centroid → `Text Tag 3D`.
- **Data**: `public.bairros` (correction reference); the table drawn is whichever the three
  sliders select (saved at schema 9 / table 21 / column 2 in database `curso`).
- **GH concepts**: boolean gating, `List Item` by slider index, hidden wires, centroid as label
  anchor.

### ex02 — filtros de seleção

- **Learning goal**: pick one or several polygons out of a queried layer, two ways.
- **Steps**: everything in ex01, then
  1. `filtro com um input de posição` — `ponto de teste` (set from Rhino) + `polígonos a filtrar`
     → `Point in Curves` → `List Item` → `polígono selecionado` → `Boundary Surfaces` + `Merge`
     → `Custom Preview`; outline through `CrvDpl.cs`.
  2. `filtro com input de valor` — panel `value of reference` (`Centro`) + `lista de valores` →
     `Member Index` → `List Item` → `polígono selecionado` → same preview chain.
- **Data**: `bairros` geometry + the name column.
- **GH concepts**: referencing Rhino geometry, index-based selection, set membership, exact-match
  pitfalls (case, accents, spaces), custom preview.

### ex03 — construindo volumetrias

- **Learning goal**: chain two tables — a selected neighbourhood becomes the spatial filter for
  the buildings table; extrude footprints by height; colour by height.
- **Steps**: everything in ex02, then
  1. Student picks a filter method and wires `polígono selecionado` into `polígono filtro espacial`.
  2. Second `consulta estrutura banco de dados` block → buildings table + height column.
  3. `consultando dados de uma tabela usando um filtro espacial` — Geometries with spatial filter
     + Values with spatial filter; `SRID` value list (31984 selected); `function` slider 0–1.
  4. `construindo volumetria [meshes]` — `BdgMsh.py` → `MJoin` → `volumes`.
  5. `aplicação de gradiente` — `BBox` → `DeBox` → `DeDomain` → `Expression` → `Pt` (legend
     position); 3 swatches → `Merge`; `ColorCalc.py` → `Custom Preview`; `Text Tag 3D` for the
     legend text; legend config panel `title: Building Heights (m)`.
- **Data**: `bairros` (filter; saved value `Parque Manibura`), buildings footprints + numeric
  height column. Database panel says `cim_local` here, not `curso`.
- **GH concepts**: branch-per-feature trees, footprint/height parallelism, mesh join, bounding
  box/domain arithmetic, gradient classification (linear vs percentile).

### ex04 — calculando distâncias para atratores

- **Learning goal**: derive an indicator (straight-line distance to the nearest attractor) and map
  it onto the volumes.
- **Steps**: ex03 solved, then
  1. Third DB-structure block (schema + table only — the note explains the geometry column is
     auto-detected) → Geometry Entities for the attractor layer, drawn with `CrvDpl.cs`.
  2. `cálculo da menor distância` — `Area` centroids of buildings and of attractor polygons →
     `Average` (one point per multipart feature) → `Distance` → `Sort` → `List Item` (first) →
     relay `valores`.
  3. `aplicação de gradiente` reused: `A+B` (+0) → `ColorCalc.py` → `Create Material` →
     `Custom Preview`; legend `title: Distance to the nearest public square (m)`.
- **Data**: `bairros` (saved values `Centro` + `Praia de Iracema`, i.e. a two-neighbourhood
  filter), buildings, and **public squares (praças)** — described as multipolygons from the
  Fortaleza city hall base. Praças is **not** among the base shapefiles listed for this job; the
  bus-stop layer `pontos_onibus_etufor_2015` is not used anywhere in the six files.
- **GH concepts**: many-to-many distance via flatten, averaging per branch, sort + first item.

### ex05 — criando uma nova tabela

- **Learning goal**: persist GH-computed values as a table for later JOINs in QGIS/pgAdmin.
- **Steps** (single section `gerando uma nova tabela de valores`): panels `nome do schema`,
  `nome da tabela`, `nome das colunas` (all empty); `Variable Types` value list (text / integer /
  numeric) → `Merge`; values → `Flatten Tree` → `Graft Tree` → `Merge`; two toggles (run,
  replace table); Create Table → feedback panel; an unwired `Primary Keys` param.
- **Data**: the distance values from ex04 (not wired — the student brings them).
- **GH concepts**: branch-per-row layout, one `Merge` input per column, primary keys for JOIN.

### Legacy → current component map

Legacy names below are the names stored in the files; the on-canvas nicknames are in parentheses.

| Legacy piece in the files | Used in | Current component | Changes that force edits |
|---|---|---|---|
| Connection String (`CString.py`, embedded Python script) | 01–04 | `CRC_ConnectionString` | Inputs now `database`, `port`, `CToggle` (legacy: `CToggle`, `DB`). Outputs `CString`, `ok`, `report` (legacy: `out`, `CString`). String is libpq, not ODBC. |
| Find Correction Parameters (`Fnd_cXY`) | 01–04 | `CRC_FindCorrectionParameters` | Same 6 inputs; `column`/`value` now optional (first row). Outputs `Cx`, `Cy`, `report` (legacy `cX`, `cY`, `Exceptions`). |
| Query Schema Names | 01–04 | `CRC_QuerySchemaNames` | `Exceptions` → `report`; new `queries` output. |
| Query Table Names | 01–04 | `CRC_QueryTableNames` | Legacy `Base Tables` input is gone. `report`, `queries`. |
| Query Column Names | 01–04 | `CRC_QueryColumnNames` | New `types` output. `report`, `queries`. |
| Query Values | 01–04 | `CRC_QueryValues` | Output `rows` is a **DataTree, one branch per row** (`build/components/CRC_QueryValues/code.py:65`); legacy doc lists a flat `Values` list. Adds `columns`, `queries`; `column` accepts a comma list. |
| Geometry Entities | 01–04 | `CRC_GeometryEntities` | `geometry` + `primaryKeys` trees, branch per row, multipart members share a branch (`build/components/CRC_GeometryEntities/code.py:75`). `Cx`/`Cy` stay text. |
| Geometries with spatial filter | 03–04 | `CRC_GeometriesWithSpatialFilter` | Same inputs. `spatialFilter` is a list dissolved into one mask (covers ex04's two neighbourhoods). `srid` default 4326, so 31984 must be wired. |
| Values with spatial filter | 03–04 | `CRC_ValuesWithSpatialFilter` | Adds `nullReplacement`; outputs `values` + `primaryKeys` trees parallel to the geometry tree. |
| Create Table | 05 | `CRC_CreateTable` | Adds `idValues` tree; `values` is a tree with one branch per row. Outputs `affected`, `report` (legacy `out`, `Fb`). |
| Building Meshes with Holes (`BdgMsh.py`, embedded) | 03–04 | `CRC_BuildingMeshes` | Inputs `fp`, `h`; outputs `groundFaces`, `lateralFaces`, `rooftopFaces` (legacy `GrdF`, `LatF`, `RftF`). |
| Color Calculator (`ColorCalc.py`, embedded) | 03–04 | `CRC_ColorCalculator` | Now SDK mode and described as rendering the legend in the viewport itself, so the `Text Tag 3D` legend chain is probably redundant — confirm in Rhino. Outputs renamed (`colors`, `textLocations`, `textContents`, `textSizes`). |
| Curve Display (`CrvDpl.cs`, embedded C#) | 02–04 | `CRC_CurveDisplay` | Python SDK component; inputs `curves`, `colours`, `widths`, `dashes` (lists, last value repeats). |
| `SRID` value list | 03–04 | none shipped | `CLAUDE.md:645` says a hand-built `CRC_SRID.ghuser` ships, but `release/userobjects/` holds 32 files and none is SRID. Rebuild it as a native Value List (10 entries recovered, 31984 selected). |
| Header C# Script (`filename` → panel) | 00–05 | none | Not a Carcará piece. Simplest replacement: the build script writes the file name into the title. |
| Telepathy Remote Sender/Receiver | 01–05 | none | Third-party plugin. See §3 and §5. |

Knock-on effects of the tree outputs (to verify in Rhino during the rebuild):

- ex02 `Member Index` on `lista de valores` needs a `Flatten` on `rows` first; then select the
  geometry with `Tree Branch` by that index rather than `List Item` on a flattened list, otherwise
  multipart neighbourhoods misalign.
- ex01 `Area` → `Text Tag 3D` should pair cleanly now (geometry and `rows` are both
  branch-per-row), but a multipart feature will get one label per part.
- ex05's `Flatten` + `Graft` + `Merge` idiom already produces one branch per row, which is what
  `CRC_CreateTable` wants, so that explanation survives.
- The legend text "Caso esteja exibindo 'Null', isso é bom" is wrong for the current plugin:
  `report` now shows a status string in all three states.

Coverage: the six exercises use 13 of the 32 current components. The other 19 are never taught —
see §4d.

---

## 2. Existing conventions

### Colour legend (ex01–ex05)

Each file from ex01 on carries a `legenda cromática` in the header. Colour is applied twice: as a
small **group** around the object, and as the **panel background** of the legend entry and of
panels in that role.

| Colour | Legend label | What it actually wraps |
|---|---|---|
| Teal `#2dc4b5` | "inputs manuais" | Panels the user types (`database_name`, `public`, `bairros`, `bairro`, `value of reference`), `select …` sliders, colour swatches, `ponto de teste`, `SRID` |
| Orange `#ff951c` | "inputs da base de dados" | Telepathy `CString`/`_cX`/`_cY` senders and receivers, `schemaName`/`tableName` text params, sockets fed from queries, output panels `schemaName`, `Correction X` |
| Coral `#e86f51` | "boolean toggles" | Triplet: number scribble + `Jump` + `Boolean Toggle` |
| Light grey `#d1d1d1` | "exception codes" | Panel background of every `errors` panel (5 in ex01 … 10 in ex04) |
| Blue `#5295cc` | "nós importantes" (ex03 on) | Query clusters with their `geometria` / `dados tabulares` label, `polígono selecionado`, `MJoin` + `volumes`, the distance `List Item` |
| Grey `#bababa` α156 | not in legend | Section container (6–76 members) |
| Pale grey `#dedede` α125 | not in legend | Sub-section inside a section (`visualização`) |
| White `#ffffff` | not in legend | Header block; all sections in ex00 |
| Yellow `#fff959` transparent panel | not in legend | Explanation panels ("Este conjunto …") |
| White panel | not in legend | Raw query results (`all schemas`, `all tables in selected schema`) |

The scheme is by **role of the object** (who supplies the value), not by pipeline stage. It is
applied consistently across ex01–ex04.

### Layout

- Header at top-left: `informações gerais` (file name from a C# script, description, required
  plugins), then the legend as a row of label + description pairs.
- Sections flow left→right; each is a grey group with a lowercase scribble title and one yellow
  explanation panel directly under the title.
- Inside a section: toggle triplet and receivers at the left, component in the middle, result
  and `errors` panels at the right.
- Cross-section links are hidden: Telepathy sender/receiver pairs plus hidden-wire text params
  (8 receivers in ex01, 22 in ex04). Short hops use named Relays.
- Sub-labels `geometria` / `dados tabulares` split a query section into its two parallel reads.

### Annotation

- **Scribbles** are titles: section names ("consulta estrutura banco de dados"), sub-labels, and
  the run-order numbers `01`–`07` beside each toggle.
- **Panels** carry the prose. They are long (up to ~1 700 characters) and explain what the block
  does, why Carcará is designed that way, how to reuse the block, and step-by-step UI
  instructions. Example of the voice: "Este grupo, portanto, pode ser copiado e colado".
- Good practice already present: reuse advice, performance warnings ("pode fazer você perder
  algum tempo esperando"), exact-match warnings, and a design rationale for separate geometry and
  attribute components.
- ex00 uses a different pattern: numbered blocks `01.`–`05.` with a terse `OBJETIVOS` panel.

### Language and naming

- Prose is Portuguese. Object nicknames are mixed: English for DB plumbing (`all schemas`,
  `select table`, `value of reference`, `errors`) and Portuguese for domain objects
  (`ponto de teste`, `polígonos a filtrar`, `contornos edificações`, `alturas`).
- Sockets are named for what the student should plug in, which is the strongest convention in
  the set.
- Groups are all unnamed, so a script cannot address them by name today.

---

## 3. Gaps and inconsistencies

**Documentation**

- ex04 and ex05 headers still carry ex03's description ("construção de volumes a partir da
  extrusão"). Neither states its own goal.
- ex00 has no legend, no explanations beyond `OBJETIVOS`, 14 panels left at the default text, one
  empty panel, unlabelled sliders.
- No section says what the student should **see** when it works, and none sets a task.
- ex03's unwired sockets are not marked as "connect here"; they look like any other orange node.
- In ex03/ex04 the filter explanations still describe `BOUNDARY SURFACE` + `CUSTOM PREVIEW`, but
  that chain was replaced by `CrvDpl.cs` there.
- The three DB-structure blocks in ex04 repeat the same 721-character panel.
- No header states the plugin version, database, tables or SRID the file expects.
- The connection note says the password is "encriptado para segurança". It is base64
  (`release/crc_modules/db/connection.py:6`), which is obfuscation only.
- Typos: `conection string`, `LIST ITEN`, `atralados`, `assentos`, `sentito`, `algorítimico`.

**Colour**

- ex00 uses its own palette (white sections, `#5ca4d1` α188 helpers).
- ex05 puts its toggles in yellow `#e0d100` instead of coral, and its three empty input panels in
  red `#b24040` instead of teal.
- Legacy colours with no legend entry survive as groups whose members no longer exist:
  `#59b4ff` (11 groups in ex01), `#b24040`, `#3d3d3d`.
- "nós importantes" is missing from the ex01/ex02 legend; "exception codes" is in the legend but
  is a panel colour, not a group.
- Section, sub-section, note and result colours are used everywhere but never explained.

**Structure and clutter**

- Stale group membership: many group IDs point at deleted objects (31 in ex01's section groups,
  164 in ex04's). Harmless, but a rebuild should not copy it.
- ex04 and ex05 each contain **41 orphan scribbles** far below the canvas (y ≈ 9 400–13 400): a
  ghost copy of all labels, numbered `01`–`19`. It names sections that exist in no file:
  "construindo volumetria [surfaces]", "aplicação de cor única", "criando um gradiente",
  "medindo distâncias para pontos atratores". That looks like the outline of a fuller version.
- Run-order numbers exist in ex01/ex02 only; ex03/ex04 lost them (the coral groups there hold
  17 and 21 dead references).
- `Jump` objects are named `Jump`, `01`, `sss` or blank; their targets are not evident.
- Ungrouped working objects: Geometry Entities and `Area` in ex01, Create Table in ex05, one
  `List Item` and one `CrvDpl.cs` in ex02, the "Escolha um método" panel and its `Jump`.
- ex00: an orphan `Construct Point` and a stray panel (`25` / `55`).
- ex05 is not self-contained: a `CString` receiver with no sender in the file, no connection
  block, `Primary Keys` not wired, and no check that the table was created.
- ex05 gives no warning that `replace table` drops the existing table.
- Carcará pieces are embedded as script components (`CString.py`, `BdgMsh.py`, `ColorCalc.py`,
  `CrvDpl.cs`) rather than installed user objects, and the copies have drifted: `ColorCalc.py`
  differs between ex03 and ex04, `CString.py` between ex01–03 and ex04.
- Schema/table/column are chosen by **slider index** (ranges 0–20 / 0–30 / 0–40). The saved
  positions only mean something in the original database.
- The database panel says `curso` in ex01/ex02 and `cim_local` in ex03/ex04.
- ex04's `A+B` with a `0` panel is a leftover offset.
- Legend titles are in English inside Portuguese files.

**Dependencies**

- Telepathy is required by ex01–ex05 and is the only third-party plugin.

**Credentials**

- No host, user or password is stored in any panel or embedded script; all toggles are saved
  `False`. The files hold only a database name, a schema name, table/column names and
  neighbourhood names.
- A `conection string` panel is wired to the Connection String output in ex01–ex04, so the
  string (with the encoded password) is shown on the canvas while the file is live.

---

## 4. Improvement proposal

### (a) One colour legend for all exercises

Keep the user's palette: it is already semantic, already taught, and consistent in four of six
files. Formalise it, add one colour, retire the strays.

| Role | Colour | Applies to | Change |
|---|---|---|---|
| Header | white `#ffffff` | title, info, legend | as is |
| Section | grey `#bababa` α156 | one per numbered step group | name every group |
| Sub-section | pale grey `#dedede` α125 | `geometria`, `dados tabulares`, `visualização` | as is |
| You type this | teal `#2dc4b5` | panels, sliders, swatches, value lists, Rhino-referenced params | as is |
| Comes from the DB / another section | orange `#ff951c` | CString, Cx/Cy, names picked from queries, wired sockets | as is |
| Run switch | coral `#e86f51` | number + toggle | drop the `Jump` |
| Key result | blue `#5295cc` | Carcará component + the output worth inspecting | add to ex01/ex02 legend |
| Status | grey panel `#d1d1d1` | every `report` panel | rename entry to "mensagens de status" |
| Explanation | yellow panel `#fff959` | notes | add to legend |
| **Student task** (new) | red `#b24040` | unwired sockets, empty panels to fill | formalises ex05's red panels |

Retire `#59b4ff`, `#e0d100`, `#3d3d3d`, `#5ca4d1`. Apply the same table to ex00 (its helper
groups become sub-sections).

Pipeline stage (input → query → processing → visualisation) is better carried by section order
and titles than by more colours; adding a second colour axis would break what students already
learned.

### (b) Annotation template per step

One section = one grey group, built from the same parts every time:

1. **Title scribble**: `NN · verb + object`, lowercase, e.g. `06 · consultar a geometria`. `NN`
   is the run order, continuous through the file.
2. **Note panel** (yellow), four fixed headings, about 600 characters total:
   - `O QUE FAZ` — one or two sentences.
   - `POR QUE` — the concept this step teaches.
   - `COMO USAR` — what to type (teal), what arrives by itself (orange), what to switch on (coral).
   - `RESULTADO ESPERADO` — what appears in the viewport or in which panel.
3. **Optional `SAIBA MAIS` panel** for the long material the user already wrote (design
   rationale, reuse advice). Nothing is lost; it just stops burying the instructions.
4. **Optional `DESAFIO` panel** (red) where the student must wire or change something.
5. **`report` panel** (grey) on every Carcará component, and a `queries` panel labelled
   `SQL executado` on DB reads — the current plugin exposes the SQL, which suits a database course.

Header template: file title, one-paragraph goal, prerequisites (previous exercise, plugin
version, database, tables, SRID), legend.

### (c) Per-exercise changes

All DB exercises: swap legacy pieces for the installed `CRC_*` user objects per the §1 table;
rename `errors` → `report`; rewrite the status legend text; rebuild `SRID` as a native value
list; drop the `conection string` display panel or keep it with an honest note about base64.

- **ex00**: add header + legend; convert each `OBJETIVOS` into the note template; name or delete
  the 14 default panels; label sliders; remove the orphan point and stray panel. Still DB-free.
- **ex01**: add `port`; wire `ok`/`report`; group Geometry Entities and `Area`; restore numbers
  `01`–`07`; add the blue legend entry; add a `types` panel next to the column list. Keep the
  schema→table→column picker here — this is the exercise that teaches it.
- **ex02**: flatten `rows` before `Member Index`; select geometry by branch; decide on one preview
  chain (Curve Display, or Boundary Surfaces + Custom Preview) and make the text match.
- **ex03**: mark the sockets red and state the task in a `DESAFIO` panel; wire `srid` explicitly;
  replace the legend `Text Tag 3D` chain if the SDK legend covers it; fix the stale filter text.
- **ex04**: write its own header; remove `A+B`; decide the attractor layer (§5 Q1) — with bus
  stops the `Area` + `Average` step disappears because the features are already points; delete
  the 41 orphan scribbles.
- **ex05**: write its own header; add the connection block; wire `idValues` from the
  `primaryKeys` output of the read in ex04 (this makes the JOIN argument concrete); coral
  toggles; red only on the panels to fill; a destructive-action note beside `replaceTable`; a
  final check step that reads the new table back with `CRC_QueryValues`.

Two structural simplifications worth deciding once (§5 Q2, Q3):

- **Replace Telepathy with native wiring.** A named Relay or text param per section with its wire
  display set to hidden does the same job and removes the only third-party dependency.
- **Use the DB-structure picker once.** From ex02 on, replace the repeated picker blocks with
  three teal panels (schema, table, column). The user's own note already allows it: "pode
  fornecê-los através de um panel diretamente". ex04 has three copies of that block (~45
  objects each); this is the largest single cut in size.

For a scripted rebuild, the cheapest design is a small library of blocks — header + legend,
connection, correction, structure picker, table read, GH filters, spatial read, volumes,
gradient, distance, create table — with each exercise defined as an ordered list of blocks.
ex02–ex04 are already that by copy-paste, which is where the drift came from.

### (d) New exercises to complete the set

Ordered as a curriculum. Each uses only shipped components and the listed base data.

| # | Title (working) | Teaches | Components newly covered |
|---|---|---|---|
| ex06 | gravando geometria no banco | Write geometry back with attributes and the false origin added in SQL; open the result in QGIS. Natural payload: the ex04 buildings with their distance value. | `CRC_CreateShapefile` |
| ex07 | gráficos a partir de consultas | Histogram of building heights in a neighbourhood; scatter of height against distance to the nearest bus stop; export. | `CRC_Histogram`, `CRC_ScatterPlot`, `CRC_SaveSVG` |
| ex08 | séries e matrizes | COVID cases by neighbourhood: line plot over time, heatmap neighbourhood × period. Uses `covid_julho.csv` once it is a table. | `CRC_LinePlot`, `CRC_Heatmap` |
| ex09 | exportando um mapa em SVG | Thematic map for publication: neighbourhood outlines, bus stops as circles, name labels, one SVG file. | `CRC_PolylineToSVG`, `CRC_CircleToSVG`, `CRC_TextToSVG`, `CRC_NurbsToSVG`, `CRC_SaveSVG` |
| ex10 | SQL sob medida | Write the SQL yourself: compose a parametrised query, run it, convert WKT to geometry; e.g. count bus stops per neighbourhood or join the COVID table in SQL instead of in GH. Ends with a command (`CREATE VIEW` / `UPDATE`). | `CRC_SQLComposer`, `CRC_RunQuery`, `CRC_RunCommand`, `CRC_WKTtoGrasshopperGeometry`, `CRC_GrasshopperGeometryToWKT` |
| ex11 | limpeza e agregação no modelo | GH-side counterparts: remove duplicate footprints, label points inside concave polygons, sort buildings by neighbourhood and aggregate, offset footprints. | `CRC_IdentifyDuplicatePolylines`, `CRC_PointInsidePolygon`, `CRC_SortByContainer`, `CRC_OffsetPython` |

With ex06–ex11 all 32 components appear at least once. ex10 pairs well with ex03: the same
spatial question answered by a ready-made component and then by hand-written SQL.

The ghost outline in ex04/ex05 suggests two further sections the user once planned —
volumes as surfaces, and single-colour vs gradient display. Both fit inside ex03 as optional
sub-sections rather than as new files.

### (e) Database the exercises assume

Inferred from panels, sliders and value lists. Column names marked "?" are not in the files.

| Item | What the files imply |
|---|---|
| Database name | `curso` (ex01–02) and `cim_local` (ex03–04). Pick one. |
| Schema | `public` for `bairros`. |
| `bairros` | Polygons (multipolygon-safe). Name column `bairro`, with values spelled exactly `Centro`, `Praia de Iracema`, `Parque Manibura`. A `regional` column is hinted by the ghost labels. |
| Buildings (`edificacoes`) | Polygon footprints, a **numeric height column** (name ?), enough rows per neighbourhood to extrude. |
| Attractors | ex04 expects a squares layer (multipolygon). Not in the base data; `pontos_onibus_etufor_2015` (points) is the available substitute. |
| `covid_julho` | Not used yet. Needs a key that matches `bairros.bairro` exactly for joins. |
| SRID | 31984 (SIRGAS 2000 / UTM 24S) on every layer; the value list offers nine other zone-24S codes. |
| Primary key | Every table needs one: reads are ordered by it so geometry and values stay parallel. |
| Geometry registration | Tables must appear in `geometry_columns`; the geometry column is auto-detected. |

Setup points that follow:

- Load shapefiles with the right source encoding so accents survive; the exercises depend on
  exact string matches.
- Put the course tables in a schema that contains nothing else if the slider picker stays, so
  list positions are stable.
- Give students a read-only role on the base tables and a separate writable schema for
  ex05/ex06. `replaceTable` drops tables, so write access to the base schema is a real risk in a
  shared remote database.
- The connection dialog asks for host, user and password each time the component recomputes;
  the port is a canvas input (default 5432). Check the host's SSL requirement against the plain
  libpq string the plugin builds.
- NULL heights need a `nullReplacement` (e.g. `0`) or a cleaned column.

---

## 5. Open questions (ranked)

1. **Attractor layer and COVID data.** ex04 is written for public squares, which are not in the
   base data. Switch ex04 to the bus stops, or will a squares layer be added? And is
   `covid_julho.csv` meant for charts (ex07/ex08) or for a choropleth?
2. **Telepathy.** Keep it as a required plugin, or replace it with native hidden wires so the set
   needs only Carcará?
3. **File structure.** Keep the cumulative files (each contains all previous sections), or make
   ex02+ lean by replacing the repeated DB picker with name panels? Related: should every
   exercise ship as a starter (red sockets unwired) plus a solved file, as ex03/ex04 already do?
4. **Database.** One database name; schema layout; shared sandbox schema or one per student for
   writes; confirm SRID 31984 and the buildings height column name.
5. **Language and palette.** All-Portuguese nicknames and legend titles, or keep English for DB
   plumbing? Is the existing palette plus one red "student task" colour acceptable?
6. **Scope.** Which of ex06–ex11 are wanted, and in what priority? Should the two ghost-outline
   sections (surfaces, single colour) come back?
