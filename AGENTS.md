# AGENTS.md - Programs, Projects and Awards Repository for CTI

short name of the project: rp3

## 1. Project Description

This repository is a customized instance of **InvenioRDM** for the Ministry of Science, Technology and Environment (CITMA) of Cuba. Its purpose is to store, preserve and facilitate access to research results from the National System of Science, Technology and Innovation (SNCTI).

The data model focuses on the **Research Result** entity, enriching it with contextual metadata (projects, funding, people, organizations) through native InvenioRDM fields and specific `custom_fields`.

## 2. Technology Stack (Required for the Agent)

The agent must master the following technologies to contribute effectively:

*   **InvenioRDM**: Core platform. Official documentation is the primary source: [https://inveniordm.docs.cern.ch/](https://inveniordm.docs.cern.ch/)
*   **Python 3**: Backend language.
*   **Flask**: Web framework upon which InvenioRDM is built.
*   **PostgreSQL**: Relational database.
*   **OpenSearch**: Search and analytics engine.
*   **Redis**: Caching and message queues.
*   **RabbitMQ**: Message broker for asynchronous tasks.
*   **Podman & Podman Compose**: Container management tools for the development environment.
*   **Node.js & npm v22**: For asset management and user interface. Use `source ~/.nvm/nvm.sh && nvm use v22` before any asset-related commands.
*   **JSON**: Data interchange format for API and configuration.

## 3. Development Setup and Commands

Development is performed in a containerized environment managed with `podman-compose`.

### 3.1. Environment Initialization

1.  **Start the base services**: The services (PostgreSQL, OpenSearch, Redis, RabbitMQ) are defined in `podman-compose.dev.yml`.
    ```bash
    podman-compose -f podman-compose.dev.yml up -d
    ```

2.  **Clone and configure the instance**: Follow the InvenioRDM installation guide. Typical steps include:
    ```bash
    # Create and activate a virtual environment (e.g., with pipenv or venv)
    # Install project dependencies
    pip install -e .[all]
    ```

3.  **Initialize the database and static resources**:
    ```bash
    invenio-cli services setup
    ```
    This command creates tables in the database, indexes vocabularies and prepares static files.

### 3.2. Common Development Commands

*   **Run the development server**:
    ```bash
    invenio-cli run
    ```
*   **Apply database migrations** (after model changes):
    ```bash
    invenio db migrate
    invenio db upgrade
    ```
*   **Rebuild OpenSearch indexes**:
    ```bash
    invenio index destroy --force --yes-i-know
    invenio index init
    invenio rdm-records rebuild-index
    ```
*   **Initialize custom fields**:
    ```bash
    invenio rdm-records custom-fields init
    ```
*   **Stop the services**:
    ```bash
    podman-compose -f podman-compose.dev.yml down
    ```

## 4. Data Model Customizations (The Heart of the Project)

The data model is extended as follows, based on the requirements analysis:

### 4.1. Native Metadata

Most metadata maps directly to InvenioRDM standard fields:
*   **Title**: `metadata.title`
*   **Author/Contributor**: `metadata.creators` and `metadata.contributors`
*   **Funding**: `metadata.funding`
*   **Publication Date**: `metadata.publication_date`
*   **Resource Type**: `metadata.resource_type` (requires vocabulary customization).
*   **Subject**: `metadata.subjects` (use OECD FORD vocabulary).
*   **License**: `metadata.rights` (use SPDX vocabulary).
*   **Access and Embargoes**: `access.record`, `access.files` and `access.embargo`.

### 4.2. Custom Fields (Implemented)

Cuban-specific metadata is implemented as `cti:` custom fields in
`site/rp3/custom_fields.py` (registered in `invenio.cfg` via `RDM_NAMESPACES`,
`RDM_CUSTOM_FIELDS`, `RDM_CUSTOM_FIELDS_UI`). Current fields:

*   `cti:project` — nested: `type`, `category`, `acronym`, `priority`, `sector`, `status`, `start_date`, `end_date`, `oa_mandate`, `oa_policy_uri`, `url`.
*   `cti:funding` — nested: `modality`, `program_type`, `part_of`, `amount` (float), `currency` (CUP/MLC/USD/EUR), `description`.
*   `cti:org` — nested: `type_form`, `type_sector`, `type_category`, `acronym`, `reeup`, `renecti`, `isni`, `scopus`, `web_page`, `email`, `parent`.
*   `cti:person` — nested: `gender`, `national_id`, `email`.
*   `cti:premio` — nested: `nombre`, `anio`, `expediente`.
*   `cti:audience` — simple text field.

Deliberate design decisions (do not re-add these as custom fields):

*   **No `cti:citation`**: bibliographic citation data uses the native contribs
    already enabled — `journal:journal` (title/volume/issue/pages/ISSN),
    `imprint:imprint` (ISBN/edition/place) and `meeting:meeting`
    (conference title/acronym/dates/place/url).
*   **No `cti:fuente_financiamiento`**: funding source is native
    `metadata.funding.funder`, backed by the `funders` vocabulary
    (FONCI, state-budget, ramal, territorial-program, international-cooperation).
*   **No `cti:ejecutora_principal`**: the principal executing entity is
    expressed with the custom contributor role `executing_entity`
    (`metadata.contributors[].role.id = executing_entity`).
*   Enum values are stored as machine codes (e.g. `applied_research`) and
    rendered with Spanish labels by `assets/templates/custom_fields/CtiNested.js`
    (deposit) and `templates/semantic-ui/cti_*.html` (landing).

### 4.2.1. Known Gotchas (verified in this instance)

1.  **API payload shape**: in v13 custom fields live at the **root** of the
    record/draft JSON (`{"custom_fields": {...}, "metadata": {...}}`), *not*
    under `metadata.custom_fields`. Payloads that put them under `metadata`
    are silently dropped (the metadata schema uses `unknown=EXCLUDE`).
2.  **Vocabulary type names must match the relation resolvers**: records
    resolve roles against `contributorsroles` (pid-type `cor`) /
    `creatorsroles` (`crr`), and resource types against `resourcetypes`
    (`rsrct`). A `vocabularies.yaml` entry named `roles`/`resource_types`
    loads into orphan vocabularies that nothing queries.
3.  **Vocabulary file schemas**: funders require `name` (string, not `title`)
    and reject `description`; only schemes ror/doi/isni/gnd/grid are allowed
    in `identifiers`. Contributor roles use i18n `title` (+ optional `props`).
4.  **Editing mapping types** (e.g. keyword → double) requires deleting and
    recreating the records/drafts indices (`custom-fields init` can only
    add properties). With zero records, drop `rp3-rdmrecords-*` and recreate
    scoped via `current_search.create(index_list=...)`.
5.  **The app process must be restarted manually after editing
    `invenio.cfg` or `custom_fields.py`.** Even though this instance's
    `invenio run` is launched with `--extra-files invenio.cfg`, the dev
    reloader did NOT respawn the long-running server on cfg/`.py` edits
    (verified: process start time unchanged after `touch`). Service-level
    validation therefore uses whatever config that process last loaded;
    run CLI checks in a fresh `create_app()` or restart `invenio-cli run
    all` before browser-testing deposit-form changes.

### 4.3. Vocabulary Customization

Controlled vocabularies are essential for metadata quality:
*   **`resource_type`** (`resourcetypes`/`rsrct`): extended beyond the standard set (e.g. "Entregable de proyecto", "Hito de proyecto", "Texto de proyecto"); titles localized in Spanish.
*   **`subjects`**: OECD FORD classification imported (48 entries).
*   **`relation_type`** (`relationtypes`/`rlt`): 34 DataCite relation types, including `isderivedfrom` for the "Source" requirement.
*   **`contributorsroles`/`creatorsroles`** (`cor`/`crr`): official roles plus 7 CTI roles (`principal_investigator`, `co_investigator`, `project_manager`, `executing_entity`, `project_team_member`, `thesis_supervisor`, `thesis_co_supervisor`).
*   **`funders`** (`fun`): 5 Cuban funding sources (see 4.2).
*   **Community programs**: `app_data/communities.yaml` seeds PNCTI/PSCTI/PTCTI/Premios via `invenio rdm-records fixtures`.

## 5. Workflow and Rules for the Agent

To ensure consistent development, the agent must follow these rules:

1.  **Consult documentation first**: Before implementing a solution, review the official InvenioRDM documentation.
2.  **Prioritize the use of native fields**: Always use standard InvenioRDM fields before creating a `custom_field`.
3.  **Structure `custom_fields` correctly**: Define `custom_fields` in the instance configuration, following the JSON Schema standard. Use `invenio rdm-records custom-fields init` to apply the changes.
4.  **Manage vocabularies**: Changes to controlled vocabularies are made through InvenioRDM commands or the admin interface. Document any changes.
5.  **Write clean and documented code**: Follow Python style conventions (PEP 8) and document functions and classes, especially those involving business logic or customizations.
6.  **Test changes**: Test new features or customizations in a development environment before any deployment.
7.  **Do not run destructive commands without confirmation**: Commands like `invenio index destroy` or `invenio db drop` have irreversible effects and should be used with caution.

## 6. Relevant File Structure

*   `podman-compose.dev.yml`: Defines the infrastructure services (DB, Search, Cache, MQ).
*   `invenio.cfg` or similar: Main configuration file for the InvenioRDM instance. Here `RDM_CUSTOM_FIELDS`, `RDM_NAMESPACES` and other variables are defined.
*   `site/`: Directory containing static files and user interface assets (if customized).
*   `app_data/`: Contains data such as vocabularies and community configurations.
*   `migrations/`: Database migration files.

---

**Note for the Agent:** This file is your "map" of the project. If you find something unclear or that should be updated, suggest a change. Collaboration is key to keeping this document useful and accurate.
