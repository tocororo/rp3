from invenio_records_resources.services.custom_fields import BaseCF, TextCF
from invenio_i18n import lazy_gettext as _
from marshmallow import fields, validate
from marshmallow_utils.fields import SanitizedUnicode


class ProjectCF(BaseCF):
    @property
    def field(self):
        return fields.Nested({
            "type": SanitizedUnicode(validate=validate.OneOf([
                "basic_research",
                "applied_research",
                "experimental_development",
                "product_innovation",
                "process_innovation",
                "other",
            ])),
            "category": SanitizedUnicode(validate=validate.OneOf([
                "national",
                "sectoral",
                "territorial",
                "no_program",
            ])),
            "acronym": SanitizedUnicode(),
            "priority": SanitizedUnicode(),
            "sector": SanitizedUnicode(),
            "status": SanitizedUnicode(validate=validate.OneOf([
                "in_execution",
                "detenido",
                "cancelled",
                "completed",
            ])),
            "start_date": SanitizedUnicode(validate=validate.Regexp(
                r"^\d{4}-\d{2}-\d{2}$",
                error=_("You must provide a date in YYYY-MM-DD format.")
            )),
            "end_date": SanitizedUnicode(validate=validate.Regexp(
                r"^\d{4}-\d{2}-\d{2}$",
                error=_("You must provide a date in YYYY-MM-DD format.")
            )),
            "oa_mandate": fields.Boolean(),
            "oa_policy_uri": SanitizedUnicode(validate=validate.URL(
                error=_("You must provide a valid URL.")
            )),
            "url": SanitizedUnicode(validate=validate.URL(
                error=_("You must provide a valid URL.")
            )),
        })

    @property
    def mapping(self):
        return {
            "type": "object",
            "properties": {
                "type": {"type": "keyword"},
                "category": {"type": "keyword"},
                "acronym": {"type": "keyword"},
                "priority": {"type": "text"},
                "sector": {"type": "text"},
                "status": {"type": "keyword"},
                "start_date": {"type": "date", "format": "strict_date"},
                "end_date": {"type": "date", "format": "strict_date"},
                "oa_mandate": {"type": "boolean"},
                "oa_policy_uri": {"type": "keyword"},
                "url": {"type": "keyword"},
            },
        }


class FundingCF(BaseCF):
    @property
    def field(self):
        return fields.Nested({
            "modality": SanitizedUnicode(validate=validate.OneOf([
                "grant",
                "programme",
                "convocatoria",
                "award",
                "licitacion",
                "donacion",
                "contract",
                "other",
            ])),
            "program_type": SanitizedUnicode(validate=validate.OneOf([
                "pncti",
                "pscti",
                "ptcti",
            ])),
            "part_of": SanitizedUnicode(),
            "amount": fields.Float(min=0),
            "currency": SanitizedUnicode(validate=validate.OneOf([
                "CUP",
                "MLC",
                "USD",
                "EUR",
            ])),
            "description": SanitizedUnicode(),
        })

    @property
    def mapping(self):
        return {
            "type": "object",
            "properties": {
                "modality": {"type": "keyword"},
                "program_type": {"type": "keyword"},
                "part_of": {"type": "text"},
                "amount": {"type": "double"},
                "currency": {"type": "keyword"},
                "description": {"type": "text"},
            },
        }


class OrgCF(BaseCF):
    @property
    def field(self):
        return fields.Nested({
            "type_form": SanitizedUnicode(validate=validate.OneOf([
                "ue",
                "empresa",
                "instituto",
                "centro",
                "grupo",
            ])),
            "type_sector": SanitizedUnicode(validate=validate.OneOf([
                "government",
                "higher_education",
                "business",
                "private_nonprofit",
            ])),
            "type_category": SanitizedUnicode(
                validate=validate.OneOf(["a", "b", "c"])
            ),
            "acronym": SanitizedUnicode(),
            "reeup": SanitizedUnicode(),
            "renecti": SanitizedUnicode(),
            "isni": SanitizedUnicode(),
            "scopus": SanitizedUnicode(),
            "web_page": SanitizedUnicode(validate=validate.URL(
                error=_("You must provide a valid URL.")
            )),
            "email": SanitizedUnicode(validate=validate.Email(
                error=_("You must provide a valid email.")
            )),
            "parent": SanitizedUnicode(),
        })

    @property
    def mapping(self):
        return {
            "type": "object",
            "properties": {
                "type_form": {"type": "keyword"},
                "type_sector": {"type": "keyword"},
                "type_category": {"type": "keyword"},
                "acronym": {"type": "keyword"},
                "reeup": {"type": "keyword"},
                "renecti": {"type": "keyword"},
                "isni": {"type": "keyword"},
                "scopus": {"type": "keyword"},
                "web_page": {"type": "keyword"},
                "email": {"type": "keyword"},
                "parent": {"type": "text"},
            },
        }


class PersonCF(BaseCF):
    @property
    def field(self):
        return fields.Nested({
            "gender": SanitizedUnicode(
                validate=validate.OneOf(["m", "f"])
            ),
            "national_id": SanitizedUnicode(),
            "email": SanitizedUnicode(validate=validate.Email(
                error=_("You must provide a valid email.")
            )),
        })

    @property
    def mapping(self):
        return {
            "type": "object",
            "properties": {
                "gender": {"type": "keyword"},
                "national_id": {"type": "keyword"},
                "email": {"type": "keyword"},
            },
        }


class PremioCF(BaseCF):
    @property
    def field(self):
        return fields.Nested({
            "nombre": SanitizedUnicode(),
            "anio": SanitizedUnicode(),
            "expediente": SanitizedUnicode(),
        })

    @property
    def mapping(self):
        return {
            "type": "object",
            "properties": {
                "nombre": {"type": "text"},
                "anio": {"type": "keyword"},
                "expediente": {"type": "keyword"},
            },
        }


CTI_NAMESPACE = {"cti": "https://rp3.cienciaencuba.cu/schemas/cti/"}

CTI_CUSTOM_FIELDS = [
    ProjectCF(name="cti:project"),
    FundingCF(name="cti:funding"),
    OrgCF(name="cti:org"),
    PersonCF(name="cti:person"),
    PremioCF(name="cti:premio"),
    TextCF(name="cti:audience"),
]
