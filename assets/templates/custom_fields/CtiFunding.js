// This file is part of InvenioRDM (rp3 instance).
//
// Deposit widget for the `cti:funding` custom field.

import { showHideOverridableWithDynamicId } from "react-invenio-forms";

import { CtiNestedComponent } from "./CtiNested";

// Named subclass so the wrapped component keeps a widget-specific name
// (same export pattern as upstream Journal.js). All rendering is driven
// by the props declared for `cti:funding` in invenio.cfg.
class CtiFundingComponent extends CtiNestedComponent {}

export const CtiFunding = showHideOverridableWithDynamicId(CtiFundingComponent);
