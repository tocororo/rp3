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

### 4.2. Custom Fields

For specific metadata from the Cuban context that does not have a direct mapping, `custom_fields` will be used. They are defined in the instance configuration:

```python
# In your configuration file (e.g., invenio.cfg)
RDM_NAMESPACES = {
    "cti": "https://somedomain.org/schemas/cti/",
}

RDM_CUSTOM_FIELDS = {
    "cti:project": {
        "type": "object",
        "properties": {
            "type": {"type": "string", "title": "Project Type", "enum": ["Basic research", "Applied research", ...]},
            "category": {"type": "string", "title": "Project Category", "enum": ["National", "Sectoral", ...]},
            "start_date": {"type": "string", "format": "date", "title": "Start Date"},
            "end_date": {"type": "string", "format": "date", "title": "End Date"},
        }
    },
    "cti:citation": {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "volume": {"type": "string"},
            "issue": {"type": "string"},
            "pages": {"type": "string"},
            "edition": {"type": "string"},
            "conference_place": {"type": "string"},
            "conference_date": {"type": "string"},
        }
    },
    "cti:premio": {
        "type": "object",
        "properties": {
            "nombre": {"type": "string"},
            "anio": {"type": "string"},
            "expediente": {"type": "string"},
        }
    },
    "cti:ejecutora_principal": {"type": "string"},
    "cti:fuente_financiamiento": {"type": "string", "enum": ["FONCI", "State Budget", ...]},
}
```

### 4.3. Vocabulary Customization

Controlled vocabularies are essential for metadata quality. They must be customized to include:
*   **`resource_type`**: Add types such as "original article", "patent", etc. (See Annex 2 of the requirements document).
*   **`subjects`**: Import the OECD FORD classification.
*   **`relation_type`**: Ensure all relationship types from the document are present.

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
