// This file is part of InvenioRDM (rp3 instance).
//
// Generic deposit renderer for the CTI nested-object custom fields
// (cti:project, cti:funding, cti:org, cti:person, cti:premio).

import React, { Component } from "react";
import { Field, FastField } from "formik";

import { FieldLabel, InputComponent } from "react-invenio-forms";
import { Checkbox, Divider, Form, Grid } from "semantic-ui-react";

import PropTypes from "prop-types";

/**
 * Renders every CTI nested field purely from the props declared in
 * invenio.cfg, so no per-field logic is hardcoded here:
 *
 * - `order`: array with the subfield keys to render, in render order.
 * - one dict per subfield with `label`, `placeholder`, `description`,
 *   `input` ("text" | "select" | "date" | "boolean" | "number" | "url" |
 *   "email" | "textarea") and, for selects, an `options` array of
 *   {value, label} dicts.
 *
 * `select` and `boolean` use formik Field/FastField with semantic-ui-react
 * Form.Select/Checkbox (same wiring pattern as AccessRightField.js and
 * EmbargoCheckboxField.js upstream). Everything else uses the free-text
 * `InputComponent`. Valid enum values and types are still enforced
 * server-side by the marshmallow fields in site/rp3/custom_fields.py.
 */
class CtiNestedComponent extends Component {
  render() {
    const {
      fieldPath, // injected by the custom field loader via the `field` config property
      order,
      label,
      labelIcon,
    } = this.props;

    const renderSelect = (key, subfield) => (
      <Grid.Column key={key} width={8}>
        <Field name={`${fieldPath}.${key}`}>
          {({ field, form }) => (
            <Form.Field>
              <label>{subfield.label}</label>
              <Form.Select
                fluid
                selection
                clearable
                id={field.name}
                name={field.name}
                placeholder={subfield.placeholder}
                value={field.value || ""}
                onChange={(_, { value }) =>
                  form.setFieldValue(field.name, value === "" ? undefined : value)
                }
                onBlur={field.onBlur}
                options={(subfield.options || []).map((option) => ({
                  key: option.value,
                  value: option.value,
                  text: option.label,
                }))}
              />
              {subfield.description && (
                <label className="helptext">{subfield.description}</label>
              )}
            </Form.Field>
          )}
        </Field>
      </Grid.Column>
    );

    const renderBoolean = (key, subfield) => (
      <Grid.Column key={key} width={8}>
        <FastField name={`${fieldPath}.${key}`}>
          {({ field, form }) => (
            <Form.Field>
              <Checkbox
                id={field.name}
                name={field.name}
                label={subfield.label}
                checked={!!field.value}
                onChange={(_, { checked }) =>
                  form.setFieldValue(field.name, checked)
                }
              />
              {subfield.description && (
                <label className="helptext">{subfield.description}</label>
              )}
            </Form.Field>
          )}
        </FastField>
      </Grid.Column>
    );

    const renderInput = (key, subfield) => (
      <Grid.Column key={key} width={subfield.input === "textarea" ? 16 : 8}>
        <InputComponent
          fieldPath={`${fieldPath}.${key}`}
          label={subfield.label}
          placeholder={subfield.placeholder}
          helpText={subfield.description}
          type={subfield.input === "number" ? "number" : undefined}
        />
      </Grid.Column>
    );

    const renderSubfield = (key) => {
      const subfield = this.props[key];
      if (!subfield) return null;

      if (subfield.input === "select" && subfield.options?.length) {
        return renderSelect(key, subfield);
      }
      if (subfield.input === "boolean") {
        return renderBoolean(key, subfield);
      }
      return renderInput(key, subfield);
    };

    return (
      <>
        {label && (
          <>
            <FieldLabel htmlFor={fieldPath} icon={labelIcon} label={label} />
            <Divider fitted />
          </>
        )}
        <Grid padded>{order.map(renderSubfield)}</Grid>
      </>
    );
  }
}

CtiNestedComponent.propTypes = {
  fieldPath: PropTypes.string.isRequired,
  order: PropTypes.arrayOf(PropTypes.string),
  label: PropTypes.string,
  labelIcon: PropTypes.string,
};

CtiNestedComponent.defaultProps = {
  order: [],
  label: undefined,
  labelIcon: undefined,
};

export { CtiNestedComponent };
